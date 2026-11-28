#!/usr/bin/env python3
"""Methods Kit 049: double dipping, or why DE p-values on data-derived clusters are invalid (teach).

The usual workflow clusters cells, then asks which genes differ between clusters. But the
clusters were chosen because the cells differ, so a test that assumes the groups were fixed
in advance is asked a question whose answer was already built in. Even on one homogeneous
population, clustering into two groups and testing every gene produces tiny p-values
(Zhang, Kamath & Tse, Cell Systems 2019; Gao, Bien & Witten, JASA 2022, treat this as a
selective-inference problem; count splitting, item 050, is one fix). This item measures
the false-positive rate directly in four settings.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def sqdist(A, B):
    """Squared Euclidean distances between the rows of A and the rows of B."""
    d = (A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2.0 * A @ B.T
    return np.maximum(d, 0.0)

def kmeans(X, k, rng, n_init=5, n_iter=100):
    """Lloyd's algorithm with k-means++ seeding. Returns (labels, centres, inertia)."""
    best = None
    for _ in range(n_init):
        C = [X[rng.integers(len(X))]]
        for _ in range(1, k):
            d2 = sqdist(X, np.array(C)).min(1)
            if d2.sum() <= 0:
                C.append(X[rng.integers(len(X))])
            else:
                C.append(X[rng.choice(len(X), p=d2 / d2.sum())])
        C = np.array(C, float)
        for _ in range(n_iter):
            lab = sqdist(X, C).argmin(1)
            newC = np.array([X[lab == j].mean(0) if np.any(lab == j) else C[j] for j in range(k)])
            if np.allclose(newC, C):
                break
            C = newC
        d = sqdist(X, C)
        lab = d.argmin(1)
        inertia = float(d[np.arange(len(X)), lab].sum())
        if best is None or inertia < best[2]:
            best = (lab, C, inertia)
    return best


def welch_z_pvalues(X, lab):
    """Two-sided Welch test per gene (normal approximation to the t reference; fine for
    >= 30 cells per group). X: cells x genes, lab: 0/1."""
    a, b = X[lab == 0], X[lab == 1]
    z = (a.mean(0) - b.mean(0)) / np.sqrt(a.var(0, ddof=1) / len(a) + b.var(0, ddof=1) / len(b))
    return np.array([math.erfc(abs(v) / math.sqrt(2)) for v in z])


def two_means_labels(X, rng):
    return kmeans(X, 2, rng, n_init=3)[0]


def correlated_genes(rng, n, g, rho):
    """Gaussian expression where every pair of genes has correlation rho (one shared factor)."""
    f = rng.normal(size=(n, 1))
    return math.sqrt(rho) * f + math.sqrt(1 - rho) * rng.normal(size=(n, g))


def false_positive_rates(setting, reps=20, n=200, g=100, seed=0, alpha=0.05):
    """Fraction of genes with p < alpha, averaged over reps, when there is NO real group structure.
    settings: 'random_labels', 'cluster_then_test_same_genes', 'cluster_on_independent_genes',
    'cluster_on_correlated_genes'."""
    rates, bonf = [], []
    for r in range(reps):
        rng = np.random.default_rng(seed * 1000 + r)
        if setting == "cluster_on_correlated_genes":
            X = correlated_genes(rng, n, g, 0.5)
        else:
            X = rng.normal(size=(n, g))
        half = g // 2
        if setting == "random_labels":
            lab = rng.permutation(np.arange(n) % 2)
            p = welch_z_pvalues(X, lab)
        elif setting == "cluster_then_test_same_genes":
            lab = two_means_labels(X, rng)
            p = welch_z_pvalues(X, lab)
        else:   # cluster on the first half of the genes, test the second half
            lab = two_means_labels(X[:, :half], rng)
            p = welch_z_pvalues(X[:, half:], lab)
        rates.append(np.mean(p < alpha))
        bonf.append(np.sum(p < alpha / len(p)))
    return float(np.mean(rates)), float(np.mean(bonf))


def run_demo(seed=7):
    out = {}
    for s in ("random_labels", "cluster_then_test_same_genes", "cluster_on_independent_genes",
              "cluster_on_correlated_genes"):
        rate, bonf = false_positive_rates(s, seed=seed)
        out[s] = {"fraction_of_genes_p_below_0.05": _r(rate, 3), "mean_genes_passing_bonferroni": _r(bonf, 2)}
    by_genes = {}
    for g in (2, 10, 50, 200):
        by_genes[str(g)] = _r(false_positive_rates("cluster_then_test_same_genes", g=g, seed=seed)[0], 3)
    return {"item": "049-double-dipping", "seed": seed,
            "null_population": "200 cells, 100 genes, no discrete groups",
            "false_positive_rates": out,
            "cluster_then_test_by_number_of_genes": by_genes}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
