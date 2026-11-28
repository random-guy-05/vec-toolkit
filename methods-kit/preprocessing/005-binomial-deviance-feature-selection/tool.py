#!/usr/bin/env python3
"""Methods Kit 005: binomial-deviance feature selection.

If every gene were expressed at the same relative level in every cell, the count
of gene g in cell c would be Binomial(n_c, pi_g) with n_c the cell total and pi_g
the gene's share of all counts. The deviance of that null model, summed over
cells, is a likelihood-ratio statistic that is large for genes that are not
constant: it needs no size factors, no log transform and no dispersion estimate.
This item implements it, checks the closed forms (zero for a perfectly constant
gene, about n_cells - 1 under the null) and ranks planted genes.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def _xlogx_over(a, b):
    """a * log(a / b) with the convention 0 * log(0) = 0."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    pos = a > 0
    return np.where(pos, a * np.log(np.where(pos, a, 1.0) / np.where(b > 0, b, 1.0)), 0.0)


def binomial_deviance(X):
    """Deviance of the constant-proportion binomial null, per gene.

    D_g = 2 sum_c [ x log(x / (n pi)) + (n - x) log((n - x) / (n (1 - pi))) ],
    pi_g = sum_c x_cg / sum_c n_c.
    """
    X = np.asarray(X, float)
    n = X.sum(1, keepdims=True)
    pi = X.sum(0, keepdims=True) / X.sum()
    mu = n * pi
    return 2.0 * (_xlogx_over(X, mu) + _xlogx_over(n - X, n - mu)).sum(0)


def deviance_residuals(X):
    """Signed per-entry deviance residuals, sign(x - mu) * sqrt(2 * d_cg)."""
    X = np.asarray(X, float)
    n = X.sum(1, keepdims=True)
    pi = X.sum(0, keepdims=True) / X.sum()
    mu = n * pi
    d = 2.0 * (_xlogx_over(X, mu) + _xlogx_over(n - X, n - mu))
    return np.sign(X - mu) * np.sqrt(np.maximum(d, 0.0))


def auc(score, positive):
    s = np.asarray(score, float)
    pos, neg = s[positive], s[~positive]
    return float((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean())


def log_variance(X, scale=1e4):
    """Reference score: variance of log(1 + scale * x / n_c)."""
    return np.log1p(X / X.sum(1, keepdims=True) * scale).var(0)


def simulate(seed, n_cells=800, n_genes=600, n_var=60, fold=2.5, depth_sd=0.6, structure=True):
    """Multinomial counts (the null model is exact) with planted genes up in a subpopulation."""
    rng = np.random.default_rng(seed)
    p = np.exp(rng.normal(np.log(2e-3), 1.1, n_genes))
    p /= p.sum()
    depth = np.maximum(np.round(np.exp(rng.normal(np.log(3000), depth_sd, n_cells))).astype(int), 50)
    sub = rng.random(n_cells) < 0.3
    var = np.zeros(n_genes, bool)
    var[rng.choice(n_genes, n_var, replace=False)] = True
    X = np.zeros((n_cells, n_genes))
    for c in range(n_cells):
        q = p.copy()
        if structure and sub[c]:
            q[var] *= fold
            q /= q.sum()
        X[c] = rng.multinomial(depth[c], q)
    return X, var, depth


def run_demo(seed=7):
    X, var, depth = simulate(seed)
    Xn, _, _ = simulate(seed + 100, structure=False)
    dev = binomial_deviance(X)
    devn = binomial_deviance(Xn)
    mean_n = Xn.mean(0)
    rich = mean_n >= 5
    lv = log_variance(X)
    tert = np.digitize(X.mean(0), np.quantile(X.mean(0), [1 / 3, 2 / 3]))
    out = {"item": "005-binomial-deviance-feature-selection", "seed": seed,
           "n_cells": int(X.shape[0]), "n_genes": int(X.shape[1]), "n_planted": int(var.sum()),
           "null_check": {
               "expected_deviance_n_cells_minus_1": int(Xn.shape[0] - 1),
               "mean_deviance_null_genes_with_mean_count_ge_5": _r(devn[rich].mean(), 1),
               "n_such_genes": int(rich.sum())},
           "auc_planted": {"binomial_deviance": _r(auc(dev, var), 3), "variance_of_log_normalised": _r(auc(lv, var), 3)},
           "auc_by_expression_tertile": {
               "binomial_deviance": [_r(auc(dev[tert == t], var[tert == t]), 3) for t in range(3)],
               "variance_of_log_normalised": [_r(auc(lv[tert == t], var[tert == t]), 3) for t in range(3)]},
           "null_data_rank_correlation_with_mean_expression": {
               "binomial_deviance": _r(np.corrcoef(np.argsort(np.argsort(devn)), np.argsort(np.argsort(mean_n)))[0, 1], 3),
               "variance_of_log_normalised": _r(np.corrcoef(np.argsort(np.argsort(log_variance(Xn))), np.argsort(np.argsort(mean_n)))[0, 1], 3)}}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
