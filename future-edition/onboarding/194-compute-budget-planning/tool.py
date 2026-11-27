"""Toolkit 194: plan memory and compute before you run (dense matrices, pairwise ops, PCA).

A laptop-sized planning sheet. For a scenario (cells, genes, PCA dims,
validation subsample) it computes memory and an operation count for the
steps newcomers usually run - load a dense matrix, PCA, all-pairs distances
for kNN or kernel metrics - flags what will not fit, and gives the largest
chunk or subsample that does. Throughput is an assumption you set (default
2e9 useful flops/s); `--measure` times a small matmul on your machine instead
(that mode is not deterministic). It also shows that a chunked nearest-
neighbour pass gives exactly the same answer as the all-at-once one.
"""
import argparse
import json
import time

import numpy as np

GB = 1024 ** 3


def _r(x, d=3):
    return float(round(float(x), d))


def dense_bytes(n, g, itemsize=4):
    return n * g * itemsize


def pairwise_bytes(n, m, itemsize=8):
    return n * m * itemsize


def pairwise_flops(n, m, d):
    """Squared distances via |a|^2 + |b|^2 - 2ab: about 2 n m d for the product."""
    return 2.0 * n * m * d


def pca_flops(n, g):
    """Covariance (2 n g^2) plus a dense eigendecomposition (~10 g^3)."""
    return 2.0 * n * g * g + 10.0 * g ** 3


def max_chunk_rows(m, budget_bytes, itemsize=8):
    """Largest row-chunk r with an r x m distance block inside the budget."""
    return int(budget_bytes // (m * itemsize))


def max_kernel_subsample(budget_bytes, n_matrices=3, itemsize=8):
    """Largest m so that n_matrices m x m blocks fit (e.g. XX, YY, XY for an MMD)."""
    return int(np.floor(np.sqrt(budget_bytes / (n_matrices * itemsize))))


def chunked_nn_sqdist(A, B, chunk):
    out = np.empty(A.shape[0])
    bb = (B ** 2).sum(1)
    for i in range(0, A.shape[0], chunk):
        a = A[i:i + chunk]
        d = (a ** 2).sum(1)[:, None] + bb[None] - 2 * a @ B.T
        out[i:i + chunk] = np.maximum(d.min(1), 0)
    return out


def measure_throughput(size=400, reps=5):
    a = np.random.default_rng(0).normal(size=(size, size))
    t0 = time.perf_counter()
    for _ in range(reps):
        a @ a
    dt = time.perf_counter() - t0
    return 2.0 * size ** 3 * reps / dt


def plan(n, g, pcs, val_cells, mem_gb=8.0, flops_per_s=2e9):
    budget = mem_gb * GB
    steps = [
        ("dense float32 matrix", dense_bytes(n, g), 0.0),
        ("PCA on the full matrix", dense_bytes(n, g, 8) + g * g * 8, pca_flops(n, g)),
        ("all-pairs distances in PCA space (kNN)", pairwise_bytes(n, n), pairwise_flops(n, n, pcs)),
        ("kernel metric on validation subsample (3 blocks)", 3 * pairwise_bytes(val_cells, val_cells),
         3 * pairwise_flops(val_cells, val_cells, pcs)),
    ]
    rows = []
    for name, mem, fl in steps:
        rows.append({"step": name, "memory_GB": _r(mem / GB), "fits": bool(mem <= budget),
                     "est_seconds": _r(fl / flops_per_s, 1)})
    return {"scenario": {"cells": n, "genes": g, "pcs": pcs, "validation_cells": val_cells,
                         "memory_budget_GB": mem_gb, "assumed_flops_per_s": flops_per_s},
            "steps": rows,
            "largest_knn_row_chunk": max_chunk_rows(n, 0.25 * budget),
            "largest_kernel_subsample": max_kernel_subsample(0.25 * budget)}


def run(seed, measure=False):
    rng = np.random.default_rng(seed)
    A = rng.normal(size=(500, 20))
    B = rng.normal(size=(800, 20))
    full = np.maximum(((A[:, None] - B[None]) ** 2).sum(2).min(1), 0)
    chunked = chunked_nn_sqdist(A, B, chunk=int(rng.integers(7, 97)))
    fl = measure_throughput() if measure else 2e9
    return {
        "seed": seed,
        "plans": [plan(30000, 500, 30, 5000, flops_per_s=fl),
                  plan(150000, 2000, 50, 10000, flops_per_s=fl)],
        "chunked_nn_equals_full": float(np.max(np.abs(full - chunked))) < 1e-8,
        "note": "scenario sizes are illustrative; throughput is " + ("measured" if measure else "assumed"),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--measure", action="store_true", help="time a matmul (non-deterministic)")
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed, a.measure), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
