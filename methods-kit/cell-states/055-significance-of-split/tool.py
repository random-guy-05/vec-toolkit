#!/usr/bin/env python3
"""Methods Kit 055: detecting over-clustering with a significance-of-split test.

Any clustering method will cut a continuous cloud of cells in two, and a t-test between the
halves will always call the cut significant (item 049). SigClust (Liu, Hayes, Todd, Marron,
JASA 2008) asks the right question: how tight would the best 2-way split of a *single*
Gaussian population with the same covariance be? The statistic is the 2-means cluster
index CI = within-cluster sum of squares / total sum of squares; the p-value is the
fraction of simulated one-Gaussian datasets whose best split is at least as tight. This item
implements that test with a Monte-Carlo null built from shrunk covariance eigenvalues
(Ledoit-Wolf shrinkage here, a simpler stand-in for the soft-thresholded eigenvalues of the
published method), and contrasts it with a naive t-test and with a too-simple spherical null.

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


def cluster_index(X, rng, n_init=3):
    """2-means cluster index CI = W / T (within-cluster SS over total SS) and the labels."""
    lab, _, inertia = kmeans(X, 2, rng, n_init=n_init)
    total = float(((X - X.mean(0)) ** 2).sum())
    return inertia / total, lab


def null_cluster_indices(eigvals, n, n_sim, rng):
    """CI of the best 2-split for n_sim datasets drawn from one Gaussian with covariance
    spectrum `eigvals` (rotation does not change k-means, so a diagonal covariance is enough)."""
    sd = np.sqrt(np.maximum(eigvals, 0.0))
    return np.array([cluster_index(rng.normal(size=(n, len(sd))) * sd, rng, n_init=2)[0]
                     for _ in range(n_sim)])


def shrunk_spectrum(X):
    """Eigenvalues of the Ledoit-Wolf covariance estimate (sample covariance shrunk toward mu * I).
    Sample eigenvalues are spread too widely when n is not much larger than d, which makes the
    simulated one-Gaussian splits too tight and the test conservative; shrinkage corrects that."""
    n, d = X.shape
    Xc = X - X.mean(0)
    S = Xc.T @ Xc / n
    mu = np.trace(S) / d
    delta = (np.sum(S ** 2) - 2 * mu * np.trace(S) + d * mu ** 2) / d
    X2 = Xc ** 2
    beta = np.sum(X2.T @ X2 / n - S ** 2) / (d * n)
    w = 0.0 if delta <= 0 else min(beta, delta) / delta
    return (1 - w) * np.linalg.eigvalsh(S) + w * mu, w


def sigclust_pvalue(X, rng, n_sim=100, null="covariance"):
    """Monte-Carlo p-value that a 2-way split is no tighter than a one-Gaussian split.
    null='covariance': Gaussian with a shrunk covariance spectrum; null='sample': the raw sample
    spectrum (conservative for small n/d); null='spherical': all eigenvalues equal to their mean
    (ignores elongation).
    Returns (p, observed CI, null CIs)."""
    n = len(X)
    ci, _ = cluster_index(X, rng)
    if null == "sample":
        lam = np.linalg.eigvalsh(np.cov(X.T))
    else:
        lam = shrunk_spectrum(X)[0]
        if null == "spherical":
            lam = np.full_like(lam, lam.mean())
    sims = null_cluster_indices(lam, n, n_sim, rng)
    return (1 + int(np.sum(sims <= ci))) / (n_sim + 1), ci, sims


def naive_split_pvalue(X, rng):
    """What double dipping gives: Welch z-test of the two halves along the line between their centres."""
    ci, lab = cluster_index(X, rng)
    direction = X[lab == 1].mean(0) - X[lab == 0].mean(0)
    proj = X @ (direction / np.linalg.norm(direction))
    a, b = proj[lab == 0], proj[lab == 1]
    z = (a.mean() - b.mean()) / math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return math.erfc(abs(z) / math.sqrt(2))


def make_dataset(rng, kind, n=150, d=10, gap=5.0):
    if kind == "one_spherical_gaussian":
        return rng.normal(size=(n, d))
    if kind == "one_elongated_gaussian":
        return rng.normal(size=(n, d)) * np.r_[4.0, np.ones(d - 1)]
    if kind == "two_populations":
        X = rng.normal(size=(n, d))
        X[: n // 2, 0] += gap
        return X
    raise ValueError(kind)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    rows = {}
    for kind in ("one_spherical_gaussian", "one_elongated_gaussian", "two_populations"):
        X = make_dataset(rng, kind)
        p_cov, ci, sims = sigclust_pvalue(X, rng)
        p_sph, _, _ = sigclust_pvalue(X, rng, null="spherical")
        rows[kind] = {"observed_CI": _r(ci, 4), "null_CI_median": _r(np.median(sims), 4),
                      "p_naive_t_test": float("%.3g" % naive_split_pvalue(X, rng)),
                      "p_sigclust_spherical_null": _r(p_sph, 4),
                      "p_sigclust_covariance_null": _r(p_cov, 4)}
    return {"item": "055-significance-of-split", "seed": seed, "cells": 150, "genes": 10,
            "monte_carlo_draws": 100, "results": rows,
            "closed_form_1d_gaussian_CI": _r(1 - 2 / math.pi, 4)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
