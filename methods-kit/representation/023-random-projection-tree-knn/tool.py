#!/usr/bin/env python3
"""Methods Kit 023: approximate kNN by random-projection trees, measured by recall.

Exact nearest-neighbour search costs O(n^2) distances. A random-projection tree
splits the data at the median of a random 1D projection, recursively, until each
leaf holds a few points; points that share a leaf are likely to be near each
other. One tree misses neighbours that sit across a split, so a forest of
independent trees is used and each point's candidates are the union of its
leaf-mates. The exact distances are then computed only among the candidates.
This item implements a forest, brute-force kNN for reference, and the recall
metric, and shows how recall rises with trees and leaf size.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def build_tree(X, leaf_size, rng):
    """One random-projection tree. Returns an int array leaf_id (n,) giving each point's leaf."""
    n = len(X)
    leaf = np.zeros(n, np.int64)
    next_id = 0
    stack = [np.arange(n)]
    while stack:
        idx = stack.pop()
        if len(idx) <= leaf_size:
            leaf[idx] = next_id
            next_id += 1
            continue
        w = rng.standard_normal(X.shape[1])
        proj = X[idx] @ w
        order = np.argsort(proj, kind="stable")
        half = len(idx) // 2                       # median split: balanced tree
        stack.append(idx[order[:half]])
        stack.append(idx[order[half:]])
    return leaf


def build_forest(X, n_trees, leaf_size, seed=0):
    """List of leaf-id arrays. Trees are drawn from one stream, so a forest of T trees is a
    prefix of a forest of T+1 trees with the same seed."""
    rng = np.random.default_rng(seed)
    return [build_tree(X, leaf_size, rng) for _ in range(n_trees)]


def candidates(leaves, i):
    """Union of the leaf-mates of point i over all trees (excluding i)."""
    parts = [np.nonzero(l == l[i])[0] for l in leaves]
    c = np.unique(np.concatenate(parts))
    return c[c != i]


def forest_knn(X, k, n_trees=8, leaf_size=30, seed=0):
    """Approximate k nearest neighbours of every point. Returns (idx (n,k), dist (n,k), n_candidates (n,)).
    Rows are padded with -1 / inf when a point has fewer than k candidates."""
    n = len(X)
    leaves = build_forest(X, n_trees, leaf_size, seed)
    idx = -np.ones((n, k), np.int64)
    dist = np.full((n, k), np.inf)
    ncand = np.zeros(n, np.int64)
    for i in range(n):
        c = candidates(leaves, i)
        ncand[i] = len(c)
        d = np.linalg.norm(X[c] - X[i], axis=1)
        o = np.argsort(d, kind="stable")[:k]
        idx[i, :len(o)] = c[o]
        dist[i, :len(o)] = d[o]
    return idx, dist, ncand


def brute_knn(X, k, chunk=512):
    """Exact kNN reference (self excluded)."""
    n = len(X)
    sq = (X * X).sum(1)
    out = np.zeros((n, k), np.int64)
    for s in range(0, n, chunk):
        d2 = sq[s:s + chunk, None] + sq[None] - 2 * X[s:s + chunk] @ X.T
        d2[np.arange(len(d2)), np.arange(s, s + len(d2))] = np.inf
        part = np.argpartition(d2, k - 1, axis=1)[:, :k]
        o = np.argsort(np.take_along_axis(d2, part, 1), axis=1)
        out[s:s + chunk] = np.take_along_axis(part, o, 1)
    return out


def recall(approx_idx, exact_idx):
    """Mean fraction of the exact k neighbours found, per point averaged."""
    k = exact_idx.shape[1]
    hits = [len(set(a[a >= 0]) & set(e)) for a, e in zip(approx_idx, exact_idx)]
    return float(np.mean(hits) / k)


def make_data(rng, n=2000, d=50, intrinsic=5, n_clusters=6):
    """Cells with low intrinsic dimension embedded in d dimensions, plus small isotropic noise."""
    centres = rng.standard_normal((n_clusters, intrinsic)) * 3
    lab = rng.integers(0, n_clusters, n)
    Z = centres[lab] + rng.standard_normal((n, intrinsic))
    B, _ = np.linalg.qr(rng.standard_normal((d, intrinsic)))
    return Z @ B.T + 0.1 * rng.standard_normal((n, d))


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X = make_data(rng)
    n, k = len(X), 15
    exact = brute_knn(X, k)
    by_trees = {}
    for T in (1, 2, 4, 8, 16):
        idx, _, nc = forest_knn(X, k, n_trees=T, leaf_size=20, seed=seed)
        by_trees["trees_%d" % T] = {"recall": _r(recall(idx, exact)),
                                    "mean_candidates": _r(nc.mean(), 1),
                                    "fraction_of_all_pairs_checked": _r(nc.mean() / (n - 1), 4)}
    by_leaf = {}
    for L in (10, 20, 40, 80, 160):
        idx, _, nc = forest_knn(X, k, n_trees=4, leaf_size=L, seed=seed)
        by_leaf["leaf_%d" % L] = {"recall": _r(recall(idx, exact)), "mean_candidates": _r(nc.mean(), 1)}
    # points whose leaf-mates miss a neighbour: do wrong neighbours at least come out close?
    idx, dist, _ = forest_knn(X, k, n_trees=4, leaf_size=20, seed=seed)
    d_exact = np.linalg.norm(X[:, None, :] - X[exact], axis=2)
    return {"item": "023-random-projection-tree-knn", "seed": seed, "n_cells": n, "dim": X.shape[1],
            "k": k, "by_number_of_trees_leaf_20": by_trees, "by_leaf_size_4_trees": by_leaf,
            "mean_kth_neighbour_distance_ratio_4_trees": _r(np.mean(dist[:, -1] / d_exact[:, -1]), 4)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
