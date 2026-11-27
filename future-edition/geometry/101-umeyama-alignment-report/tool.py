#!/usr/bin/env python3
"""Toolkit 101: similarity (Umeyama) alignment with a residual report,
bootstrap rotation uncertainty, robust reweighting and the scale bias caused
by noise in the source cloud.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def random_rotation(rng):
    """Uniform random proper rotation (QR of a Gaussian matrix)."""
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q * np.sign(np.diag(r))
    if np.linalg.det(q) < 0:
        q[:, 0] = -q[:, 0]
    return q


def rotation_angle_deg(R):
    """Angle of a rotation matrix in degrees."""
    c = (np.trace(R) - 1.0) / 2.0
    return float(np.degrees(np.arccos(np.clip(c, -1.0, 1.0))))


def umeyama(X, Y, w=None, with_scale=True):
    """Weighted similarity fit: minimise sum_i w_i ||s R X_i + t - Y_i||^2.

    Returns (s, R, t) with R a proper rotation (det +1).
    X, Y: (n, 3) arrays of corresponding points.
    """
    X = np.asarray(X, float)
    Y = np.asarray(Y, float)
    w = np.ones(len(X)) if w is None else np.asarray(w, float)
    w = w / w.sum()
    mx, my = w @ X, w @ Y
    Xc, Yc = X - mx, Y - my
    S = (Yc * w[:, None]).T @ Xc
    U, D, Vt = np.linalg.svd(S)
    E = np.ones(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0:
        E[2] = -1.0
    R = (U * E) @ Vt
    var_x = float(w @ (Xc ** 2).sum(1))
    s = float((D * E).sum() / var_x) if with_scale else 1.0
    t = my - s * R @ mx
    return s, R, t


def apply(X, s, R, t):
    return s * np.asarray(X, float) @ R.T + t


def robust_umeyama(X, Y, iters=30, c_mult=3.0, with_scale=True):
    """Iteratively reweighted fit with Tukey bisquare weights on residual norms.

    The cut-off is c_mult * 1.4826 * median residual. Returns (s, R, t, w).
    """
    s, R, t = umeyama(X, Y, with_scale=with_scale)
    w = np.ones(len(X))
    for _ in range(iters):
        res = np.linalg.norm(apply(X, s, R, t) - Y, axis=1)
        c = c_mult * 1.4826 * np.median(res) + 1e-12
        w_new = np.where(res < c, (1 - (res / c) ** 2) ** 2, 0.0)
        if w_new.sum() < 4:
            break
        s, R, t = umeyama(X, Y, w_new, with_scale=with_scale)
        if np.max(np.abs(w_new - w)) < 1e-8:
            w = w_new
            break
        w = w_new
    return s, R, t, w


def predicted_scale_attenuation(var_x_observed, sigma_x):
    """Expected factor by which isotropic source noise (sd sigma_x per axis)
    shrinks the least-squares scale: V / (V + 3 sigma^2) with V the clean
    source variance (mean squared distance to centroid)."""
    V = var_x_observed - 3 * sigma_x ** 2
    return V / var_x_observed


def corrected_scale(s_hat, X, sigma_x):
    """Undo the attenuation when the source noise sd sigma_x is known."""
    Xc = np.asarray(X, float) - np.mean(X, 0)
    var_obs = float((Xc ** 2).sum(1).mean())
    return s_hat / predicted_scale_attenuation(var_obs, sigma_x)


def alignment_report(X, Y, n_boot=200, seed=0, with_scale=True, top=5):
    """Fit, then report residuals and bootstrap uncertainty of the fit."""
    rng = np.random.default_rng(seed)
    s, R, t = umeyama(X, Y, with_scale=with_scale)
    res = np.linalg.norm(apply(X, s, R, t) - Y, axis=1)
    n = len(X)
    angles, scales = [], []
    for _ in range(n_boot):
        idx = rng.integers(0, n, n)
        sb, Rb, _ = umeyama(X[idx], Y[idx], with_scale=with_scale)
        angles.append(rotation_angle_deg(Rb @ R.T))
        scales.append(sb)
    worst = np.argsort(res)[::-1][:top]
    return {
        "scale": s, "rotation": R, "translation": t,
        "rmsd": float(np.sqrt(np.mean(res ** 2))),
        "residual_median": float(np.median(res)),
        "residual_p95": float(np.quantile(res, 0.95)),
        "boot_rotation_deg_rms": float(np.sqrt(np.mean(np.square(angles)))),
        "boot_scale_ci95": [float(np.quantile(scales, 0.025)), float(np.quantile(scales, 0.975))],
        "worst_indices": [int(i) for i in worst],
        "worst_residuals": [float(res[i]) for i in worst],
    }


def ellipsoid_cloud(rng, n, axes=(300.0, 200.0, 150.0)):
    u = rng.normal(size=(n, 3))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    r = rng.random(n) ** (1 / 3)
    return u * r[:, None] * np.asarray(axes)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n = 800
    X = ellipsoid_cloud(rng, n)
    R_true = random_rotation(rng)
    s_true, t_true = 1.12, np.array([50.0, -20.0, 10.0])
    sigma_y = 5.0
    Y = apply(X, s_true, R_true, t_true) + rng.normal(0, sigma_y, (n, 3))

    rep = alignment_report(X, Y, n_boot=200, seed=seed)
    clean = {
        "rmsd_um": _r(rep["rmsd"], 3),
        "rmsd_expected_from_noise_um": _r(np.sqrt(3) * sigma_y, 3),
        "scale_error": _r(rep["scale"] - s_true, 5),
        "rotation_error_deg": _r(rotation_angle_deg(rep["rotation"] @ R_true.T), 4),
        "boot_rotation_deg_rms": _r(rep["boot_rotation_deg_rms"], 4),
        "boot_scale_ci95": [_r(v, 5) for v in rep["boot_scale_ci95"]],
    }

    # 6% of correspondences are wrong (e.g. mismatched landmarks)
    Yo = Y.copy()
    bad = rng.choice(n, int(0.06 * n), replace=False)
    Yo[bad] = rng.uniform(Y.min(0), Y.max(0), (len(bad), 3))
    sp, Rp, _ = umeyama(X, Yo)
    sr, Rr, _, w = robust_umeyama(X, Yo)
    rep_o = alignment_report(X, Yo, n_boot=50, seed=seed)
    outliers = {
        "n_bad": int(len(bad)),
        "plain_rotation_error_deg": _r(rotation_angle_deg(Rp @ R_true.T), 3),
        "plain_scale_error": _r(sp - s_true, 4),
        "robust_rotation_error_deg": _r(rotation_angle_deg(Rr @ R_true.T), 3),
        "robust_scale_error": _r(sr - s_true, 4),
        "bad_points_downweighted_frac": _r(np.mean(w[bad] < 0.05), 3),
        "worst5_residuals_are_bad_frac": _r(np.mean(np.isin(rep_o["worst_indices"], bad)), 3),
    }

    # noise in the SOURCE cloud biases the least-squares scale downward
    sigma_x = 40.0
    Xn = X + rng.normal(0, sigma_x, X.shape)
    Yc = apply(X, s_true, R_true, t_true)
    s_hat, _, _ = umeyama(Xn, Yc)
    Xc = Xn - Xn.mean(0)
    att = predicted_scale_attenuation(float((Xc ** 2).sum(1).mean()), sigma_x)
    s_rev, _, _ = umeyama(Yc, Xn)  # fitting the other way
    scale_bias = {
        "sigma_x_um": sigma_x,
        "true_scale": s_true,
        "fitted_scale": _r(s_hat, 4),
        "predicted_fitted_scale": _r(s_true * att, 4),
        "corrected_scale": _r(corrected_scale(s_hat, Xn, sigma_x), 4),
        "reverse_fit_scale_inverted": _r(1.0 / s_rev, 4),
    }
    return {"item": "101-umeyama-alignment-report", "seed": seed, "n_cells": n,
            "clean_fit": clean, "with_6pct_bad_matches": outliers,
            "source_noise_scale_bias": scale_bias}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
