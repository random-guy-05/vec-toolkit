#!/usr/bin/env python3
"""Methods Kit 002: analytic Pearson residuals for negative-binomial counts.

Instead of dividing by a size factor and taking a log, model each count as
negative binomial with mean mu_cg = n_c * p_g (cell depth times gene share) and
report (x - mu) / sd. No fitting is needed: n_c and p_g come from the margins of
the matrix. This item implements the residuals with clipping, and checks on
simulated counts that null genes get variance close to 1 at every expression
level (log-normalised values do not), that depth drops out, and that a planted
marker gene stands out.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def pearson_residuals(X, theta=100.0, clip="auto"):
    """Analytic Pearson residuals of a (cells, genes) count matrix.

    mu_cg = n_c * g_g / N with n_c the cell total, g_g the gene total and N the
    grand total; variance mu + mu^2 / theta (theta = inf gives the Poisson
    case). Residuals are clipped to +-sqrt(n_cells) when clip == "auto", to
    +-clip for a number, and not clipped for None. Genes with zero counts get 0.
    """
    X = np.asarray(X, float)
    n_c = X.sum(1)
    g = X.sum(0)
    mu = np.outer(n_c, g) / X.sum()
    var = mu + (mu * mu / theta if np.isfinite(theta) else 0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        R = np.where(var > 0, (X - mu) / np.sqrt(var), 0.0)
    if clip == "auto":
        clip = np.sqrt(X.shape[0])
    if clip is not None:
        R = np.clip(R, -clip, clip)
    return R


def log_normalise(X, scale=1e4):
    """The common alternative: log(1 + scale * x / n_c)."""
    X = np.asarray(X, float)
    return np.log1p(X / X.sum(1, keepdims=True) * scale)


def simulate(seed, n_cells=1000, n_genes=300, n_marker=20, theta=50.0, marker_frac=0.3, fold=4.0):
    """NB counts, lognormal depths, `n_marker` genes up `fold`-fold in a subpopulation."""
    rng = np.random.default_rng(seed)
    p = np.exp(rng.normal(np.log(2e-3), 1.2, n_genes))
    p /= p.sum()
    depth = np.exp(rng.normal(np.log(2000), 0.6, n_cells))
    sub = rng.random(n_cells) < marker_frac
    marker = np.zeros(n_genes, bool)
    marker[rng.choice(n_genes, n_marker, replace=False)] = True
    P = np.tile(p, (n_cells, 1))
    P[np.ix_(sub, marker)] *= fold
    mu = depth[:, None] * P / P.sum(1, keepdims=True)
    X = rng.poisson(mu * rng.gamma(theta, 1.0 / theta, mu.shape)).astype(float)
    return X, marker, sub, depth


def variance_by_expression(Z, X, null, n_bins=4):
    """Mean per-gene variance of Z within quantile bins of gene mean count (null genes only)."""
    m = X.mean(0)[null]
    v = Z.var(0)[null]
    edges = np.quantile(m, np.linspace(0, 1, n_bins + 1))
    idx = np.clip(np.searchsorted(edges, m, side="right") - 1, 0, n_bins - 1)
    return [_r(v[idx == b].mean(), 3) for b in range(n_bins)]


def run_demo(seed=7):
    X, marker, sub, depth = simulate(seed)
    null = ~marker
    R = pearson_residuals(X, theta=50.0)
    L = log_normalise(X)
    out = {"item": "002-analytic-pearson-residuals", "seed": seed,
           "n_cells": int(X.shape[0]), "n_genes": int(X.shape[1]),
           "null_gene_variance_by_expression_quartile": {
               "pearson_residuals_theta50": variance_by_expression(R, X, null),
               "log_normalised": variance_by_expression(L, X, null)}}
    out["theta_choice_null_variance_mean"] = {
        "theta_50_correct": _r(pearson_residuals(X, 50.0).var(0)[null].mean(), 3),
        "theta_100": _r(pearson_residuals(X, 100.0).var(0)[null].mean(), 3),
        "poisson_theta_inf": _r(pearson_residuals(X, np.inf).var(0)[null].mean(), 3)}
    out["marker_genes"] = {
        "mean_residual_variance_marker": _r(R.var(0)[marker].mean(), 3),
        "mean_residual_variance_null": _r(R.var(0)[null].mean(), 3),
        "mean_residual_in_subpopulation": _r(R[sub][:, marker].mean(), 3),
        "mean_residual_elsewhere": _r(R[~sub][:, marker].mean(), 3)}
    out["depth_dependence_corr_of_cell_mean_with_log_depth"] = {
        "pearson_residuals": _r(np.corrcoef(R[:, null].mean(1), np.log(depth))[0, 1], 3),
        "log_normalised": _r(np.corrcoef(L[:, null].mean(1), np.log(depth))[0, 1], 3)}
    out["clip_limit"] = _r(np.sqrt(X.shape[0]), 3)
    out["max_abs_residual_clipped"] = _r(np.abs(R).max(), 3)
    out["max_abs_residual_unclipped"] = _r(np.abs(pearson_residuals(X, 50.0, clip=None)).max(), 3)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
