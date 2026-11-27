"""What float32 / float16 storage does to expression values and 3D coordinates.

Reports overflow to inf, flush to zero, lost integer exactness, max relative error, bytes
saved, and for coordinates the representable spacing at the largest |coordinate| and the
fraction of cells whose nearest neighbour changes. Shows why coordinates should be centred
before any narrow float storage. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def downcast_report(a, dtype):
    a = np.asarray(a, dtype=np.float64)
    with np.errstate(over="ignore"):
        b = a.astype(dtype)
    fin = np.isfinite(a)
    overflow = int((fin & ~np.isfinite(b)).sum())
    ftz = int(((a != 0) & (b == 0)).sum())
    info = np.finfo(dtype)
    sub = int(((b != 0) & (np.abs(b) < info.smallest_normal)).sum())
    ok = fin & np.isfinite(b) & (a != 0)
    rel = np.abs(b[ok].astype(np.float64) - a[ok]) / np.abs(a[ok]) if ok.any() else np.zeros(1)
    isint = fin & (a == np.round(a))
    int_lost = int((isint & np.isfinite(b) & (b.astype(np.float64) != a)).sum())
    return {"dtype": np.dtype(dtype).name, "overflow_to_inf": overflow, "flush_to_zero": ftz,
            "subnormal": sub, "integers_no_longer_exact": int_lost,
            "exact_integer_limit": int(2 ** (info.nmant + 1)),
            "max_rel_err": float(rel.max()), "median_rel_err": float(np.median(rel)),
            "bytes": int(b.nbytes), "bytes_float64": int(a.nbytes)}


def nn_index(C):
    C = np.asarray(C, dtype=np.float64)
    n = len(C)
    out = np.empty(n, dtype=np.int64)
    sq = (C * C).sum(1)
    for s in range(0, n, 512):
        d = sq[s:s + 512, None] - 2 * C[s:s + 512] @ C.T + sq[None, :]
        d[np.arange(d.shape[0]), np.arange(s, s + d.shape[0])] = np.inf
        out[s:s + 512] = np.argmin(d, 1)
    return out


def coord_report(C, dtype, nn_ref=None):
    C = np.asarray(C, dtype=np.float64)
    m = float(np.abs(C).max())
    D = C.astype(dtype)
    if nn_ref is None:
        nn_ref = nn_index(C)
    nn_new = nn_index(D.astype(np.float64))
    return {"dtype": np.dtype(dtype).name, "max_abs_coord": m,
            "spacing_at_max": float(np.spacing(np.array(m, dtype=dtype))),
            "max_abs_err": float(np.abs(D.astype(np.float64) - C).max()),
            "nn_changed_frac": float((nn_new != nn_ref).mean()),
            "distinct_points": int(len(np.unique(D, axis=0)))}


def make_data(rng, n=1500, g=40):
    mu = rng.lognormal(0, 1.5, g)
    mu[:2] = [3.0e4, 7.0e4]                         # two very high-count genes
    counts = rng.poisson(mu, size=(n, g)).astype(np.float64)
    lognorm = np.log1p(counts / counts.sum(1, keepdims=True) * 1e4)
    local = rng.normal(0, 1, (n, 3)) * np.array([120.0, 90.0, 60.0])
    offset = np.array([12000.0, 8000.0, 3000.0])    # uncentred stage/slide coordinates (µm)
    return counts, lognorm, local + offset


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
    counts, lognorm, coords = make_data(rng)
    centred = coords - coords.mean(0)
    nn_ref = nn_index(coords)
    return _j({
        "seed": seed,
        "raw_counts": [downcast_report(counts, d) for d in (np.float32, np.float16)],
        "log1p_cp10k": [downcast_report(lognorm, d) for d in (np.float32, np.float16)],
        "coords_uncentred": [coord_report(coords, d, nn_ref) for d in (np.float32, np.float16)],
        "coords_centred": [coord_report(centred, d, nn_ref) for d in (np.float32, np.float16)],
    })


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
