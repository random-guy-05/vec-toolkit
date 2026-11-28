#!/usr/bin/env python3
"""Methods Kit 022: how many principal components? Parallel analysis versus the Marchenko-Pastur edge.

Two data-driven answers to "how many PCs carry signal?". Parallel analysis
(Horn 1965) compares each eigenvalue of the data covariance with the same
eigenvalue after every gene has been permuted independently across cells, which
keeps each gene's marginal distribution and destroys the correlations. The
random-matrix answer compares the eigenvalues with the upper edge of the
Marchenko-Pastur law, sigma^2 (1 + sqrt(p/n))^2, which is where pure noise
eigenvalues end when all genes share one noise variance. This item implements
both, with a noise-variance estimate for the second, and shows where each one
works and where it breaks.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def covariance_eigenvalues(X):
    """Eigenvalues (descending) of the sample covariance of the columns of X (n x p)."""
    Xc = X - X.mean(0)
    n = X.shape[0]
    return np.linalg.eigvalsh(Xc.T @ Xc / (n - 1))[::-1]


def mp_edge(n, p, sigma2=1.0):
    """Upper edge of the Marchenko-Pastur law for the sample covariance of n x p pure noise."""
    return sigma2 * (1.0 + np.sqrt(p / n)) ** 2


def estimate_noise_variance(ev, n, p, max_iter=50):
    """Fixed point of: sigma2 = mean of the eigenvalues below the MP edge for sigma2.

    Start with every eigenvalue treated as noise and drop the ones above the
    edge until the count stops changing. Returns (sigma2, k_signal).
    """
    k = 0
    for _ in range(max_iter):
        s2 = float(np.mean(ev[k:]))
        k_new = int(np.sum(ev > mp_edge(n, p, s2)))
        if k_new == k:
            break
        k = k_new
    return s2, k


def n_components_mp(X, sigma2=None):
    """Number of eigenvalues above the MP edge. sigma2=None estimates it from the bulk."""
    n, p = X.shape
    ev = covariance_eigenvalues(X)
    if sigma2 is None:
        sigma2, _ = estimate_noise_variance(ev, n, p)
    return int(np.sum(ev > mp_edge(n, p, sigma2))), float(sigma2), ev


def permute_columns(X, rng):
    """Shuffle every column independently (keeps marginals, destroys correlation)."""
    idx = np.argsort(rng.random(X.shape), axis=0)
    return np.take_along_axis(X, idx, axis=0)


def parallel_analysis(X, n_perm=30, quantile=0.95, seed=0):
    """Horn's parallel analysis. Returns (k, ev, threshold) where threshold[i] is the
    `quantile` of the i-th eigenvalue over column-permuted copies and k counts the
    leading eigenvalues above their thresholds (stopping at the first failure)."""
    rng = np.random.default_rng(seed)
    ev = covariance_eigenvalues(X)
    null = np.array([covariance_eigenvalues(permute_columns(X, rng)) for _ in range(n_perm)])
    thr = np.quantile(null, quantile, axis=0)
    above = ev > thr
    k = int(np.argmin(above)) if not above.all() else len(ev)
    return k, ev, thr


def make_data(rng, n=500, p=200, spikes=(4.0, 3.0, 2.0, 1.5, 1.2, 0.3), sigma=1.0, gene_sd=None):
    """Cells x genes: planted factors with variance `spikes` along random orthonormal
    gene directions plus noise. gene_sd (p,) gives gene-specific noise sd."""
    k = len(spikes)
    V, _ = np.linalg.qr(rng.standard_normal((p, k)))
    scores = rng.standard_normal((n, k)) * np.sqrt(spikes)
    sd = np.full(p, sigma) if gene_sd is None else np.asarray(gene_sd)
    return scores @ V.T + rng.standard_normal((n, p)) * sd


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n, p = 500, 200
    spikes = (4.0, 3.0, 2.0, 1.5, 1.2, 0.3)          # variances in units of the noise variance
    gamma = p / n
    thr_bbp = np.sqrt(gamma)
    out = {"item": "022-pca-dimension-parallel-analysis-mp", "seed": seed, "n_cells": n, "n_genes": p,
           "planted_spike_variances": list(spikes),
           "detectability_threshold_sqrt_p_over_n": _r(thr_bbp, 3),
           "n_planted_above_threshold": int(sum(s > thr_bbp for s in spikes))}

    Z = rng.standard_normal((n, p))
    ev0 = covariance_eigenvalues(Z)
    out["pure_noise"] = {"top_eigenvalue": _r(ev0[0]), "mp_edge": _r(mp_edge(n, p)),
                         "k_parallel_analysis": parallel_analysis(Z, seed=seed)[0]}

    X = make_data(rng, n, p, tuple(6.25 * s for s in spikes), sigma=2.5)
    k_mp, s2, ev = n_components_mp(X)
    out["same_noise_variance_for_all_genes_sigma2_6.25"] = {
        "estimated_sigma2": _r(s2, 3),
        "k_marchenko_pastur_estimated_sigma2": k_mp,
        "k_marchenko_pastur_if_sigma2_assumed_1": int(np.sum(ev > mp_edge(n, p, 1.0))),
        "k_parallel_analysis": parallel_analysis(X, seed=seed)[0]}

    gene_sd = np.exp(rng.normal(0, 0.4, p))
    X = make_data(rng, n, p, tuple(2.0 * s for s in spikes), gene_sd=gene_sd)
    k_mp, s2, ev = n_components_mp(X)
    k_pa, _, thr = parallel_analysis(X, seed=seed)
    Xs = (X - X.mean(0)) / X.std(0)
    out["gene_specific_noise_variance"] = {
        "noise_variance_min_max": [_r(gene_sd.min() ** 2, 3), _r(gene_sd.max() ** 2, 3)],
        "k_marchenko_pastur_one_sigma2": k_mp,
        "k_parallel_analysis": k_pa,
        "k_marchenko_pastur_after_unit_variance_scaling": n_components_mp(Xs)[0],
        "k_parallel_analysis_after_unit_variance_scaling": parallel_analysis(Xs, seed=seed)[0]}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
