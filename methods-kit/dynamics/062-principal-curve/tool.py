#!/usr/bin/env python3
"""Methods Kit 062: fitting a principal curve to a trajectory.

A principal curve is a smooth one-dimensional curve that passes through the
middle of a point cloud: every point on it is the average of the data that
project onto it (self-consistency). It is the standard way to turn a
developmental cloud in a low-dimensional space into an ordered trajectory and
to give each cell a position along it. This item implements the
Hastie-Stuetzle alternation: project cells onto the curve, parameterise by arc
length, re-smooth every coordinate against that parameter with a local-linear
kernel smoother.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def local_linear(lam, Y, grid, h):
    """Gaussian-kernel local-linear regression of each column of Y on lam, evaluated at grid."""
    out = np.empty((len(grid), Y.shape[1]))
    for g, x0 in enumerate(grid):
        z = lam - x0
        w = np.exp(-0.5 * (z / h) ** 2) + 1e-12
        s0, s1, s2 = w.sum(), (w * z).sum(), (w * z * z).sum()
        t0, t1 = w @ Y, (w * z) @ Y
        out[g] = (s2 * t0 - s1 * t1) / (s0 * s2 - s1 * s1)
    return out


def project_to_polyline(X, P):
    """Nearest point of the polyline through P (m, d) for each row of X.
    Returns arc-length position, squared distance, and the projected points."""
    A, B = P[:-1], P[1:]
    seg = B - A
    L2 = (seg ** 2).sum(1)
    seglen = np.sqrt(L2)
    cum = np.r_[0.0, np.cumsum(seglen)]
    XA = X[:, None, :] - A[None]
    u = np.clip((XA * seg[None]).sum(2) / np.maximum(L2, 1e-300)[None], 0.0, 1.0)
    proj = A[None] + u[:, :, None] * seg[None]
    d2 = ((X[:, None, :] - proj) ** 2).sum(2)
    j = d2.argmin(1)
    idx = np.arange(len(X))
    return cum[j] + u[idx, j] * seglen[j], d2[idx, j], proj[idx, j]


def principal_curve(X, bandwidth=0.08, n_knots=80, n_iter=60, tol=1e-4):
    """Fit a principal curve. bandwidth is a fraction of the curve length.
    Returns dict: knots (n_knots, d), lam (arc-length position of each cell, 0..1 scaled),
    sse_history, length."""
    X = np.asarray(X, float)
    mu = X.mean(0)
    u, s, vt = np.linalg.svd(X - mu, full_matrices=False)
    lam = (X - mu) @ vt[0]
    lam = (lam - lam.min()) / np.ptp(lam)
    hist = []
    knots = None
    for _ in range(n_iter):
        grid = np.linspace(0, 1, n_knots)
        knots = local_linear(lam, X, grid, bandwidth)
        arc, d2, _ = project_to_polyline(X, knots)
        # re-parameterise by arc length of the new curve, rescaled to 0..1
        seglen = np.sqrt((np.diff(knots, axis=0) ** 2).sum(1))
        length = float(seglen.sum())
        lam = arc / length
        hist.append(float(d2.sum()))
        if len(hist) > 1 and abs(hist[-2] - hist[-1]) < tol * hist[-2]:
            break
    knots = local_linear(lam, X, np.linspace(0, 1, n_knots), bandwidth)
    length = float(np.sqrt((np.diff(knots, axis=0) ** 2).sum(1)).sum())
    return {"knots": knots, "lam": lam, "sse_history": hist, "length": length}


def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    return float(np.corrcoef(ra, rb)[0, 1])


def noisy_arc(n, rng, noise=0.07, sweep=np.pi, extra_dims=0):
    th = rng.random(n) * sweep
    X = np.c_[np.cos(th), np.sin(th)] + rng.normal(0, noise, (n, 2))
    if extra_dims:
        X = np.c_[X, rng.normal(0, noise, (n, extra_dims))]
    return X, th


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    noise = 0.07
    X, th = noisy_arc(500, rng, noise)
    fit = principal_curve(X)
    K = fit["knots"]
    radial_err = np.abs(np.hypot(K[:, 0], K[:, 1]) - 1.0)
    # straight line (first principal component) for comparison
    mu = X.mean(0)
    vt = np.linalg.svd(X - mu, full_matrices=False)[2]
    line_res = ((X - mu) - ((X - mu) @ vt[0])[:, None] * vt[0]) ** 2
    h = fit["sse_history"]
    return {
        "item": "062-principal-curve", "seed": seed, "n_cells": len(X), "noise_sd": noise,
        "curve_length": _r(fit["length"]), "true_arc_length": _r(np.pi),
        "mean_abs_radial_error_of_curve": _r(radial_err.mean()),
        "max_abs_radial_error_of_curve": _r(radial_err.max()),
        "spearman_position_vs_true_angle": _r(abs(spearman(fit["lam"], th))),
        "residual_over_perpendicular_noise_floor": _r(h[-1] / (len(X) * noise ** 2)),
        "straight_line_residual_over_noise_floor": _r(line_res.sum() / (len(X) * noise ** 2)),
        "iterations": len(h), "sse_first_last": [_r(h[0], 3), _r(h[-1], 3)],
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
