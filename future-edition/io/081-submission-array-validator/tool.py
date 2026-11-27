"""Array-level validator for a prediction matrix, its gene/cell names and 3D coordinates.

Every check returns a structured issue (code, severity, count, detail) so a pipeline can
stop on errors and log warnings. NumPy + stdlib only; synthetic demo data.
"""
import argparse
import json
import math

import numpy as np

ERROR, WARN = "error", "warn"


def _issue(code, severity, count, detail):
    return {"code": code, "severity": severity, "count": int(count), "detail": detail}


def validate_arrays(X, genes, cells=None, coords=None, *, max_cells=None,
                    require_nonneg=True, coord_dim=3, expected_n_genes=None):
    """Validate a cells x genes matrix plus names and coordinates.

    X: 2D array (cells x genes). genes: sequence of gene names (len = X.shape[1]).
    cells: optional cell ids (len = X.shape[0]). coords: optional (cells x coord_dim).
    Returns {"ok": bool, "issues": [...]} where ok means no error-severity issue.
    """
    issues = []
    X = np.asarray(X)
    if X.ndim != 2:
        issues.append(_issue("x_not_2d", ERROR, 1, f"X has ndim={X.ndim}"))
        return {"ok": False, "issues": issues}
    n, g = X.shape
    if X.dtype.kind not in "iuf":
        issues.append(_issue("x_bad_dtype", ERROR, 1, f"dtype {X.dtype} is not int/uint/float"))
        return {"ok": False, "issues": issues}
    if X.dtype == np.float16:
        issues.append(_issue("x_float16", WARN, 1, "float16 overflows above 65504 and keeps ~3 significant digits"))
    if n == 0 or g == 0:
        issues.append(_issue("x_empty", ERROR, 1, f"shape {X.shape}"))
        return {"ok": False, "issues": issues}
    genes = list(genes)
    if len(genes) != g:
        issues.append(_issue("genes_len_mismatch", ERROR, abs(len(genes) - g), f"{len(genes)} names vs {g} columns"))
    if expected_n_genes is not None and g != expected_n_genes:
        issues.append(_issue("n_genes_unexpected", ERROR, abs(g - expected_n_genes), f"{g} columns, expected {expected_n_genes}"))
    _, gcounts = np.unique(np.asarray(genes, dtype=str), return_counts=True)
    if (gcounts > 1).any():
        issues.append(_issue("genes_duplicate", ERROR, int((gcounts[gcounts > 1]).sum()), "gene names must be unique"))
    n_empty = sum(1 for s in genes if str(s).strip() == "")
    if n_empty:
        issues.append(_issue("genes_empty_name", ERROR, n_empty, "empty or whitespace gene name"))
    if cells is not None:
        cells = list(cells)
        if len(cells) != n:
            issues.append(_issue("cells_len_mismatch", ERROR, abs(len(cells) - n), f"{len(cells)} ids vs {n} rows"))
        _, ccounts = np.unique(np.asarray(cells, dtype=str), return_counts=True)
        if (ccounts > 1).any():
            issues.append(_issue("cells_duplicate_id", ERROR, int(ccounts[ccounts > 1].sum()), "cell ids must be unique"))
    if max_cells is not None and n > max_cells:
        issues.append(_issue("too_many_cells", ERROR, n - max_cells, f"{n} cells > limit {max_cells}"))
    if X.dtype.kind == "f":
        nan = int(np.isnan(X).sum())
        inf = int(np.isinf(X).sum())
        if nan:
            first = np.argwhere(np.isnan(X))[0].tolist()
            issues.append(_issue("x_nan", ERROR, nan, f"first at (cell, gene) {first}"))
        if inf:
            issues.append(_issue("x_inf", ERROR, inf, "infinite values"))
        Xf = np.where(np.isfinite(X), X, 0)
    else:
        Xf = X
    if require_nonneg:
        neg = int((Xf < 0).sum())
        if neg:
            issues.append(_issue("x_negative", ERROR, neg, f"min {float(Xf.min()):.4g}"))
    zero_rows = int((~np.any(Xf != 0, axis=1)).sum())
    if zero_rows:
        issues.append(_issue("cells_all_zero", WARN, zero_rows, "cells with no expression"))
    zero_cols = int((~np.any(Xf != 0, axis=0)).sum())
    if zero_cols:
        issues.append(_issue("genes_all_zero", WARN, zero_cols, "genes never expressed"))
    if n > 1:
        const_cols = int(((Xf.max(0) == Xf.min(0)) & np.any(Xf != 0, axis=0)).sum())
        if const_cols:
            issues.append(_issue("genes_constant_nonzero", WARN, const_cols, "nonzero genes with identical value in every cell"))
    if coords is not None:
        C = np.asarray(coords)
        if C.ndim != 2 or C.shape[0] != n or C.shape[1] != coord_dim:
            issues.append(_issue("coords_bad_shape", ERROR, 1, f"coords shape {C.shape}, expected ({n}, {coord_dim})"))
        elif C.dtype.kind not in "iuf":
            issues.append(_issue("coords_bad_dtype", ERROR, 1, f"dtype {C.dtype}"))
        else:
            bad = int((~np.isfinite(C.astype(float))).sum())
            if bad:
                issues.append(_issue("coords_nonfinite", ERROR, bad, "NaN/inf coordinates"))
            Cf = np.where(np.isfinite(C), C, 0).astype(float)
            flat = [int(a) for a in range(coord_dim) if np.ptp(Cf[:, a]) == 0]
            if flat:
                issues.append(_issue("coords_flat_axis", WARN, len(flat), f"axes {flat} are constant (2D data padded to 3D?)"))
            _, ucount = np.unique(Cf, axis=0, return_counts=True)
            dup = int(ucount[ucount > 1].sum())
            if dup:
                issues.append(_issue("coords_duplicate_points", WARN, dup, "cells sharing identical coordinates"))
    return {"ok": not any(i["severity"] == ERROR for i in issues), "issues": issues}


