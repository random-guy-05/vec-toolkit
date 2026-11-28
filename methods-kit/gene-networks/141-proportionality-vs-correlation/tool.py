#!/usr/bin/env python3
"""Methods Kit 141: proportionality versus correlation for compositional expression.

Sequencing counts only tell you the relative share of each gene in a cell, because the
total depends on how deeply the cell was sampled. Pearson correlation of such data mixes
real co-regulation with depth and with closure (shares must sum to one). Proportionality
(rho_p) works on log-ratios, so it ignores the unknown per-cell scale by construction.

This item implements the centred log-ratio (clr) transform and rho_p on it, and compares
both with Pearson correlation on synthetic counts with planted co-regulated gene pairs.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def clr(X, pseudo=0.5):
    """Centred log-ratio per cell. X: (cells, genes) non-negative. A pseudocount handles zeros."""
    L = np.log(np.asarray(X, float) + pseudo)
    return L - L.mean(axis=1, keepdims=True)


def rho_p(X, pseudo=0.5):
    """Proportionality coefficient rho_p = 1 - var(zi - zj) / (var(zi) + var(zj)) on clr values z.

    Algebraically equal to 2 cov(zi, zj) / (var(zi) + var(zj)). Lies in [-1, 1]; it is 1 when two
    genes keep a constant ratio across cells. Returns a (genes, genes) matrix.
    """
    Z = clr(X, pseudo)
    C = np.cov(Z, rowvar=False)
    v = np.diag(C)
    R = 2.0 * C / (v[:, None] + v[None, :])
    np.fill_diagonal(R, 1.0)
    return R


def _rankdata(a):
    a = np.asarray(a, float)
    _, inv, cnt = np.unique(a, return_inverse=True, return_counts=True)
    return (np.cumsum(cnt) - (cnt - 1) / 2.0)[inv]


def auc(pos, neg):
    """Probability a random positive outranks a random negative (ties count one half)."""
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    r = _rankdata(np.concatenate([pos, neg]))
    return (r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2.0) / (len(pos) * len(neg))


def simulate_counts(rng, n_cells=300, n_pairs=20, n_free=20, depth_sd=1.5, driver_sd=0.3):
    """Absolute abundance -> depth-scaled Poisson counts.

    Genes 0..n_pairs-1 are drivers; genes n_pairs..2*n_pairs-1 follow them at a fixed ratio with
    a little multiplicative noise; the last n_free genes are independent. Every cell is
    multiplied by one lognormal depth factor, which is what makes raw correlations misleading.
    Returns counts (cells, genes) and the boolean planted-pair matrix.
    """
    G = 2 * n_pairs + n_free
    base = rng.uniform(np.log(3), np.log(600), G)
    logab = np.tile(base, (n_cells, 1))
    drv = rng.normal(0, driver_sd, (n_cells, n_pairs))
    logab[:, :n_pairs] += drv
    logab[:, n_pairs:2 * n_pairs] += drv + rng.normal(0, 0.3, (n_cells, n_pairs))
    logab[:, 2 * n_pairs:] += rng.normal(0, driver_sd, (n_cells, n_free))
    depth = np.exp(rng.normal(0, depth_sd, (n_cells, 1)))
    X = rng.poisson(np.exp(logab) * depth).astype(float)
    truth = np.zeros((G, G), bool)
    for k in range(n_pairs):
        truth[k, n_pairs + k] = truth[n_pairs + k, k] = True
    return X, truth


def pair_auc(M, truth):
    iu = np.triu_indices(len(truth), 1)
    t = truth[iu]
    return auc(M[iu][t], M[iu][~t])


def fpr_at_recall(M, truth, recall=0.9):
    """Fraction of unrelated pairs scoring above the cut that keeps `recall` of the planted pairs."""
    iu = np.triu_indices(len(truth), 1)
    t = truth[iu]
    cut = np.quantile(M[iu][t], 1.0 - recall)
    return float((M[iu][~t] >= cut).mean())


def closure_artifact(rng, n_cells=400, n_genes=30):
    """Independent absolute abundances; one very abundant, variable gene dominates the total.

    Returns the mean correlation of the dominant gene with the others in absolute abundance, in
    closed shares, and the mean rho_p (clr) computed from shares.
    """
    ab = rng.lognormal(np.log(20), 0.3, (n_cells, n_genes))
    ab[:, 0] = rng.lognormal(np.log(2000), 0.5, n_cells)
    shares = ab / ab.sum(1, keepdims=True)
    c_abs = np.corrcoef(ab.T)[0, 1:].mean()
    c_sh = np.corrcoef(shares.T)[0, 1:].mean()
    # rho_p on shares: clr(shares) == clr(abundance), so shares can be passed with pseudo=0
    rp = rho_p(shares, pseudo=0.0)[0, 1:].mean()
    rp_abs = rho_p(ab, pseudo=0.0)[0, 1:].mean()
    return c_abs, c_sh, rp, rp_abs


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, truth = simulate_counts(rng)
    depth_corr = np.corrcoef(X.T)
    iu = np.triu_indices(len(truth), 1)
    shares = X / X.sum(1, keepdims=True)
    log_corr = np.corrcoef(np.log(shares + 1e-4).T)
    out = {
        "item": "141-proportionality-vs-correlation", "seed": seed,
        "n_cells": int(X.shape[0]), "n_genes": int(X.shape[1]),
        "planted_pairs": int(truth[iu].sum()), "all_pairs": int(len(iu[0])),
        "mean_pearson_raw_counts_unrelated_pairs": _r(depth_corr[iu][~truth[iu]].mean()),
        "mean_rho_p_unrelated_pairs": _r(rho_p(X)[iu][~truth[iu]].mean()),
        "auc_planted_vs_other_pairs": {
            "pearson_raw_counts": _r(pair_auc(depth_corr, truth)),
            "pearson_log_shares": _r(pair_auc(log_corr, truth)),
            "rho_p_clr": _r(pair_auc(rho_p(X), truth)),
        },
        "fraction_of_unrelated_pairs_called_at_90pct_recall": {
            "pearson_raw_counts": _r(fpr_at_recall(depth_corr, truth)),
            "pearson_log_shares": _r(fpr_at_recall(log_corr, truth)),
            "rho_p_clr": _r(fpr_at_recall(rho_p(X), truth)),
        },
    }
    scale = np.exp(rng.normal(0, 1.5, (X.shape[0], 1)))
    out["max_abs_change_in_rho_p_when_every_cell_is_rescaled"] = _r(
        np.abs(rho_p((X + 1) * scale, pseudo=0.0) - rho_p(X + 1, pseudo=0.0)).max(), 10)
    c_abs, c_sh, rp, rp_abs = closure_artifact(rng)
    out["closure_artifact_dominant_gene_vs_others"] = {
        "mean_pearson_absolute": _r(c_abs), "mean_pearson_shares": _r(c_sh),
        "mean_rho_p_from_shares": _r(rp), "mean_rho_p_from_absolute": _r(rp_abs)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
