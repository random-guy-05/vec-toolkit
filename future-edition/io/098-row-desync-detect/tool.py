"""Detect when expression rows and coordinate rows have fallen out of alignment.

After subsetting, sorting or concatenating, X and obsm['spatial_3D'] can silently end up
in different row orders. Real spatial expression is locally coherent, so the mean squared
difference between each cell and its spatial neighbours is lower than between random
pairs. Ratio r = mean_nb_sqdiff / mean_random_sqdiff is < 1 when aligned and ~1 when rows
are scrambled; a row-permutation null gives a p-value, and a per-row score smoothed along
the row index locates a misaligned block. The verdict uses the permutation z-score
(default z < -5), because with many cells a p-value threshold alone flags tiny effects.
NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def knn(C, k, chunk=512):
    C = np.asarray(C, dtype=np.float64)
    sq = (C * C).sum(1)
    out = np.empty((len(C), k), dtype=np.int64)
    for s in range(0, len(C), chunk):
        d = sq[s:s + chunk, None] - 2 * C[s:s + chunk] @ C.T + sq[None, :]
        d[np.arange(d.shape[0]), np.arange(s, s + d.shape[0])] = np.inf
        out[s:s + chunk] = np.argpartition(d, k, axis=1)[:, :k]
    return out


def _std(X):
    X = np.asarray(X, dtype=np.float64)
    sd = X.std(0)
    keep = sd > 0
    return (X[:, keep] - X[:, keep].mean(0)) / sd[keep]


def per_cell_ratio(Z, nb):
    """Per-cell mean squared difference to its neighbours, in units of the random-pair value (2 per gene)."""
    d = ((Z[:, None, :] - Z[nb]) ** 2).mean(2).mean(1)
    return d / 2.0      # E[(z_i - z_j)^2] = 2 for independent standardised values


def desync_test(X, C, *, k=8, n_perm=50, rng=0, z_thresh=-5.0):
    rng = np.random.default_rng(rng)
    Z = _std(X)
    nb = knn(C, k)
    stat = float(per_cell_ratio(Z, nb).mean())
    null = np.array([per_cell_ratio(Z[rng.permutation(len(Z))], nb).mean() for _ in range(n_perm)])
    p = (1 + int((null <= stat).sum())) / (n_perm + 1)
    return {"ratio": stat, "null_mean": float(null.mean()), "null_sd": float(null.std()),
            "z": float((stat - null.mean()) / max(null.std(), 1e-12)), "p_aligned_like": p,
            "verdict": "spatially_coherent" if (stat - null.mean()) / max(null.std(), 1e-12) < z_thresh
            else "no_detectable_alignment"}


def locate_block(X, C, *, k=8, window=101, thresh=0.9):
    """Rows whose smoothed (along row index) neighbour ratio exceeds `thresh` -> suspect segments."""
    r = per_cell_ratio(_std(X), knn(C, k))
    w = np.ones(window) / window
    sm = np.convolve(np.pad(r, window // 2, mode="edge"), w, mode="valid")
    bad = sm > thresh
    segs, start = [], None
    for i, b in enumerate(np.append(bad, False)):
        if b and start is None:
            start = i
        elif not b and start is not None:
            segs.append([start, i - 1]); start = None
    merged = []
    for a, b in segs:                      # merge segments split by short dips, drop tiny ones
        if merged and a - merged[-1][1] <= window // 2:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    return [s for s in merged if s[1] - s[0] + 1 >= window // 2], sm


def make_tissue(rng, n=3000, g=30):
    C = rng.uniform(0, 1, (n, 3)) * np.array([600.0, 400.0, 200.0])
    centres = rng.uniform(0, 1, (g, 3)) * np.array([600.0, 400.0, 200.0])
    width = rng.uniform(80, 200, g)
    field = np.exp(-((C[:, None, :] - centres[None]) ** 2).sum(2) / (2 * width ** 2))
    X = rng.poisson(5 * field + 0.2).astype(np.float64)
    return X, C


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


def cases(rng, X, C):
    n = len(X)
    out = {"aligned": (X, C)}
    out["rows_shuffled"] = (X[rng.permutation(n)], C)
    out["off_by_one_random_row_order"] = (np.roll(X, 1, axis=0), C)
    o = np.argsort(C[:, 0])
    out["off_by_one_rows_sorted_by_x"] = (np.roll(X[o], 1, axis=0), C[o])
    return out


def run(seed=7):
    rng = np.random.default_rng(seed)
    X, C = make_tissue(rng)
    res = {k: desync_test(Xc, Cc, rng=seed) for k, (Xc, Cc) in cases(rng, X, C).items()}
    a, b = 1200, 1799
    Xb = X.copy(); Xb[a:b + 1] = Xb[a + rng.permutation(b - a + 1)]
    segs, _ = locate_block(Xb, C)
    return _j({"seed": seed, "n_cells": len(X), "tests": res,
               "block_true": [a, b], "block_found": segs})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
