#!/usr/bin/env python3
"""Methods Kit 122: separating the effects of several guides per cell with a linear model.

At high multiplicity of infection a cell carries several guides, so "cells
with guide A versus cells without it" mixes in the effects of every other
guide those cells happen to carry. When guides co-occur (shared vector
batches, linked loci, uneven MOI) that contrast is biased. Regressing each
gene on all guide indicators at once, plus technical covariates, gives each
guide its own adjusted effect and a standard error.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def design_matrix(calls, covariates=None):
    """[intercept | guide indicators | covariates]; calls is (cells, guides) 0/1."""
    cols = [np.ones((calls.shape[0], 1)), calls.astype(float)]
    if covariates is not None:
        cols.append(np.asarray(covariates, float).reshape(len(calls), -1))
    return np.hstack(cols)


def fit_ols(Y, X, ridge=0.0):
    """Per-gene least squares. Y (cells, genes), X (cells, p).
    Returns coef (p, genes), se (p, genes), df. ridge > 0 shrinks all
    coefficients except the intercept (column 0)."""
    n, p = X.shape
    pen = ridge * np.eye(p)
    pen[0, 0] = 0.0
    A = np.linalg.inv(X.T @ X + pen)
    B = A @ X.T @ Y
    res = Y - X @ B
    df = n - p
    s2 = (res ** 2).sum(0) / df
    se = np.sqrt(np.outer(np.diag(A @ (X.T @ X) @ A), s2))
    return B, se, df


def naive_contrast(Y, calls):
    """Per guide: mean(Y | guide present) - mean(Y | guide absent)."""
    out = np.zeros((calls.shape[1], Y.shape[1]))
    for g in range(calls.shape[1]):
        m = calls[:, g] > 0
        out[g] = Y[m].mean(0) - Y[~m].mean(0)
    return out


def simulate(rng, n=3000, G=6, P=40, noise=1.0):
    """Guides 0 and 1 co-occur strongly (guide 1 is carried by 70% of guide-0 cells,
    5% of the rest). Guide 0 lowers genes 0-4, guide 1 lowers genes 5-9."""
    calls = (rng.random((n, G)) < 0.15).astype(int)
    calls[:, 1] = np.where(calls[:, 0] == 1, rng.random(n) < 0.7, rng.random(n) < 0.05)
    B = np.zeros((G, P))
    B[0, :5] = -1.0
    B[1, 5:10] = -1.0
    B[2, 10:15] = 0.6
    depth = rng.normal(0, 1, n)
    Y = calls @ B + np.outer(depth, rng.normal(0.5, 0.2, P)) + rng.normal(0, noise, (n, P)) + 3.0
    return Y, calls, depth, B


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    Y, calls, depth, B = simulate(rng)
    X = design_matrix(calls, depth)
    coef, se, df = fit_ols(Y, X)
    est = coef[1:1 + calls.shape[1]]
    z = est / se[1:1 + calls.shape[1]]
    naive = naive_contrast(Y, calls)
    null = B == 0
    out = {
        "n_cells": int(len(Y)),
        "guide_pair_cooccurrence": {
            "P(guide1 | guide0)": _r(calls[calls[:, 0] == 1, 1].mean(), 3),
            "P(guide1 | no guide0)": _r(calls[calls[:, 0] == 0, 1].mean(), 3)},
        "true_effect_guide1_on_genes_0_4": 0.0,
        "naive_contrast_guide1_on_genes_0_4": _r(naive[1, :5].mean(), 3),
        "regression_guide1_on_genes_0_4": _r(est[1, :5].mean(), 3),
        "true_effect_guide1_on_genes_5_9": -1.0,
        "naive_contrast_guide1_on_genes_5_9": _r(naive[1, 5:10].mean(), 3),
        "regression_guide1_on_genes_5_9": _r(est[1, 5:10].mean(), 3),
        "mean_abs_error_all_effects": {"naive": _r(np.abs(naive - B).mean()), "regression": _r(np.abs(est - B).mean())},
        "false_positive_rate_at_abs_z_gt_1.96": {
            "naive_t": None,
            "regression": _r((np.abs(z[null]) > 1.96).mean(), 3)},
    }
    zn = naive / (est / z)   # naive contrast on the regression's standard-error scale
    out["false_positive_rate_at_abs_z_gt_1.96"]["naive_t"] = _r((np.abs(zn[null]) > 1.96).mean(), 3)
    return {"item": "122-multi-guide-linear-model", "seed": seed, **out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
