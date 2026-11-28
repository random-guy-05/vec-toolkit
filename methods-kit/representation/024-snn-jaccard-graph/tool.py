#!/usr/bin/env python3
"""Methods Kit 024: shared-nearest-neighbour (Jaccard) graph weighting.

A kNN graph treats every edge equally, but two cells that are neighbours because
they sit in the same dense region are a stronger link than two cells joined by a
single stray edge between populations. The shared-nearest-neighbour (SNN) graph
re-weights each kNN edge by how much the two cells' neighbour lists overlap
(Jaccard index). Edges across a thin bridge get small weights; edges inside a
population get large ones. This item builds the SNN graph, checks it against a
set-based reference, and shows that thresholding it removes cross-population
edges.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def knn_indices(X, k):
    """Exact kNN (self excluded), (n, k)."""
    d2 = ((X[:, None, :] - X[None, :, :]) ** 2).sum(2)
    np.fill_diagonal(d2, np.inf)
    return np.argsort(d2, axis=1, kind="stable")[:, :k]


def membership(idx, include_self=True):
    """Boolean (n, n) matrix: M[i, j] = j is in the neighbour set of i (optionally with i itself)."""
    n = len(idx)
    M = np.zeros((n, n), bool)
    M[np.repeat(np.arange(n), idx.shape[1]), idx.ravel()] = True
    if include_self:
        M[np.arange(n), np.arange(n)] = True
    return M


def snn_weights(idx, include_self=True):
    """Jaccard weights of the kNN edges.

    Returns (rows, cols, w) over the union of directed kNN edges symmetrised
    (i<j, an edge exists if either cell lists the other). w = |N_i & N_j| / |N_i | N_j|.
    """
    M = membership(idx, include_self).astype(np.float64)
    inter = M @ M.T
    size = M.sum(1)
    union = size[:, None] + size[None, :] - inter
    J = inter / union
    A = membership(idx, include_self=False)
    A = A | A.T
    r, c = np.nonzero(np.triu(A, 1))
    return r, c, J[r, c]


def snn_weights_reference(idx, include_self=True):
    """Same quantity with Python sets, one edge at a time."""
    n = len(idx)
    sets = [set(idx[i].tolist()) | ({i} if include_self else set()) for i in range(n)]
    edges = set()
    for i in range(n):
        for j in idx[i]:
            edges.add((min(i, int(j)), max(i, int(j))))
    rows, cols, w = [], [], []
    for i, j in sorted(edges):
        rows.append(i)
        cols.append(j)
        w.append(len(sets[i] & sets[j]) / len(sets[i] | sets[j]))
    return np.array(rows), np.array(cols), np.array(w)


def prune(rows, cols, w, threshold):
    keep = w >= threshold
    return rows[keep], cols[keep], w[keep]


def make_two_densities(rng, n_each=200, d=3, gap=5.5, sd_dense=0.3, sd_sparse=1.5):
    """A tight population and a diffuse one, separated along the first axis."""
    A = sd_dense * rng.standard_normal((n_each, d))
    B = sd_sparse * rng.standard_normal((n_each, d)) + gap * np.eye(d)[0]
    return np.vstack([A, B]), np.r_[np.zeros(n_each, int), np.ones(n_each, int)]


def auc_low_is_positive(score, positive):
    """P(score of a random positive < score of a random negative), ties half (rank-sum form)."""
    pos, neg = score[positive], score[~positive]
    ranks = np.argsort(np.argsort(np.r_[-pos, -neg], kind="stable"), kind="stable") + 1.0
    return float((ranks[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def edge_retention(rows, cols, score, lab, cross, keep_fn, quantile):
    """Pick the cut that removes `quantile` of the cross-population edges, then report the
    fraction of within-population edges kept in each population."""
    cut = np.quantile(score[cross], quantile)
    keep = keep_fn(score, cut)
    out = {}
    for p in (0, 1):
        m = (lab[rows] == p) & (lab[cols] == p)
        out["population_%d" % p] = _r(keep[m].mean(), 3)
    return out


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, lab = make_two_densities(rng)
    k = 15
    idx = knn_indices(X, k)
    r, c, w = snn_weights(idx)
    length = np.linalg.norm(X[r] - X[c], axis=1)
    cross = lab[r] != lab[c]
    ref = snn_weights_reference(idx)
    res = {"item": "024-snn-jaccard-graph", "seed": seed, "n_cells": len(X), "k": k,
           "population_sd": [0.3, 1.5], "n_edges": int(len(w)), "n_cross_population_edges": int(cross.sum()),
           "max_abs_difference_vs_set_reference": _r(np.max(np.abs(ref[2] - w)), 12),
           "mean_snn_weight": {"within_population_0": _r(w[(lab[r] == 0) & (lab[c] == 0)].mean(), 3),
                               "within_population_1": _r(w[(lab[r] == 1) & (lab[c] == 1)].mean(), 3),
                               "cross_population": _r(w[cross].mean(), 3)},
           "mean_edge_length": {"within_population_0": _r(length[(lab[r] == 0) & (lab[c] == 0)].mean(), 3),
                                "within_population_1": _r(length[(lab[r] == 1) & (lab[c] == 1)].mean(), 3),
                                "cross_population": _r(length[cross].mean(), 3)},
           "auc_cross_edges_have_lower_weight": {"snn_jaccard": _r(auc_low_is_positive(w, cross), 3),
                                                  "negative_edge_length": _r(auc_low_is_positive(-length, cross), 3)}}
    res["keep_within_edges_when_cutting_70_percent_of_cross_edges"] = {
        "cut_on_snn_weight": edge_retention(r, c, w, lab, cross, lambda s, t: s >= t, 0.7),
        "cut_on_edge_length": edge_retention(r, c, length, lab, cross, lambda s, t: s <= t, 0.3)}
    return res


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
