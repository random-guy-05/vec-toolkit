#!/usr/bin/env python3
"""Toolkit 112: extrapolating a shape past the last stage with a fractional
matrix power of the stage-to-stage deformation.

Given matched cells at two stages, fit the centred linear map A (x2 - c2 ~ A
(x1 - c1)). Extrapolating each cell on a straight line, x3 = x2 + h (x2 - x1),
treats a turn as a push. For a rotation by theta per step it inflates the
rotation plane by |(1 + h) e^{i theta} - h| (sqrt(5 - 4 cos theta) at h = 1).
The log-linear rule x3 - c3 = A^h (x2 - c2) with A^h = V diag(lambda^h) V^-1 is
exact when the tissue deforms under a constant velocity gradient, x(t) =
expm(t G) x0. When A has a negative real eigenvalue (a reflection or a
half-turn) A^h is not real; the tool flags this and falls back to the polar
power R^h S^h.
Synthetic data only. NumPy + stdlib.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def expm(M, terms=20):
    """Matrix exponential by scaling and squaring with a Taylor series."""
    M = np.asarray(M, float)
    k = max(0, int(np.ceil(np.log2(max(np.linalg.norm(M, 1), 1e-16)))) + 1)
    S = M / 2 ** k
    E, T = np.eye(len(M)), np.eye(len(M))
    for i in range(1, terms):
        T = T @ S / i
        E = E + T
    for _ in range(k):
        E = E @ E
    return E


def hat(w):
    return np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]], float)


def centred_linear_fit(X1, X2):
    """Least-squares A with (X2 - c2) ~ (X1 - c1) A^T. Returns (A, c1, c2)."""
    c1, c2 = X1.mean(0), X2.mean(0)
    sol, *_ = np.linalg.lstsq(X1 - c1, X2 - c2, rcond=None)
    return sol.T, c1, c2


def matrix_power(A, h, tol=1e-8):
    """Principal real power A^h via eigendecomposition.
    Returns (A^h, ok); ok is False when an eigenvalue is real and <= 0 or the
    result is not real (then the principal power is not a real deformation)."""
    lam, V = np.linalg.eig(A)
    bad = np.any((np.abs(lam.imag) < 1e-12) & (lam.real <= 0))
    with np.errstate(divide="ignore", invalid="ignore"):
        Lh = np.exp(h * np.log(lam.astype(complex)))
    M = V @ np.diag(Lh) @ np.linalg.inv(V)
    ok = (not bad) and np.abs(M.imag).max() < tol * max(1.0, np.abs(M.real).max())
    return M.real, bool(ok)


def _rotation_power(R, h):
    ang = float(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))
    if ang < 1e-12:
        return np.eye(3)
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) / (2 * np.sin(ang))
    return expm(hat(v) * h * ang)


def polar_power(A, h):
    """R^h S^h from the polar decomposition A = R S (R proper rotation, S
    symmetric positive definite). Defined for any A with det > 0."""
    U, sig, Vt = np.linalg.svd(A)
    if np.linalg.det(U @ Vt) < 0:
        raise ValueError("det(A) <= 0: no proper polar decomposition")
    R = U @ Vt
    S_h = Vt.T @ np.diag(sig ** h) @ Vt
    return _rotation_power(R, h) @ S_h


def predict(X1, X2, h, method):
    """Positions h steps after X2 (steps measured in X1 -> X2 units)."""
    A, c1, c2 = centred_linear_fit(X1, X2)
    c3 = c2 + h * (c2 - c1)
    if method == "copy_last":
        return X2.copy()
    if method == "linear_per_cell":
        return X2 + h * (X2 - X1)
    if method == "isotropic_growth":
        s = np.sqrt(((X2 - c2) ** 2).sum(1).mean() / ((X1 - c1) ** 2).sum(1).mean())
        return c3 + s ** h * (X2 - c2)
    if method == "matrix_power":
        M, ok = matrix_power(A, h)
        if not ok:
            M = polar_power(A, h)
        return c3 + (X2 - c2) @ M.T
    if method == "polar_power":
        return c3 + (X2 - c2) @ polar_power(A, h).T
    raise ValueError(method)


METHODS = ("copy_last", "linear_per_cell", "isotropic_growth", "polar_power", "matrix_power")


def gyration(X):
    Xc = X - X.mean(0)
    return Xc.T @ Xc / len(X)


def errors(P, T):
    G, H = gyration(P), gyration(T)
    return {"per_cell_rms_um": _r(np.sqrt(((P - T) ** 2).sum(1).mean()), 2),
            "gyration_rel_err": _r(np.linalg.norm(G - H) / np.linalg.norm(H), 4),
            "volume_ratio": _r(np.sqrt(np.linalg.det(G) / np.linalg.det(H)), 4)}


def organ(rng, n):
    pts = []
    while sum(len(p) for p in pts) < n:
        P = rng.uniform(-1.6, 1.6, (4 * n, 3))
        body = ((P / [1.0, 0.6, 0.45]) ** 2).sum(1) < 1
        lobe = ((P - [0.6, 0.45, 0.1]) ** 2).sum(1) < 0.35 ** 2
        pts.append(P[body | lobe])
    X = np.vstack(pts)[:n] * 100.0
    return X - X.mean(0)


def generator(omega_deg=35.0, axis=(0.2, 0.5, 1.0), log_rates=(0.25, 0.05, -0.10)):
    """Constant velocity gradient G: rotation about `axis` plus anisotropic
    log-growth along x, y, z (these do not commute)."""
    k = np.asarray(axis, float)
    k /= np.linalg.norm(k)
    return np.radians(omega_deg) * hat(k) + np.diag(log_rates)


def trajectory(X0, t, G, drift=(40.0, -10.0, 15.0)):
    return X0 @ expm(t * G).T + t * np.asarray(drift)


def run_demo(seed=7, n=500, noise=3.0):
    rng = np.random.default_rng(seed)
    G = generator()
    X0 = organ(rng, n)
    X1 = trajectory(X0, 0.0, G) + rng.normal(0, noise, (n, 3))
    X2 = trajectory(X0, 1.0, G) + rng.normal(0, noise, (n, 3))
    out = {}
    for h in (1.0, 2.0):
        T = trajectory(X0, 1.0 + h, G)
        out["h_%g" % h] = {m: errors(predict(X1, X2, h, m), T) for m in METHODS}
    A, _, _ = centred_linear_fit(X1, X2)
    E1 = expm(G)
    th = np.radians(35.0)
    # pure rotation: straight-line extrapolation inflates the rotation plane
    R = expm(hat([0, 0, 1.0]) * th)
    P = np.column_stack([rng.normal(size=(200, 2)) * 50, np.zeros(200)])
    P -= P.mean(0)
    lin = predict(P, P @ R.T, 1.0, "linear_per_cell")
    refl = np.diag([1.0, 1.0, -1.0]) @ expm(hat([0, 0, 1.0]) * 0.3)
    return {"item": "112-matrix-power-extrapolation", "seed": seed, "n_cells": n, "noise_sd_um": noise,
            "motion_per_step": {"rotation_deg": 35.0, "log_growth_rates": [0.25, 0.05, -0.10]},
            "fitted_step_map_rel_err": _r(np.linalg.norm(A - E1) / np.linalg.norm(E1), 5),
            "extrapolation_vs_truth": out,
            "closed_form_checks": {
                "rotation_35deg_linear_inflation": _r(np.linalg.norm(lin, axis=1).mean() / np.linalg.norm(P, axis=1).mean(), 5),
                "theory_sqrt(5-4cos)": _r(np.sqrt(5 - 4 * np.cos(th)), 5),
                "matrix_power_of_step_equals_expm_hG_err": _r(np.abs(matrix_power(E1, 2.0)[0] - expm(2.0 * G)).max(), 10),
                "reflection_flagged_not_ok": not matrix_power(refl, 0.5)[1]}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
