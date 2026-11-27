#!/usr/bin/env python3
"""Toolkit 116: Moran's I spatial autocorrelation per gene, with exact null
moments, permutation test and a prediction diagnostic.

Moran's I asks whether cells that are close in space have similar values of a
gene. For a symmetric weight matrix W (here: weight 1 for cell pairs within
radius r) and z = x - mean(x),

    I = (n / S0) * sum_ij w_ij z_i z_j / sum_i z_i^2,   S0 = sum_ij w_ij.

Under random relabelling of cells E[I] = -1/(n-1) exactly, and the variance
has a closed form (randomisation assumption). A per-gene I profile of a
prediction, compared with the reference, shows two common failures that
distribution metrics miss: expression placed without spatial structure
(I near 0) and over-smoothed expression (I above the reference).

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def ellipsoid_cloud(rng, n, axes=(300.0, 200.0, 150.0)):
    u = rng.normal(size=(n, 3))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    r = rng.random(n) ** (1 / 3)
    return u * r[:, None] * np.asarray(axes)


def radius_edges(X, r_max, r_min=0.0, chunk=1024):
    """Unordered pairs i < j with r_min < |x_i - x_j| <= r_max (brute force,
    chunked; use a grid hash for very large n). Returns (i, j)."""
    X = np.asarray(X, float)
    sq = (X ** 2).sum(1)
    I, J = [], []
    for s in range(0, len(X), chunk):
        d2 = sq[s:s + chunk, None] + sq[None, :] - 2 * X[s:s + chunk] @ X.T
        ii, jj = np.nonzero((d2 <= r_max ** 2) & (d2 > r_min ** 2))
        ii = ii + s
        m = ii < jj
        I.append(ii[m])
        J.append(jj[m])
    return np.concatenate(I), np.concatenate(J)


def morans_i(x, i, j, w=None):
    """Moran's I for one or many variables.

    x: (n,) or (n, g). (i, j, w): unordered edge list, each edge counted in
    both directions (w_ij = w_ji = w). Returns a float or a (g,) array.
    Constant columns return nan.
    """
    x = np.asarray(x, float)
    one = x.ndim == 1
    Z = (x - x.mean(0)).reshape(len(x), -1)
    w = np.ones(len(i)) if w is None else np.asarray(w, float)
    S0 = 2.0 * w.sum()
    num = 2.0 * (w[:, None] * Z[i] * Z[j]).sum(0)
    den = (Z ** 2).sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = len(x) / S0 * num / den
    return float(out[0]) if one else out


def null_moments(x, i, j, w=None):
    """Exact mean and variance of I under random permutation of x over cells
    (the 'randomisation' assumption; Cliff & Ord). Returns (E, Var)."""
    x = np.asarray(x, float)
    n = len(x)
    w = np.ones(len(i)) if w is None else np.asarray(w, float)
    S0 = 2.0 * w.sum()
    S1 = 4.0 * (w ** 2).sum()                 # 1/2 sum_ij (w_ij + w_ji)^2
    deg = np.bincount(i, w, n) + np.bincount(j, w, n)
    S2 = ((2.0 * deg) ** 2).sum()             # sum_i (w_i. + w_.i)^2
    z = x - x.mean()
    b2 = n * (z ** 4).sum() / (z ** 2).sum() ** 2
    E = -1.0 / (n - 1)
    a = n * ((n * n - 3 * n + 3) * S1 - n * S2 + 3 * S0 ** 2)
    b = b2 * ((n * n - n) * S1 - 2 * n * S2 + 6 * S0 ** 2)
    EI2 = (a - b) / ((n - 1) * (n - 2) * (n - 3) * S0 ** 2)
    return E, EI2 - E * E


def permutation_test(x, i, j, n_perm=999, seed=0):
    """One-sided (I > null) permutation p-value."""
    rng = np.random.default_rng(seed)
    obs = morans_i(x, i, j)
    P = np.stack([rng.permutation(x) for _ in range(n_perm)], axis=1)
    null = morans_i(P, i, j)
    return obs, float((1 + np.sum(null >= obs)) / (n_perm + 1)), null


def smooth_field(X, length, rng, n_feat=200):
    """Random smooth function with length scale `length` (random Fourier
    features of a Gaussian kernel), unit variance."""
    om = rng.normal(0, 1.0 / length, (n_feat, 3))
    ph = rng.uniform(0, 2 * np.pi, n_feat)
    f = np.sqrt(2.0 / n_feat) * np.cos(X @ om.T + ph).sum(1)
    return (f - f.mean()) / f.std()


def make_expression(X, fields, rng, base=1.0, amp=1.0):
    """Poisson counts with log-rate base + amp * field, returned as log1p."""
    lam = np.exp(base + amp * np.column_stack(fields))
    return np.log1p(rng.poisson(lam).astype(float))


def neighbour_mean(V, i, j, n, passes=1):
    """Replace each cell's values by the mean over itself and its neighbours."""
    deg = np.bincount(i, minlength=n) + np.bincount(j, minlength=n) + 1.0
    for _ in range(passes):
        S = V.copy()
        np.add.at(S, i, V[j])
        np.add.at(S, j, V[i])
        V = S / deg[:, None]
    return V


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n = 4000
    r = 30.0
    X = ellipsoid_cloud(rng, n)
    Xrep = ellipsoid_cloud(rng, n)
    scales = {"l20": 20.0, "l40": 40.0, "l80": 80.0, "l160": 160.0}
    groups = []
    fields_t, fields_p = [], []
    for name, ell in scales.items():
        for _ in range(6):
            fs = int(rng.integers(1 << 32))   # same random function on both clouds
            fields_t.append(smooth_field(X, ell, np.random.default_rng(fs)))
            fields_p.append(smooth_field(Xrep, ell, np.random.default_rng(fs)))
            groups.append(name)
    for _ in range(6):
        fields_t.append(rng.normal(size=n))
        fields_p.append(rng.normal(size=n))
        groups.append("noise")
    groups = np.array(groups)
    T = make_expression(X, fields_t, rng)
    P_rep = make_expression(Xrep, fields_p, rng)

    i, j = radius_edges(X, r)
    ir, jr = radius_edges(Xrep, r)
    I_t = morans_i(T, i, j)
    preds = {
        "replicate": morans_i(P_rep, ir, jr),
        "positions_shuffled": morans_i(P_rep[rng.permutation(n)], ir, jr),
        "over_smoothed": morans_i(neighbour_mean(P_rep, ir, jr, n, passes=2), ir, jr),
    }
    by_group = {g: {"truth": _r(np.mean(I_t[groups == g]))} for g in list(scales) + ["noise"]}
    diag = {}
    for name, Ip in preds.items():
        for g in by_group:
            by_group[g][name] = _r(np.mean(Ip[groups == g]))
        diag[name] = {
            "mean_abs_diff_vs_truth": _r(np.mean(np.abs(Ip - I_t))),
            "mean_signed_diff_vs_truth": _r(np.mean(Ip - I_t)),
            "max_abs_diff_vs_truth": _r(np.max(np.abs(Ip - I_t))),
        }

    # null calibration for one noise gene and one patterned gene
    k_noise = int(np.nonzero(groups == "noise")[0][0])
    k_pat = int(np.nonzero(groups == "l80")[0][0])
    E, V = null_moments(T[:, k_noise], i, j)
    tests = {"expected_I_null": _r(E, 6), "sd_I_null_analytic": _r(np.sqrt(V), 5)}
    for label, k in (("noise_gene", k_noise), ("l80_gene", k_pat)):
        obs, p, null = permutation_test(T[:, k], i, j, n_perm=499, seed=seed)
        Ek, Vk = null_moments(T[:, k], i, j)
        tests[label] = {
            "I": _r(obs), "z_analytic": _r((obs - Ek) / np.sqrt(Vk), 3),
            "p_permutation": _r(p, 4),
            "perm_null_mean": _r(null.mean(), 5), "perm_null_sd": _r(null.std(), 5),
            "analytic_null_sd": _r(np.sqrt(Vk), 5),
        }

    # correlogram: I in distance bands for the l40 genes
    k40 = groups == "l40"
    corr = {}
    for lo, hi in ((0, 15), (15, 30), (30, 60), (60, 120), (120, 240)):
        bi, bj = radius_edges(X, hi, lo)
        corr["%d-%d_um" % (lo, hi)] = _r(np.mean(morans_i(T[:, k40], bi, bj)))
    return {"item": "116-morans-i", "seed": seed, "n_cells": n, "radius_um": r,
            "mean_degree": _r(2 * len(i) / n, 2), "n_genes": int(T.shape[1]),
            "mean_I_by_length_scale": by_group, "prediction_diagnostic": diag,
            "null_tests": tests, "correlogram_l40_genes": corr}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
