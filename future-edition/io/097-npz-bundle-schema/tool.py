"""A self-describing .npz bundle for predictions: arrays plus an embedded JSON schema.

The schema records each array's shape, dtype and a SHA-256 of its bytes, plus free-form
metadata (task, stage, units, value state). Reading verifies everything and enforces
cross-array constraints (X rows = cell ids, X columns = gene names, coordinate rows = X rows).
Loading never needs pickle: object arrays are refused at write time. Good as a hand-off
format between a NumPy-only pipeline and whoever converts it to h5ad. NumPy + stdlib only.
"""
import argparse
import hashlib
import json
import math
import os
import tempfile

import numpy as np

SCHEMA_KEY = "__schema__"
FORMAT = "npz-prediction-bundle"


def _digest(a):
    a = np.ascontiguousarray(a)
    h = hashlib.sha256()
    h.update(f"{a.dtype.str}|{a.shape}|".encode())
    h.update(a.tobytes())
    return h.hexdigest()


def write_bundle(path, arrays, meta=None):
    """Write arrays (dict name -> ndarray) and an embedded schema. Returns the schema."""
    spec = {}
    for name, a in arrays.items():
        if name == SCHEMA_KEY:
            raise ValueError("reserved array name")
        a = np.asarray(a)
        if a.dtype.kind == "O":
            raise TypeError(f"{name}: object dtype needs pickle to load; convert strings with np.asarray(x, dtype=str)")
        spec[name] = {"shape": list(a.shape), "dtype": a.dtype.str, "sha256": _digest(a)}
    schema = {"format": FORMAT, "version": 1, "arrays": spec, "meta": meta or {}}
    blob = np.frombuffer(json.dumps(schema, sort_keys=True).encode(), dtype=np.uint8)
    np.savez_compressed(path, **{k: np.asarray(v) for k, v in arrays.items()}, **{SCHEMA_KEY: blob})
    return schema


def read_bundle(path):
    """Return (arrays, schema, issues). issues is empty for a valid, untampered bundle."""
    issues = []
    with np.load(path, allow_pickle=False) as z:
        names = list(z.files)
        if SCHEMA_KEY not in names:
            return {}, None, ["no embedded schema"]
        schema = json.loads(bytes(z[SCHEMA_KEY]).decode())
        arrays = {k: z[k] for k in names if k != SCHEMA_KEY}
    if schema.get("format") != FORMAT:
        issues.append(f"unknown format {schema.get('format')!r}")
    spec = schema.get("arrays", {})
    for k in spec:
        if k not in arrays:
            issues.append(f"{k}: listed in schema but missing")
    for k, a in arrays.items():
        s = spec.get(k)
        if s is None:
            issues.append(f"{k}: present but not in schema"); continue
        if list(a.shape) != s["shape"]:
            issues.append(f"{k}: shape {list(a.shape)} != schema {s['shape']}")
        if a.dtype.str != s["dtype"]:
            issues.append(f"{k}: dtype {a.dtype.str} != schema {s['dtype']}")
        if _digest(a) != s["sha256"]:
            issues.append(f"{k}: content hash mismatch")
    issues += cross_checks(arrays)
    return arrays, schema, issues


def cross_checks(arrays):
    out = []
    X = arrays.get("X")
    if X is None:
        return ["X missing"]
    if X.ndim != 2:
        return [f"X ndim {X.ndim}"]
    if "cell_ids" in arrays and len(arrays["cell_ids"]) != X.shape[0]:
        out.append(f"cell_ids length {len(arrays['cell_ids'])} != X rows {X.shape[0]}")
    if "gene_names" in arrays and len(arrays["gene_names"]) != X.shape[1]:
        out.append(f"gene_names length {len(arrays['gene_names'])} != X columns {X.shape[1]}")
    if "spatial_3D" in arrays:
        C = arrays["spatial_3D"]
        if C.ndim != 2 or C.shape != (X.shape[0], 3):
            out.append(f"spatial_3D shape {C.shape} != ({X.shape[0]}, 3)")
    for k in ("cell_ids", "gene_names"):
        if k in arrays and len(np.unique(arrays[k])) != len(arrays[k]):
            out.append(f"{k} not unique")
    return out


def make_arrays(rng, n=500, g=40):
    return {"X": rng.poisson(2.0, (n, g)).astype(np.float32),
            "gene_names": np.array([f"G{j:03d}" for j in range(g)]),
            "cell_ids": np.array([f"c{i:05d}" for i in range(n)]),
            "spatial_3D": rng.normal(0, 100, (n, 3)).astype(np.float32)}


def _j(o):
    if isinstance(o, dict):
        return {str(k): _j(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_j(v) for v in o]
    if isinstance(o, np.generic):
        o = o.item()
    if isinstance(o, float):
        return float(f"{o:.6g}") if math.isfinite(o) else None
    return o


def run(seed=7):
    rng = np.random.default_rng(seed)
    arr = make_arrays(rng)
    meta = {"task": "synthetic-spatial", "stage": "E8.25", "coord_unit": "um", "value_state": "raw_counts"}
    res = {"seed": seed}
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, "pred.npz")
        write_bundle(p, arr, meta)
        got, schema, iss = read_bundle(p)
        res["roundtrip"] = {"issues": iss, "exact": all(np.array_equal(got[k], arr[k]) for k in arr),
                            "meta": schema["meta"], "file_bytes": os.path.getsize(p),
                            "raw_bytes": int(sum(a.nbytes for a in arr.values()))}
        # tamper: change one value but keep the old schema
        with np.load(p, allow_pickle=False) as z:
            blob = z[SCHEMA_KEY]; t = {k: z[k] for k in z.files if k != SCHEMA_KEY}
        t["X"] = t["X"].copy(); t["X"][int(rng.integers(500)), int(rng.integers(40))] += 1
        np.savez_compressed(p, **t, **{SCHEMA_KEY: blob})
        res["tampered_issues"] = read_bundle(p)[2]
        bad = dict(arr); bad["cell_ids"] = arr["cell_ids"][:-1]
        write_bundle(p, bad, meta)
        res["short_cell_ids_issues"] = read_bundle(p)[2]
        bad = dict(arr); bad["spatial_3D"] = arr["spatial_3D"][:, :2]
        write_bundle(p, bad, meta)
        res["2d_coords_issues"] = read_bundle(p)[2]
        try:
            write_bundle(p, {**arr, "gene_names": arr["gene_names"].astype(object)})
            res["object_dtype"] = "accepted"
        except TypeError as e:
            res["object_dtype"] = f"refused: {e}"
    return _j(res)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
