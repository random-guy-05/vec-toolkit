#!/usr/bin/env python3
"""Toolkit 119: how much coordinate jitter can a 3D prediction take?

Cell positions in a prediction are often noisy: they are resampled from a
reference with added noise, interpolated between stages, or come from a
noisy registration. Isotropic Gaussian jitter with sd sigma per axis has
exact, simple effects on some geometry summaries and erases structure below
its own scale on others. This item measures those effects on a synthetic
hollow organ (a myocardium-like wall around a cavity):

  * mean squared pair distance rises by exactly 6 sigma^2 in expectation
    (each pair difference gets variance 2 sigma^2 on 3 axes);
  * a layer of thickness T has across-layer sd sqrt(T^2/12 + sigma^2), so a
    known sigma can be deconvolved: T = sqrt(12 (sd^2 - sigma^2));
  * cells leak into the cavity, k-nearest-neighbour sets change once sigma is
    a fraction of the cell spacing, and fine-voxel occupancy Dice drops.

It reports each effect against the replicate noise floor and the largest
sigma that stays inside a tolerance. Metrics are illustrative
reimplementations; check veckit for the official definitions.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


AXES = np.array([250.0, 180.0, 150.0])
WALL = 0.2          # wall occupies ellipsoidal radius 0.8 .. 1.0


def hollow_organ(rng, n, axes=AXES, wall=WALL):
    """Cells uniform in an ellipsoidal shell (ellipsoidal radius 1-wall .. 1)."""
    u = rng.normal(size=(n, 3))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    a = (1 - wall) ** 3
    rho = (a + (1 - a) * rng.random(n)) ** (1 / 3)
    return u * rho[:, None] * np.asarray(axes)


def ellipsoidal_radius(X, axes=AXES):
    return np.linalg.norm(np.asarray(X) / np.asarray(axes), axis=1)


def jitter(X, sigma, rng):
    return np.asarray(X, float) + rng.normal(0, sigma, np.shape(X))


def mean_sq_pair_distance(X):
    """Exact mean of |x_i - x_j|^2 over ordered pairs i != j, in O(n):
    sum_{i<j} |x_i - x_j|^2 = n * sum_i |x_i - mean|^2."""
    X = np.asarray(X, float)
    n = len(X)
    return float(2.0 * ((X - X.mean(0)) ** 2).sum() / (n - 1))


def layer_sd(T, sigma):
    """Across-layer sd of a uniform layer of thickness T after jitter."""
    return float(np.sqrt(T * T / 12.0 + sigma * sigma))


def deconvolve_thickness(sd, sigma):
    """Invert layer_sd for a known jitter sigma (nan if sd <= sigma)."""
    v = sd * sd - sigma * sigma
    return float(np.sqrt(12.0 * v)) if v > 0 else float("nan")


def knn(X, k):
    X = np.asarray(X, float)
    sq = (X ** 2).sum(1)
    out = np.empty((len(X), k), np.int64)
    for s in range(0, len(X), 1024):
        d2 = sq[s:s + 1024, None] + sq[None, :] - 2 * X[s:s + 1024] @ X.T
        d2[np.arange(len(d2)), np.arange(s, s + len(d2))] = np.inf
        out[s:s + 1024] = np.argpartition(d2, k, axis=1)[:, :k]
    return out


def knn_retention(X, Y, k=10):
    """Mean fraction of each cell's k nearest neighbours in X that are still
    among its k nearest neighbours in Y (same cells, same order)."""
    a, b = knn(X, k), knn(Y, k)
    return float(np.mean([len(np.intersect1d(a[i], b[i], assume_unique=True)) / k for i in range(len(a))]))


def d2_w1(A, B, seed=0, n_pairs=40000, q=200):
    """W1 between sampled pair-distance distributions (illustrative D2-style)."""
    out = []
    for Z in (A, B):
        rng = np.random.default_rng(seed)
        i, j = rng.integers(0, len(Z), n_pairs), rng.integers(0, len(Z), n_pairs)
        m = i != j
        out.append(np.quantile(np.linalg.norm(Z[i[m]] - Z[j[m]], axis=1), (np.arange(q) + 0.5) / q))
    return float(np.mean(np.abs(out[0] - out[1])))


def occupancy_dice(A, B, voxel):
    ka = {tuple(v) for v in np.floor(np.asarray(A) / voxel).astype(np.int64)}
    kb = {tuple(v) for v in np.floor(np.asarray(B) / voxel).astype(np.int64)}
    return 2 * len(ka & kb) / (len(ka) + len(kb))


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n = 6000
    truth = hollow_organ(rng, n)
    rep = hollow_organ(rng, n)            # replicate: same organ, new cells
    nn_med = float(np.median(np.linalg.norm(rep[knn(rep, 1)[:, 0]] - rep, axis=1)))
    msd0 = mean_sq_pair_distance(rep)
    rows = {}
    for sigma in (0.0, 2.0, 4.0, 8.0, 16.0, 32.0):
        J = jitter(rep, sigma, rng)
        ex = [mean_sq_pair_distance(jitter(rep, sigma, rng)) - msd0 for _ in range(40)]
        rows[str(sigma)] = {
            "msd_excess_um2_mean_of_40_draws": _r(np.mean(ex), 1),
            "msd_excess_um2_sd_one_draw": _r(np.std(ex), 1),
            "msd_excess_predicted_6sigma2": _r(6 * sigma ** 2, 1),
            "frac_cells_in_cavity": _r(np.mean(ellipsoidal_radius(J) < 1 - WALL), 4),
            "knn10_retention": _r(knn_retention(rep, J, 10), 4),
            "d2_w1_vs_truth_um": _r(d2_w1(truth, J, seed), 3),
            "dice_voxel_10um": _r(occupancy_dice(truth, J, 10.0), 4),
            "dice_voxel_30um": _r(occupancy_dice(truth, J, 30.0), 4),
        }
    base = rows["0.0"]
    tol = {"knn10_retention_min": 0.8, "d2_w1_max_um": 2 * base["d2_w1_vs_truth_um"],
           "dice_30um_max_drop": 0.02, "cavity_frac_max": 0.02}
    budget = {
        "knn10_retention": max(float(s) for s, v in rows.items() if v["knn10_retention"] >= tol["knn10_retention_min"]),
        "d2_w1": max(float(s) for s, v in rows.items() if v["d2_w1_vs_truth_um"] <= tol["d2_w1_max_um"]),
        "dice_voxel_30um": max(float(s) for s, v in rows.items() if base["dice_voxel_30um"] - v["dice_voxel_30um"] <= tol["dice_30um_max_drop"]),
        "cavity_leak": max(float(s) for s, v in rows.items() if v["frac_cells_in_cavity"] <= tol["cavity_frac_max"]),
    }

    # thin layer: thickness 20 um, jitter 6 um, deconvolution with known sigma
    T, sig = 20.0, 6.0
    L = np.column_stack([rng.uniform(0, 400, 20000), rng.uniform(0, 400, 20000), rng.uniform(0, T, 20000)])
    sd = float(jitter(L, sig, rng)[:, 2].std())
    layer = {"true_thickness_um": T, "sigma_um": sig,
             "naive_thickness_sqrt12_sd_um": _r(np.sqrt(12) * sd, 3),
             "predicted_naive_um": _r(np.sqrt(12) * layer_sd(T, sig), 3),
             "deconvolved_thickness_um": _r(deconvolve_thickness(sd, sig), 3)}
    return {"item": "119-coordinate-jitter", "seed": seed, "n_cells": n,
            "median_nn_distance_um": _r(nn_med, 2), "by_sigma_um": rows,
            "tolerances": {k: _r(v, 3) for k, v in tol.items()},
            "largest_sigma_within_tolerance_um": budget, "thin_layer": layer}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
