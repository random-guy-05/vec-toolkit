#!/usr/bin/env python3
"""Toolkit 111: interpolating a 3D shape between two stages without shrinking
it: straight-line displacement versus a rotation-aware (polar) interpolant.

Moving every cell on a straight line from stage A to its match at stage C is
the textbook displacement interpolation. When the tissue also turns, as a
looping heart tube or a rotating embryo does, straight lines cut the corner. A
rotation by theta shrinks the midpoint by cos(theta / 2) in the rotation
plane. The polar interpolant fits a similarity (s, R, t) to the matches and
moves cells along x_t = c(t) + s^t R^t (x - c_A) + t d, where R^t is
the rotation by t theta about the same axis and d is the residual
displacement. Pooling cells from both stages ("mixture") gives a doubled,
blurred shape instead.
Synthetic data only. NumPy + stdlib.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def rodrigues(axis, angle):
    k = np.asarray(axis, float)
    k = k / np.linalg.norm(k)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(angle) * K + (1 - np.cos(angle)) * K @ K


def axis_angle(R):
    """(unit axis, angle in [0, pi]) of a proper rotation."""
    ang = float(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1)))
    if ang < 1e-12:
        return np.array([1.0, 0, 0]), 0.0
    if np.pi - ang < 1e-6:  # near 180 deg: axis from the symmetric part
        w, V = np.linalg.eigh((R + np.eye(3)) / 2)
        return V[:, -1], ang
    v = np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])
    return v / (2 * np.sin(ang)), ang


def rotation_power(R, t):
    """R^t: rotation about the same axis by t times the angle."""
    k, ang = axis_angle(R)
    return rodrigues(k, t * ang)


def similarity_fit(X, Y):
    """Umeyama: Y ~ s R X + t with proper R."""
    mx, my = X.mean(0), Y.mean(0)
    Xc, Yc = X - mx, Y - my
    U, D, Vt = np.linalg.svd(Yc.T @ Xc / len(X))
    E = np.ones(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0:
        E[2] = -1
    R = (U * E) @ Vt
    s = float((D * E).sum() / (Xc ** 2).sum(1).mean())
    return s, R, my - s * R @ mx


def linear_interp(X, Y, t):
    """Straight-line displacement interpolation of matched cells."""
    return (1 - t) * X + t * Y


def polar_interp(X, Y, t):
    """Rotation-aware interpolation of matched cells (exact at t = 0 and 1)."""
    s, R, tr = similarity_fit(X, Y)
    D = Y - (s * X @ R.T + tr)
    cx, cy = X.mean(0), Y.mean(0)
    return (1 - t) * cx + t * cy + (s ** t) * (X - cx) @ rotation_power(R, t).T + t * D


def mixture_interp(rng, X, Y, t):
    """Pool a (1 - t) share of A cells with a t share of C cells."""
    n = len(X)
    k = int(round(t * n))
    return np.vstack([X[rng.choice(n, n - k, replace=False)], Y[rng.choice(len(Y), k, replace=False)]])


# matching for untracked specimens ----------------------------------------------

def _sinkhorn_bary(X, Y, eps, iters=60):
    C = ((X[:, None, :] - Y[None]) ** 2).sum(-1)
    n, m = C.shape
    f, g = np.zeros(n), np.zeros(m)
    for _ in range(iters):
        M = (g[None, :] - C) / eps
        f = -eps * (M.max(1) + np.log(np.exp(M - M.max(1, keepdims=True)).sum(1)) - np.log(m))
        M = (f[:, None] - C) / eps
        g = -eps * (M.max(0) + np.log(np.exp(M - M.max(0, keepdims=True)).sum(0)) - np.log(n))
    P = np.exp((f[:, None] + g[None, :] - C) / eps)
    return P @ Y / P.sum(1, keepdims=True)


def ot_similarity_registration(X, Y, eps_rel=0.1, rounds=30, tol_deg=0.05, starts=None):
    """Alternate entropic-OT matching and a rotation fit (OT-ICP).
    The scale is fixed at the RMS-radius ratio, because barycentric targets
    are shrunk toward the mean and would bias a fitted scale low.
    eps = eps_rel * mean squared radius of Y. Several starting rotations can
    be tried; the fit with the lowest matched residual is kept. Stops when
    the rotation changes by less than tol_deg between rounds.
    Returns (s, R, t, matched_targets)."""
    eps = eps_rel * ((Y - Y.mean(0)) ** 2).sum(1).mean()
    starts = [np.eye(3)] if starts is None else starts
    s = np.sqrt(((Y - Y.mean(0)) ** 2).sum(1).mean() / ((X - X.mean(0)) ** 2).sum(1).mean())
    best = None
    for R0 in starts:
        R, tr = R0, Y.mean(0) - s * R0 @ X.mean(0)
        for _ in range(rounds):
            T = _sinkhorn_bary(s * X @ R.T + tr, Y, eps)
            _, Rn, _ = similarity_fit(X, T)  # rotation is independent of the scale
            change = np.degrees(axis_angle(Rn @ R.T)[1])
            R, tr = Rn, Y.mean(0) - s * Rn @ X.mean(0)
            if change < tol_deg:
                break
        res = float(((s * X @ R.T + tr - T) ** 2).sum(1).mean())
        if best is None or res < best[0]:
            best = (res, s, R, tr, T)
    return best[1], best[2], best[3], best[4]


def polar_interp_from_similarity(X, s, R, tr, t, Yc):
    """Untracked version: move A cells by the similarity path only, with the
    centroid path ending at C's centroid."""
    cx = X.mean(0)
    return (1 - t) * cx + t * Yc + (s ** t) * (X - cx) @ rotation_power(R, t).T


