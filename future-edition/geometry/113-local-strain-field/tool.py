#!/usr/bin/env python3
"""Toolkit 113: local strain field from matched cell positions.

Given matched positions of the same cells (or landmarks) at two stages,
estimate the local deformation gradient F_i around every cell by weighted
least squares on neighbour displacement vectors, then split it into a
rotation and principal stretches (polar decomposition) and a volume change
J = det F. A single global affine fit averages regional growth away; the
local field shows where tissue grows, how anisotropically, and where a
displacement field folds over itself (J <= 0).

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def random_rotation(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q * np.sign(np.diag(r))
    if np.linalg.det(q) < 0:
        q[:, 0] = -q[:, 0]
    return q


def ellipsoid_cloud(rng, n, axes=(300.0, 200.0, 150.0)):
    u = rng.normal(size=(n, 3))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    r = rng.random(n) ** (1 / 3)
    return u * r[:, None] * np.asarray(axes)


def knn_indices(X, k):
    """Indices of the k nearest neighbours of every point (self excluded).
    Brute force in chunks; fine up to a few 10^4 points."""
    X = np.asarray(X, float)
    n = len(X)
    sq = (X ** 2).sum(1)
    out = np.empty((n, k), dtype=np.int64)
    for s in range(0, n, 1024):
        e = min(n, s + 1024)
        d2 = sq[s:e, None] + sq[None, :] - 2 * X[s:e] @ X.T
        d2[np.arange(e - s), np.arange(s, e)] = np.inf
        idx = np.argpartition(d2, k, axis=1)[:, :k]
        out[s:e] = idx
    return out


def local_deformation_gradient(X, Y, k=32, bandwidth=None):
    """Per-point deformation gradient F_i (n, 3, 3).

    F_i = argmin sum_j w_ij ||(Y_j - Y_i) - F (X_j - X_i)||^2 over the k
        nearest neighbours j of i in X, i.e.
    F_i = (sum_j w_ij dy_ij dx_ij^T) (sum_j w_ij dx_ij dx_ij^T)^-1.
    Weights are Gaussian in |dx| with bandwidth = median neighbour distance
    of point i (or a fixed value). For an affine map Y = A X + t every F_i is
    exactly A.
    """
    X = np.asarray(X, float)
    Y = np.asarray(Y, float)
    nb = knn_indices(X, k)
    dX = X[nb] - X[:, None, :]
    dY = Y[nb] - Y[:, None, :]
    dist = np.linalg.norm(dX, axis=2)
    h = np.median(dist, axis=1, keepdims=True) if bandwidth is None else float(bandwidth)
    w = np.exp(-0.5 * (dist / h) ** 2)
    A = np.einsum("nk,nki,nkj->nij", w, dX, dX)
    B = np.einsum("nk,nki,nkj->nij", w, dY, dX)
    return B @ np.linalg.inv(A)


def global_affine(X, Y):
    """Least-squares affine fit Y ~ X A^T + t; returns A (3, 3)."""
    X = np.asarray(X, float)
    Y = np.asarray(Y, float)
    Xc, Yc = X - X.mean(0), Y - Y.mean(0)
    return np.linalg.lstsq(Xc, Yc, rcond=None)[0].T


def polar_decompose(F):
    """F = R U with R a proper rotation and U symmetric (right stretch).

    Works on (..., 3, 3). Returns (R, stretches, axes): principal stretches
    sorted descending and the material axes (columns) they act along. If
    det F < 0 the smallest stretch is reported negative, so a fold shows up
    as a negative stretch instead of being hidden in an improper R.
    """
    W, S, Vt = np.linalg.svd(F)
    d = np.sign(np.linalg.det(W @ Vt))
    S = S.copy()
    S[..., 2] *= d
    Wf = W.copy()
    Wf[..., :, 2] *= d[..., None]
    R = Wf @ Vt
    return R, S, np.swapaxes(Vt, -1, -2)


def strain_summary(F):
    """Per-point invariants of F: log J, principal stretches, log anisotropy,
    rotation angle (deg) and Green-Lagrange strain E = (F^T F - I) / 2."""
    J = np.linalg.det(F)
    R, S, _ = polar_decompose(F)
    c = (np.trace(R, axis1=-2, axis2=-1) - 1.0) / 2.0
    ang = np.degrees(np.arccos(np.clip(c, -1.0, 1.0)))
    E = 0.5 * (np.swapaxes(F, -1, -2) @ F - np.eye(3))
    with np.errstate(divide="ignore", invalid="ignore"):
        logJ = np.where(J > 0, np.log(np.abs(J)), np.nan)
        aniso = np.where(S[..., 2] > 0, np.log(S[..., 0] / np.abs(S[..., 2])), np.nan)
    return {"J": J, "logJ": logJ, "stretches": S, "log_anisotropy": aniso,
            "rotation_deg": ang, "green_lagrange": E}


def regional_growth_map(X, alpha=(0.45, 0.10, 0.10), width=15.0):
    """Synthetic deformation: cells with x0 > 0 (a 'ventricle' half) stretch by
    (1 + alpha) along the three axes, the other half barely grows; a smooth
    sigmoid s(x0) joins them. Returns (Y, F_true)."""
    X = np.asarray(X, float)
    a = np.asarray(alpha, float)
    s = 1.0 / (1.0 + np.exp(-X[:, 0] / width))
    ds = s * (1 - s) / width
    Y = X * (1.0 + a[None, :] * s[:, None])
    F = np.zeros((len(X), 3, 3))
    for i in range(3):
        F[:, i, i] = 1.0 + a[i] * s
        F[:, i, 0] += X[:, i] * a[i] * ds
    return Y, F


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n = 2500
    X = ellipsoid_cloud(rng, n)
    Y0, F_true = regional_growth_map(X)
    R0 = random_rotation(rng)
    sigma = 2.0
    Y = Y0 @ R0.T + np.array([40.0, -15.0, 5.0]) + rng.normal(0, sigma, (n, 3))
    true = strain_summary(F_true)
    vent = X[:, 0] > 60
    rest = X[:, 0] < -60

    A = global_affine(X, Y)
    gJ = float(np.linalg.det(A))
    F = local_deformation_gradient(X, Y, k=32)
    est = strain_summary(F)
    err_logJ = np.abs(est["logJ"] - true["logJ"])
    global_fit = {
        "log_J": _r(np.log(gJ)),
        "stretches": [_r(v) for v in polar_decompose(A)[1]],
        "true_mean_log_J_ventricle": _r(true["logJ"][vent].mean()),
        "true_mean_log_J_other": _r(true["logJ"][rest].mean()),
    }
    local = {
        "k": 32,
        "est_mean_log_J_ventricle": _r(np.nanmean(est["logJ"][vent])),
        "est_mean_log_J_other": _r(np.nanmean(est["logJ"][rest])),
        "median_abs_err_log_J": _r(np.nanmedian(err_logJ)),
        "corr_log_J_vs_truth": _r(np.corrcoef(est["logJ"], true["logJ"])[0, 1]),
        "est_max_stretch_ventricle": _r(np.median(est["stretches"][vent, 0])),
        "true_max_stretch_ventricle": _r(np.median(true["stretches"][vent, 0])),
        "est_rotation_deg_median": _r(np.median(est["rotation_deg"]), 2),
        "true_global_rotation_deg": _r(np.degrees(np.arccos(np.clip((np.trace(R0) - 1) / 2, -1, 1))), 2),
    }

    band = np.abs(X[:, 0]) < 25
    interior = np.abs(X[:, 0]) > 100
    sweep = {}
    for k in (8, 16, 32, 64, 128, 320):
        Fk = local_deformation_gradient(X, Y, k=k)
        ek = strain_summary(Fk)
        e = np.abs(ek["logJ"] - true["logJ"])
        sweep[str(k)] = {
            "median_abs_err_log_J_interior": _r(np.nanmedian(e[interior])),
            "median_abs_err_log_J_transition_band": _r(np.nanmedian(e[band])),
        }

    # a locally mirrored matching (e.g. a lobe matched the wrong way round)
    # folds the field: J = -1 inside, J <= 0 flagged
    Yb = Y.copy()
    centre = np.array([-150.0, 0.0, 0.0])
    dist_c = np.linalg.norm(X - centre, axis=1)
    inside = dist_c < 60
    yc = Yb[inside].mean(0)
    Yb[inside, 0] = 2 * yc[0] - Yb[inside, 0]
    Fb = local_deformation_gradient(X, Yb, k=32)
    folded = np.linalg.det(Fb) <= 0
    folds = {
        "n_mirrored_matches": int(inside.sum()),
        "frac_folded_within_40um_of_centre": _r(folded[dist_c < 40].mean()),
        "frac_folded_60_to_90um": _r(folded[(dist_c >= 60) & (dist_c < 90)].mean()),
        "frac_folded_beyond_120um": _r(folded[dist_c > 120].mean()),
        "clean_field_frac_J_le_0": _r((np.linalg.det(F) <= 0).mean()),
    }
    return {"item": "113-local-strain-field", "seed": seed, "n_cells": n,
            "position_noise_um": sigma, "global_affine": global_fit,
            "local_field": local, "neighbourhood_size_sweep": sweep,
            "fold_detection": folds}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
