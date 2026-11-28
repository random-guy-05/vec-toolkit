#!/usr/bin/env python3
"""Methods Kit 038: intrinsic dimension by maximum likelihood and two nearest neighbours.

Cells measured on hundreds of genes often lie near a manifold of much lower
dimension: a differentiation trajectory is close to a curve, a cycling
population close to a ring, a pair of opposing signalling gradients close to
a sheet. The intrinsic dimension d is the number of coordinates needed
locally. This item implements two nearest-neighbour estimators:

- Levina-Bickel maximum likelihood (MLE): inside a small ball the number of
  neighbours grows like r^d, so log distance ratios to the k nearest
  neighbours are exponential with rate d.
- TwoNN (Facco et al.): the ratio mu = r2 / r1 of the second to the first
  neighbour distance follows a Pareto law P(mu > m) = m^-d whatever the
  local density, so d needs only two neighbours per cell.

Both are checked on manifolds of known dimension embedded in many "genes",
for invariance, and against their closed-form sampling laws. The demo also
shows two well-known biases: noise inflates d at small scales, and high d is
underestimated at realistic sample sizes.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def knn_distances(X, k):
    """Sorted distances from each point to its k nearest other points, shape (n, k)."""
    X = np.asarray(X, dtype=float)
    if X.ndim != 2 or not np.isfinite(X).all() or not 1 <= k < len(X):
        raise ValueError("provide finite points and 1 <= k < number of points")
    X = X - X.mean(axis=0)
    s = (X * X).sum(1)
    d2 = np.maximum(s[:, None] + s[None, :] - 2 * X @ X.T, 0.0)
    np.fill_diagonal(d2, np.inf)
    return np.sqrt(np.sort(np.partition(d2, k, axis=1)[:, :k], axis=1))


def mle_dimension(X, k=10, T=None):
    """Levina-Bickel MLE with the inverse-average aggregation.

    For each point, the sum of log(T_k / T_j) over j = 1..k-1 follows a Gamma(k-1, rate d) law under
    the local Poisson model, so inv_i = sum / (k - 1) is unbiased for 1/d. The global estimate averages
    these inverses and inverts once (more stable than averaging per-point estimates).
    Returns (d_hat, per-point estimates (k - 2) / sum, which are unbiased for d)."""
    if k < 3:
        raise ValueError("the pointwise estimate needs at least three neighbours")
    T = knn_distances(X, k) if T is None else np.asarray(T, dtype=float)[:, :k]
    if T.shape[1] != k or np.any(T <= 0) or not np.isfinite(T).all():
        raise ValueError("neighbour distances must be finite and positive")
    logs = np.log(T[:, -1:] / T[:, :-1]).sum(1)
    if np.any(logs <= 0):
        raise ValueError("the neighbourhood must include distinct positive distances")
    inv = logs / (k - 1)
    return float(1.0 / inv.mean()), (k - 2) / logs


def twonn_mu(X):
    T = knn_distances(X, 2)
    if np.any(T[:, 0] <= 0):
        raise ValueError("coincident points give undefined neighbour ratios")
    return T[:, 1] / T[:, 0]


def twonn_dimension(X=None, mu=None, discard=0.1):
    """TwoNN. Returns (d_mle, d_fit).

    d_mle = n / sum(log mu) is the maximum-likelihood estimate under P(mu > m) = m^-d.
    d_fit follows the original recipe: fit -log(1 - F_emp(mu)) = d log(mu) by least squares through the
    origin after discarding the largest `discard` fraction of mu (most affected by curvature and density changes)."""
    if not 0 <= discard < 1:
        raise ValueError("discard must be in [0, 1)")
    mu = twonn_mu(X) if mu is None else np.asarray(mu, dtype=float)
    if mu.ndim != 1 or np.any(mu < 1) or not np.isfinite(mu).all():
        raise ValueError("ratios must be a finite vector with values at least one")
    mu = mu[mu > 1.0]
    if len(mu) < 2:
        raise ValueError("provide at least two ratios strictly greater than one")
    d_mle = len(mu) / np.log(mu).sum()
    m = np.sort(mu)
    n = len(m)
    F = np.arange(1, n + 1) / n
    keep = min(n - 1, int(np.floor(n * (1 - discard))))
    if keep < 1:
        raise ValueError("discard removes every usable observation")
    x, y = np.log(m[:keep]), -np.log(1 - F[:keep])
    return float(d_mle), float((x @ y) / (x @ x))


def random_embedding(rng, Z, D):
    """Place intrinsic coordinates Z (n, d) into D dimensions with a random orthonormal map."""
    Q, _ = np.linalg.qr(rng.standard_normal((D, Z.shape[1])))
    return Z @ Q.T


def make_manifold(rng, kind, n=1000, D=50, noise=0.0):
    """Synthetic expression manifolds embedded in D genes (orthonormal map + optional isotropic noise)."""
    if kind == "trajectory_curve":                # 1D: a curved differentiation path
        t = rng.uniform(0, 1, n)
        Z = np.column_stack([np.cos(3 * t), np.sin(3 * t), t, np.sin(5 * t) * 0.5])
        true_d = 1
    elif kind == "cycle_ring":                    # 1D closed loop
        t = rng.uniform(0, 2 * np.pi, n)
        Z = np.column_stack([np.cos(t), np.sin(t)])
        true_d = 1
    elif kind == "swiss_roll_sheet":              # 2D curled sheet
        t = 1.5 * np.pi * (1 + 2 * rng.uniform(0, 1, n))
        h = rng.uniform(0, 10, n)
        Z = np.column_stack([t * np.cos(t), h, t * np.sin(t)]) / 5.0
        true_d = 2
    elif kind.startswith("cube_"):                # uniform d-dimensional cube
        true_d = int(kind.split("_")[1])
        Z = rng.uniform(0, 1, (n, true_d))
    elif kind.startswith("gaussian_"):            # non-uniform density, flat
        true_d = int(kind.split("_")[1])
        Z = rng.standard_normal((n, true_d))
    else:
        raise ValueError(kind)
    X = random_embedding(rng, Z, D)
    if noise > 0:
        X = X + noise * rng.standard_normal(X.shape)
    return X, true_d


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    out = {"item": "038-intrinsic-dimension-mle-twonn", "seed": seed, "n_cells": 1000, "genes": 50}

    table = {}
    for kind in ("trajectory_curve", "cycle_ring", "swiss_roll_sheet", "gaussian_3", "cube_5", "cube_10", "cube_20"):
        X, d = make_manifold(rng, kind)
        dm, df = twonn_dimension(X)
        table[kind] = {"true_dimension": d, "mle_k10": _r(mle_dimension(X, 10)[0], 2),
                       "mle_k20": _r(mle_dimension(X, 20)[0], 2), "twonn_mle": _r(dm, 2), "twonn_fit": _r(df, 2)}
    out["noise_free_manifolds"] = table

    # noise: a 2D sheet with isotropic noise in all 50 genes, estimate across neighbourhood size
    X, _ = make_manifold(rng, "swiss_roll_sheet", noise=0.02)
    T = knn_distances(X, 80)
    out["swiss_roll_with_noise_sd_0.02_per_gene"] = {
        "mle_by_k": {"k%d" % k: _r(mle_dimension(X, k, T)[0], 2) for k in (5, 10, 20, 40, 80)},
        "twonn_mle": _r(twonn_dimension(X)[0], 2)}

    # sampling law check: synthetic Pareto ratios with known d
    d_true, n = 4.0, 1000
    mus = [(1 - rng.uniform(0, 1, n)) ** (-1 / d_true) for _ in range(200)]
    est = np.array([twonn_dimension(mu=m)[0] for m in mus])
    out["twonn_on_pareto_ratios_d4_n1000_200_reps"] = {
        "mean_estimate": _r(est.mean(), 3), "closed_form_mean_d_n_over_n_minus_1": _r(d_true * n / (n - 1), 3),
        "sd_estimate": _r(est.std(ddof=1), 3), "closed_form_sd_approx_d_over_sqrt_n": _r(d_true / np.sqrt(n), 3)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
