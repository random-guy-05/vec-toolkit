#!/usr/bin/env python3
"""Methods Kit 001: size factors compared (library size, median-of-ratios, pooled deconvolution).

A size factor says how much deeper one cell was sequenced than another. Dividing by
the wrong one bends every downstream comparison. This item implements three
estimators in NumPy and checks them on counts with known true factors, in a dense
regime (where median-of-ratios works) and a sparse regime (where it cannot).
When one cell type expresses a large block of genes more strongly, library size
confuses that composition change with depth; the other two do not.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def library_size_factors(X):
    """Total counts per cell, scaled to mean 1."""
    s = np.asarray(X, float).sum(1)
    return s / s.mean()


def median_of_ratios_factors(X):
    """DESeq-style factors: median over genes of count / geometric-mean-count.

    Only genes with a positive count in every cell can enter the geometric mean,
    so this fails (ValueError) on sparse single-cell data. Scaled to mean 1.
    """
    X = np.asarray(X, float)
    ok = (X > 0).all(0)
    if ok.sum() < 5:
        raise ValueError("fewer than 5 genes are positive in every cell; use pooled deconvolution")
    L = np.log(X[:, ok])
    s = np.exp(np.median(L - L.mean(0), axis=1))
    return s / s.mean()


def deconvolution_factors(X, sizes=(21, 41, 61, 81), min_mean=0.5, ridge=1e-3):
    """Pooled size factors by deconvolution (idea of Lun et al. 2016).

    Cells are put on a ring ordered by library size (so each window mixes small
    and large cells). For each window of each size the pooled counts are
    compared with a reference profile; the median gene ratio estimates the SUM
    of the window's cell factors. The overdetermined linear system
    sum_{c in window} theta_c = ratio is solved by least squares, with a tiny
    pull towards library-size factors to fix the scale. Returns mean-1 factors.
    """
    X = np.asarray(X, float)
    n = len(X)
    lib = X.sum(1)
    order = np.argsort(lib, kind="stable")
    ring = np.concatenate([order[0::2], order[1::2][::-1]])
    ref = (X / lib[:, None]).mean(0) * lib.mean()          # mean library-normalised profile
    keep = ref >= min_mean
    if keep.sum() < 5:
        raise ValueError("too few genes above min_mean")
    rows, rhs = [], []
    for s in sizes:
        s = min(int(s), n)
        for start in range(n):
            idx = ring[(start + np.arange(s)) % n]
            pool = X[idx][:, keep].sum(0)
            a = np.zeros(n)
            a[idx] = 1.0
            rows.append(a)
            rhs.append(np.median(pool / ref[keep]))
    A = np.array(rows)
    b = np.array(rhs)
    lf = lib / lib.mean()
    A = np.vstack([A, ridge * np.eye(n)])
    b = np.concatenate([b, ridge * lf])
    theta = np.linalg.lstsq(A, b, rcond=None)[0]
    theta = np.maximum(theta, 1e-3 * np.median(np.abs(theta)))
    return theta / theta.mean()


def simulate(seed, n_cells=300, n_genes=400, regime="dense", up_frac=0.12, up_fold=8.0, phi=0.2):
    """Two cell types, true per-cell depth factors, and a composition change.

    Type B raises a random `up_frac` of genes by `up_fold`; all other genes are
    unchanged. Counts are negative binomial with mean sf * mu_type.
    """
    rng = np.random.default_rng(seed)
    centre = 30.0 if regime == "dense" else 1.5
    mu = np.exp(rng.normal(np.log(centre), 1.0, n_genes))
    mu_b = mu.copy()
    up = rng.choice(n_genes, int(up_frac * n_genes), replace=False)
    mu_b[up] *= up_fold
    typ = (np.arange(n_cells) >= n_cells // 2).astype(int)
    sf = np.exp(rng.normal(0, 0.4, n_cells))
    sf /= sf.mean()
    M = np.where(typ[:, None] == 1, mu_b[None, :], mu[None, :]) * sf[:, None]
    X = rng.poisson(M * rng.gamma(1 / phi, phi, M.shape)).astype(float)
    return X, sf, typ, mu, mu_b


def evaluate(est, sf, typ):
    """Within-type log error and the between-type bias (0 is unbiased)."""
    e = np.log(est) - np.log(sf)
    e = e - e.mean()
    bias = e[typ == 1].mean() - e[typ == 0].mean()
    within = np.concatenate([e[typ == t] - e[typ == t].mean() for t in (0, 1)])
    return {"type_bias_log": _r(bias, 4), "within_type_log_sd": _r(within.std(), 4)}


def run_demo(seed=7):
    out = {"item": "001-size-factors-compared", "seed": seed}
    for regime in ("dense", "sparse"):
        X, sf, typ, mu, mu_b = simulate(seed, regime=regime)
        res = {"mean_counts_per_cell": _r(X.sum(1).mean(), 1),
               "genes_positive_in_all_cells": int((X > 0).all(0).sum()),
               "predicted_library_size_bias_log": _r(np.log(mu_b.sum() / mu.sum()), 4)}
        res["library_size"] = evaluate(library_size_factors(X), sf, typ)
        try:
            res["median_of_ratios"] = evaluate(median_of_ratios_factors(X), sf, typ)
        except ValueError as e:
            res["median_of_ratios"] = "not computable: " + str(e)
        res["deconvolution"] = evaluate(deconvolution_factors(X), sf, typ)
        out[regime] = res
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
