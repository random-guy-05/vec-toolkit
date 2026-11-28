#!/usr/bin/env python3
"""Methods Kit 006: simulated doublets and a kNN doublet score.

Two cells captured in one droplet give a profile that looks like a mixture of
two types. The idea: make artificial doublets by adding the counts of random
pairs of observed cells, embed observed and artificial cells together, and call
an observed cell doublet-like if many of its nearest neighbours are artificial.
Artificial doublets land where real heterotypic doublets sit, between clusters,
and are rare near genuine cell states.

This item implements the score and checks it on planted doublets: heterotypic
doublets (two cell types) should be found, homotypic doublets (two cells of the
same type) cannot be told from single cells of that type by this method.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def auc(score, positive):
    s = np.asarray(score, float)
    pos, neg = s[positive], s[~positive]
    return float((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean())


def simulate(seed, sizes=(300, 300, 200), n_genes=300, n_markers=30, doublet_rate=0.1):
    """Singlets of several types, plus doublets made from two random singlets' expected profiles.

    Returns counts X, boolean is_doublet, boolean heterotypic (doublet whose parents differ).
    """
    rng = np.random.default_rng(seed)
    base = np.exp(rng.normal(np.log(0.5), 1.0, n_genes))
    prof = []
    for t in range(len(sizes)):
        q = base.copy()
        q[rng.choice(n_genes, n_markers, replace=False)] *= 12.0
        prof.append(q / q.sum())
    typ = np.repeat(np.arange(len(sizes)), sizes)
    depth = np.exp(rng.normal(np.log(1500), 0.3, len(typ)))
    M = depth[:, None] * np.array(prof)[typ]
    n_d = int(doublet_rate * len(typ) / (1 - doublet_rate))
    a = rng.integers(0, len(typ), n_d)
    b = rng.integers(0, len(typ), n_d)
    Md = M[a] + M[b]                                  # two cells' worth of RNA
    X = rng.poisson(np.vstack([M, Md])).astype(float)
    is_d = np.r_[np.zeros(len(typ), bool), np.ones(n_d, bool)]
    hetero = np.r_[np.zeros(len(typ), bool), typ[a] != typ[b]]
    return X, is_d, hetero


def _embed(X, mean_total, gene_mean=None, vt=None, n_pcs=10):
    L = np.log1p(X / X.sum(1, keepdims=True) * mean_total)
    if gene_mean is None:
        gene_mean = L.mean(0)
        _, _, vt = np.linalg.svd(L - gene_mean, full_matrices=False)
        vt = vt[:n_pcs]
    return (L - gene_mean) @ vt.T, gene_mean, vt


def doublet_scores(X, sim_ratio=2.0, k=None, n_pcs=10, seed=0):
    """kNN doublet score in [0, 1] for every observed cell.

    1. Make `sim_ratio * n_cells` artificial doublets by summing random pairs of observed cells.
    2. Library-normalise, log, and fit PCA on the OBSERVED cells only.
    3. Project artificial doublets into the same space.
    4. For each observed cell, the score is the fraction of its k nearest neighbours
       (among all other observed plus all artificial cells) that are artificial.
    """
    X = np.asarray(X, float)
    n = len(X)
    rng = np.random.default_rng(seed)
    if k is None:
        k = int(round(0.5 * np.sqrt(n * (1 + sim_ratio))))
    m = int(sim_ratio * n)
    sim = X[rng.integers(0, n, m)] + X[rng.integers(0, n, m)]
    mean_total = float(X.sum(1).mean())
    Zo, mu, vt = _embed(X, mean_total, n_pcs=n_pcs)
    Zs, _, _ = _embed(sim, mean_total, mu, vt)
    Z = np.vstack([Zo, Zs])
    is_sim = np.r_[np.zeros(n, bool), np.ones(m, bool)]
    d2 = ((Zo[:, None, :] - Z[None, :, :]) ** 2).sum(2)
    d2[np.arange(n), np.arange(n)] = np.inf              # a cell is not its own neighbour
    nn = np.argpartition(d2, k, axis=1)[:, :k]
    return is_sim[nn].mean(1)


def run_demo(seed=7):
    X, is_d, hetero = simulate(seed)
    sc = doublet_scores(X, seed=seed)
    n_called = int(is_d.sum())
    top = np.argsort(-sc, kind="stable")[:n_called]
    homo = is_d & ~hetero
    called = np.zeros(len(sc), bool)
    called[top] = True
    single = ~is_d
    het_mask = single | hetero
    hom_mask = single | homo
    return {"item": "006-simulated-doublets-knn-score", "seed": seed,
            "n_cells": int(len(X)), "n_doublets": n_called,
            "n_heterotypic": int(hetero.sum()), "n_homotypic": int(homo.sum()),
            "auc_heterotypic_vs_singlets": _r(auc(sc[het_mask], hetero[het_mask]), 3),
            "auc_homotypic_vs_singlets": _r(auc(sc[hom_mask], homo[hom_mask]), 3),
            "mean_score": {"singlets": _r(sc[single].mean(), 3), "heterotypic": _r(sc[hetero].mean(), 3),
                           "homotypic": _r(sc[homo].mean(), 3)},
            "top_n_doublets_called": {"precision": _r(is_d[called].mean(), 3),
                                       "recall_heterotypic": _r(called[hetero].mean(), 3),
                                       "recall_homotypic": _r(called[homo].mean(), 3)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
