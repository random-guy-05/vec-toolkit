"""Find duplicated cells in a prediction and say what kind of duplication it is.

Classes: full duplicates (same expression row and same coordinates), expression-only copies
(same row, different position - typical of resampling baselines), near-duplicate expression
(distance below a tolerance), and coordinate collisions (different cells at the same point).
Reports an effective number of distinct cells. Duplicates are not automatically wrong, but
they reduce diversity and can interact badly with distribution and neighbourhood metrics.
NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def exact_groups(A):
    """(group_id per row, group sizes) for identical rows of A."""
    _, inv, cnt = np.unique(np.ascontiguousarray(A), axis=0, return_inverse=True, return_counts=True)
    return inv.ravel(), cnt


def close_pairs(A, tol, chunk=512):
    """Unordered pairs (i<j) with Euclidean distance <= tol, excluding exact-identical rows."""
    A = np.asarray(A, dtype=np.float64)
    sq = (A * A).sum(1)
    out = []
    for s in range(0, len(A), chunk):
        b = A[s:s + chunk]
        d2 = sq[s:s + chunk, None] - 2 * b @ A.T + sq[None, :]
        i, j = np.nonzero(d2 <= tol * tol)
        i = i + s
        keep = j > i
        out.append(np.stack([i[keep], j[keep]], 1))
    P = np.concatenate(out) if out else np.zeros((0, 2), dtype=np.int64)
    if len(P):
        diff = np.abs(A[P[:, 0]] - A[P[:, 1]]).max(1)
        P = P[diff > 0]                       # exact duplicates are counted separately
        if len(P):                            # confirm with direct differences (cancellation-safe)
            d = np.sqrt(((A[P[:, 0]] - A[P[:, 1]]) ** 2).sum(1))
            P = P[d <= tol]
    return P


def duplicate_report(X, coords=None, *, expr_tol=None, coord_tol=1e-6):
    X = np.asarray(X, dtype=np.float64)
    n = len(X)
    gx, cx = exact_groups(X)
    rep = {"n_cells": n, "distinct_expression_rows": int(len(cx)),
           "extra_rows_same_expression": int(n - len(cx)), "largest_expression_group": int(cx.max())}
    if expr_tol is None:   # 1% of the median distance to a random other cell
        rng = np.random.default_rng(0)
        i = rng.integers(0, n, 500); j = rng.integers(0, n, 500)
        expr_tol = 0.01 * float(np.median(np.sqrt(((X[i] - X[j]) ** 2).sum(1))))
    rep["expr_tol"] = expr_tol
    rep["near_duplicate_expression_pairs"] = int(len(close_pairs(X, expr_tol)))
    if coords is not None:
        C = np.asarray(coords, dtype=np.float64)
        gc, cc = exact_groups(C)
        gj, cj = exact_groups(np.hstack([X, C]))
        rep["extra_rows_full_duplicate"] = int(n - len(cj))
        rep["extra_rows_expression_only_copy"] = rep["extra_rows_same_expression"] - rep["extra_rows_full_duplicate"]
        rep["extra_rows_same_coordinates"] = int(n - len(cc))
        rep["extra_rows_coordinate_collision"] = rep["extra_rows_same_coordinates"] - rep["extra_rows_full_duplicate"]
        rep["near_coordinate_pairs"] = int(len(close_pairs(C, coord_tol)))
        rep["distinct_cells"] = int(len(cj))
    # effective number of distinct expression states (inverse Simpson over exact groups)
    p = cx / n
    rep["effective_distinct_expression"] = float(1.0 / (p * p).sum())
    return rep


def make_prediction(rng, n=3000, g=50, k_copy=150, k_jit=60, k_coord=40, k_full=20):
    X = rng.gamma(1.0, 1.0, (n, g)).round(4)
    C = rng.normal(0, 200, (n, 3)).round(3)
    src = rng.permutation(n)
    a, b = 0, 0
    tgt = src[::-1]
    def take(k):
        nonlocal a
        s = src[a:a + k]; t = tgt[a:a + k]; a += k
        return s, t
    s, t = take(k_copy); X[t] = X[s]                     # copy expression, keep own coords
    s, t = take(k_jit); X[t] = X[s] + rng.normal(0, 1e-4, (k_jit, g))
    s, t = take(k_coord); C[t] = C[s]                    # coordinate collision
    s, t = take(k_full); X[t] = X[s]; C[t] = C[s]        # full duplicate
    return X, C, {"expression_only_copy": k_copy, "near": k_jit, "coordinate_collision": k_coord, "full": k_full}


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
    X, C, injected = make_prediction(rng)
    return _j({"seed": seed, "injected": injected, "report": duplicate_report(X, C)})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
