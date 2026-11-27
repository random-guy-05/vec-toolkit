#!/usr/bin/env python3
"""Toolkit 108: filling a predicted shape with the local cell density of a
reference specimen.

A uniform fill of the right shape still has the wrong density field when
real tissue is denser in some regions, and that changes the spacing between
nearest neighbours and how many neighbours fall within a radius. This item estimates density with
k-nearest neighbours, rho_hat = (k - 1) / (4/3 pi r_k^3) (unbiased for a
Poisson interior), and thins a uniform candidate pool with acceptance
w / max(w). Using w = rho_ref / rho_pool, where both are estimated at the same
cell count and inside the same shape, cancels the kNN boundary bias. Using
rho_ref alone depletes the surface.
Synthetic data only. NumPy + stdlib.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def knn_radius(Q, X, k, exclude_self=False, chunk=2048):
    """Distance from each query to its k-th nearest point of X (k >= 1).
    exclude_self: Q is X and the zero self-distance is skipped."""
    kk = k if exclude_self else k - 1
    XX = (X ** 2).sum(1)
    out = np.empty(len(Q))
    for s in range(0, len(Q), chunk):
        q = Q[s:s + chunk]
        D = (q ** 2).sum(1)[:, None] - 2 * q @ X.T + XX[None, :]
        out[s:s + chunk] = np.sqrt(np.maximum(np.partition(D, kk, axis=1)[:, kk], 0.0))
    return out


def knn_density(Q, X, k=30, exclude_self=False):
    """(k - 1) / ball volume of the k-th neighbour distance, cells per um^3."""
    r = knn_radius(Q, X, k, exclude_self)
    return (k - 1) / (4.0 / 3.0 * np.pi * r ** 3)


def poisson_mean_nn_distance(lam):
    """E[nearest-neighbour distance] for a 3D Poisson process of intensity lam."""
    return math.gamma(4.0 / 3.0) * (4.0 * np.pi * lam / 3.0) ** (-1.0 / 3.0)


def thin_to_density(rng, pool, weights, n):
    """Keep pool points with probability w / max(w) (exact independent
    thinning, density becomes proportional to w), then take n at random."""
    keep = rng.random(len(pool)) < weights / weights.max()
    kept = pool[keep]
    if len(kept) < n:
        raise ValueError("pool too small: %d kept, %d needed" % (len(kept), n))
    return kept[rng.choice(len(kept), n, replace=False)]


def density_matched_fill(rng, sample_shape, reference, n, k=30, pool_factor=12, ratio=True):
    """Fill a shape (sampler of uniform points) with n cells whose density
    follows `reference`. ratio=True divides by the pool's own kNN density
    estimated at the reference's cell count, so boundary bias cancels."""
    pool = sample_shape(rng, pool_factor * n)
    w = knn_density(pool, reference, k)
    if ratio:
        sub = pool[rng.choice(len(pool), len(reference), replace=False)]
        w = w / knn_density(pool, sub, k)
    return thin_to_density(rng, pool, w, n)


AXES = np.array([200.0, 140.0, 110.0])


def unit_radius(X):
    return np.sqrt(((X / AXES) ** 2).sum(1))


def true_density_shape(X):
    """Relative density of the synthetic organ: a 4x denser core plus a
    2x denser outer layer (both relative to the background)."""
    u = unit_radius(X)
    return 1.0 + 3.0 * np.exp(-u ** 2 / 0.12) + 1.0 * (u > 0.85)


def sample_uniform_shape(rng, n):
    v = rng.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    return v * (rng.random(n) ** (1 / 3))[:, None] * AXES


def sample_truth(rng, n):
    pool = sample_uniform_shape(rng, 10 * n)
    w = true_density_shape(pool)
    return thin_to_density(rng, pool, w, n)


def diagnostics(P, T, radius=20.0, bins=10):
    """Compare cloud P with truth T: radial shell histogram (total variation),
    nearest-neighbour distance KS statistic, mean neighbours within radius."""
    edges = np.linspace(0, 1, bins + 1) ** (1 / 3)  # equal-volume shells
    hp = np.histogram(np.minimum(unit_radius(P), 1 - 1e-9), edges)[0] / len(P)
    ht = np.histogram(np.minimum(unit_radius(T), 1 - 1e-9), edges)[0] / len(T)
    dp, dt = knn_radius(P, P, 1, True), knn_radius(T, T, 1, True)
    grid = np.sort(np.concatenate([dp, dt]))
    ks = np.abs(np.searchsorted(np.sort(dp), grid, "right") / len(dp)
                - np.searchsorted(np.sort(dt), grid, "right") / len(dt)).max()

    def nb(X, chunk=2048):
        XX = (X ** 2).sum(1)
        tot = 0
        for s in range(0, len(X), chunk):
            D = XX[s:s + chunk, None] - 2 * X[s:s + chunk] @ X.T + XX[None, :]
            tot += int((D < radius ** 2).sum()) - len(D)
        return tot / len(X)
    return {"radial_shell_tv": _r(0.5 * np.abs(hp - ht).sum(), 4),
            "outer_shell_share_ratio": _r(hp[-1] / ht[-1], 3),
            "nn_distance_ks": _r(ks, 4), "mean_nn_distance_um": _r(dp.mean(), 2),
            "neighbours_within_%gum" % radius: _r(nb(P), 3)}


def run_demo(seed=7, n=3000):
    rng = np.random.default_rng(seed)
    truth = sample_truth(rng, n)
    reference = sample_truth(rng, n)  # a training specimen of the same stage
    fills = {
        "uniform_fill": sample_uniform_shape(rng, n),
        "matched_rho_ref_only": density_matched_fill(rng, sample_uniform_shape, reference, n, ratio=False),
        "matched_ratio_rho_ref_over_rho_pool": density_matched_fill(rng, sample_uniform_shape, reference, n),
        "oracle_new_truth_sample": sample_truth(rng, n),
    }
    out = {k: diagnostics(v, truth) for k, v in fills.items()}
    t = diagnostics(truth, truth)
    out["truth_itself"] = {"mean_nn_distance_um": t["mean_nn_distance_um"],
                           "neighbours_within_20um": t["neighbours_within_20um"]}
    # closed-form spacing check on a uniform ball interior
    R, m = 100.0, 20000
    B = sample_uniform_shape(rng, m) / AXES * R
    lam = m / (4 / 3 * np.pi * R ** 3)
    inner = np.linalg.norm(B, axis=1) < 0.7 * R
    dB = knn_radius(B[inner], B, 1, True)
    dens = knn_density(B[inner], B, 30, True)
    return {"item": "108-density-matching", "seed": seed, "n_cells": n,
            "vs_truth": out,
            "closed_form_checks_uniform_ball": {
                "mean_nn_distance_um": _r(dB.mean(), 3),
                "poisson_formula_um": _r(poisson_mean_nn_distance(lam), 3),
                "knn_density_over_true": _r(dens.mean() / lam, 4)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