# synthetic organ and its motion ------------------------------------------------

def organ(rng, n):
    """Asymmetric body: ellipsoid + side lobe + short tube (um)."""
    pts = []
    while sum(len(p) for p in pts) < n:
        P = rng.uniform(-1.6, 1.6, (4 * n, 3))
        body = ((P / [1.0, 0.6, 0.45]) ** 2).sum(1) < 1
        lobe = ((P - [0.6, 0.45, 0.1]) ** 2).sum(1) < 0.35 ** 2
        tube = ((P[:, 0] + 0.5) ** 2 + (P[:, 1] + 0.1) ** 2 < 0.18 ** 2) & (P[:, 2] > 0) & (P[:, 2] < 1.1)
        pts.append(P[body | lobe | tube])
    return np.vstack(pts)[:n] * 120.0


AXIS = np.array([0.3, 0.2, 1.0])


def motion(X0, t, theta_deg=70.0, growth=1.3, bend=0.0015, shift=(60.0, -30.0, 20.0)):
    """Position at time t in [0, 1]: grow by growth^t, rotate by t*theta about
    AXIS, bend z by t * bend * x^2, drift by t * shift."""
    B = X0 + t * np.column_stack([np.zeros(len(X0)), np.zeros(len(X0)), bend * X0[:, 0] ** 2])
    return (growth ** t) * B @ rodrigues(AXIS, t * np.radians(theta_deg)).T + t * np.asarray(shift)


def gyration(X):
    Xc = X - X.mean(0)
    return Xc.T @ Xc / len(X)


def shape_errors(P, T):
    """Distribution-level comparison of a predicted cloud P to truth T."""
    G, H = gyration(P), gyration(T)
    rg = lambda X: np.sqrt(np.trace(gyration(X)))
    return {"gyration_rel_err": _r(np.linalg.norm(G - H) / np.linalg.norm(H), 4),
            "rg_ratio": _r(rg(P) / rg(T), 4),
            "centroid_err_um": _r(np.linalg.norm(P.mean(0) - T.mean(0)), 2)}


def run_demo(seed=7, n=400, theta_deg=70.0):
    rng = np.random.default_rng(seed)
    X0 = organ(rng, n)
    A, C, Bt = motion(X0, 0.0, theta_deg), motion(X0, 1.0, theta_deg), motion(X0, 0.5, theta_deg)
    tracked = {}
    for name, P in (("copy_A", A), ("copy_C", C), ("mixture", mixture_interp(rng, A, C, 0.5)),
                    ("linear_displacement", linear_interp(A, C, 0.5)), ("polar", polar_interp(A, C, 0.5))):
        row = shape_errors(P, Bt)
        if name in ("linear_displacement", "polar"):
            row["per_cell_rms_err_um"] = _r(np.sqrt(((P - Bt) ** 2).sum(1).mean()), 2)
        tracked[name] = row
    # untracked: independent cells at A, C and the truth at B
    A2 = motion(organ(rng, n), 0.0, theta_deg)
    C2 = motion(organ(rng, n), 1.0, theta_deg)
    B2 = motion(organ(rng, n), 0.5, theta_deg)
    s, R, tr, T = ot_similarity_registration(A2, C2)
    true_R = rodrigues(AXIS, np.radians(theta_deg))
    untracked = {
        "registration": {"scale": _r(s, 4), "true_scale": 1.3,
                         "rotation_angle_deg": _r(np.degrees(axis_angle(R)[1]), 2),
                         "rotation_error_deg": _r(np.degrees(axis_angle(R @ true_R.T)[1]), 2)},
        "mixture": shape_errors(mixture_interp(rng, A2, C2, 0.5), B2),
        "linear_on_ot_matches": shape_errors(linear_interp(A2, T, 0.5), B2),
        "polar_on_ot_similarity": shape_errors(polar_interp_from_similarity(A2, s, R, tr, 0.5, C2.mean(0)), B2),
    }
    return {"item": "111-displacement-interpolation", "seed": seed, "n_cells": n,
            "motion": {"rotation_deg": theta_deg, "growth": 1.3, "target_t": 0.5},
            "straight_line_shrink_theory_cos_half_theta": _r(np.cos(np.radians(theta_deg) / 2), 4),
            "tracked_cells": tracked, "untracked_specimens": untracked}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