def make_submission(rng, n=400, g=60):
    genes = [f"G{j:03d}" for j in range(g)]
    cells = [f"c{i:05d}" for i in range(n)]
    X = rng.poisson(rng.gamma(0.6, 2.0, size=g), size=(n, g)).astype(np.float32)
    X[:, 0] += 1  # guarantee no all-zero cell
    X[np.arange(g) % n, np.arange(g)] += 1  # guarantee no all-zero gene
    coords = rng.normal(0, 150, size=(n, 3)).astype(np.float32)
    return X, genes, cells, coords


def corrupted_variants(rng, X, genes, cells, coords):
    """Each variant injects exactly one defect and names the code it must raise."""
    n, g = X.shape
    out = []
    Xa = X.copy(); k = int(rng.integers(1, 6))
    idx = rng.choice(n * g, size=k, replace=False); Xa.flat[idx] = np.nan
    out.append(("nan_values", Xa, genes, cells, coords, "x_nan", k))
    Xa = X.copy(); Xa[int(rng.integers(n)), int(rng.integers(g))] = -0.5
    out.append(("negative_value", Xa, genes, cells, coords, "x_negative", 1))
    gd = list(genes); gd[-1] = gd[0]
    out.append(("duplicate_gene", X, gd, cells, coords, "genes_duplicate", 2))
    out.append(("gene_list_short", X, genes[:-1], cells, coords, "genes_len_mismatch", 1))
    Xa = X.copy(); Xa[3] = 0
    out.append(("zero_cell", Xa, genes, cells, coords, "cells_all_zero", 1))
    Ca = coords.copy(); Ca[:, 2] = 0
    out.append(("flat_z", X, genes, cells, Ca, "coords_flat_axis", 1))
    out.append(("coords_2d", X, genes, cells, coords[:, :2], "coords_bad_shape", 1))
    cd = list(cells); cd[5] = cd[4]
    out.append(("duplicate_cell_id", X, genes, cd, coords, "cells_duplicate_id", 2))
    out.append(("object_dtype", X.astype(object), genes, cells, coords, "x_bad_dtype", 1))
    return out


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
    X, genes, cells, coords = make_submission(rng)
    clean = validate_arrays(X, genes, cells, coords, max_cells=500)
    rows = []
    for name, Xa, ga, ca, Ca, code, count in corrupted_variants(rng, X, genes, cells, coords):
        rep = validate_arrays(Xa, ga, ca, Ca, max_cells=500)
        codes = [i["code"] for i in rep["issues"]]
        hit = [i for i in rep["issues"] if i["code"] == code]
        rows.append({"variant": name, "expected_code": code, "raised": ",".join(codes),
                     "count_ok": bool(hit and hit[0]["count"] == count), "ok": rep["ok"]})
    return _j({
        "seed": seed, "shape": list(X.shape),
        "clean": {"ok": clean["ok"], "codes": [i["code"] for i in clean["issues"]]},
        "variants": rows,
        "all_detected": all(r["expected_code"] in r["raised"].split(",") for r in rows),
    })


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args()
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
