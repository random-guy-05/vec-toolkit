#!/usr/bin/env python3
"""Methods Kit 054: finding rare cell types with local-outlier scores.

A rare population (a few cells of a transient or small cell type) is easy to lose: it does
not form its own cluster at the usual resolution. The local outlier factor (Breunig et al.,
SIGMOD 2000) scores each cell by how much sparser its neighbourhood is than the
neighbourhoods of its own neighbours; about 1 means "as dense as my neighbours", well above 1
means "isolated relative to where I live". The parameter k matters in a way that is easy to
miss: a rare group with m cells is invisible when k < m, because its members then
neighbour each other. This item implements LOF and measures detection against k.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def make_blobs(rng, k, n_per, dim, sep, sd=1.0):
    """k Gaussian clusters with random centres (scale `sep`) and isotropic noise `sd`."""
    centres = rng.normal(0, sep, (k, dim))
    lab = np.repeat(np.arange(k), n_per)
    return centres[lab] + rng.normal(0, sd, (k * n_per, dim)), lab

def sqdist(A, B):
    """Squared Euclidean distances between the rows of A and the rows of B."""
    d = (A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2.0 * A @ B.T
    return np.maximum(d, 0.0)


def lof(X, k):
    """Local outlier factor of every row of X (neighbourhood = the k nearest points)."""
    D = np.sqrt(sqdist(X, X))
    np.fill_diagonal(D, np.inf)
    idx = np.argsort(D, axis=1, kind="stable")[:, :k]
    kdist = np.take_along_axis(D, idx[:, -1:], 1)[:, 0]
    dk = np.take_along_axis(D, idx, 1)
    reach = np.maximum(kdist[idx], dk)               # reach-dist_k(p, o) = max(kdist(o), d(p, o))
    lrd = 1.0 / np.maximum(reach.mean(1), 1e-12)     # local reachability density
    return lrd[idx].mean(1) / lrd


def knn_distance_score(X, k):
    """Baseline: mean distance to the k nearest neighbours (global, not relative)."""
    D = np.sqrt(sqdist(X, X))
    np.fill_diagonal(D, np.inf)
    return np.sort(D, axis=1)[:, :k].mean(1)


def auroc(score, positive):
    """Probability that a random positive outscores a random negative (ties 1/2)."""
    s1, s0 = score[positive], score[~positive]
    return float((np.mean(s1[:, None] > s0[None, :]) + 0.5 * np.mean(s1[:, None] == s0[None, :])))


def make_cells(rng, n_main=450, n_rare=10, n_single=5, dim=8):
    """Three main populations, one tight rare population of n_rare cells, and a few isolated cells."""
    X, _ = make_blobs(rng, 3, n_main, dim, 2.5)
    centre = rng.normal(0, 2.5, dim)
    rare = centre + rng.normal(0, 0.35, (n_rare, dim))
    singles = rng.uniform(-9, 9, (n_single, dim))
    Y = np.vstack([X, rare, singles])
    kind = np.array([0] * len(X) + [1] * n_rare + [2] * n_single)
    return Y, kind


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, kind = make_cells(rng)
    rare, single = kind == 1, kind == 2
    main = kind == 0
    rows = {}
    for k in (3, 5, 10, 15, 30):
        s = lof(X, k)
        rows["k_%d" % k] = {"median_LOF_main_cells": _r(np.median(s[main]), 3),
                            "median_LOF_rare_group": _r(np.median(s[rare]), 3),
                            "median_LOF_isolated_cells": _r(np.median(s[single]), 3),
                            "AUROC_rare_vs_main": _r(auroc(s[kind <= 1], rare[kind <= 1]), 3),
                            "AUROC_rare_vs_main_knn_distance_baseline": _r(
                                auroc(knn_distance_score(X, k)[kind <= 1], rare[kind <= 1]), 3)}
    return {"item": "054-rare-cells-lof", "seed": seed, "n_cells": int(len(X)),
            "rare_group_size": int(rare.sum()), "isolated_cells": int(single.sum()),
            "by_neighbourhood_size_k": rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
