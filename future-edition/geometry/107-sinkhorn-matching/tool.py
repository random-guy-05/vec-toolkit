#!/usr/bin/env python3
"""Toolkit 107: entropic optimal transport (log-domain Sinkhorn) between two
3D cell clouds: choosing epsilon for cell matching, and debiasing it for use
as a shape distance.

Two specimens never share cells, so a stage-to-stage displacement field has to
come from a matching. The barycentric projection T(x_i) = sum_j P_ij y_j / a_i
of the entropic plan is noisy when epsilon is small (it matches individual
cells across independent samples) and shrinks toward the mean when epsilon is
large. The raw entropic cost is positive even between two samples of the same
shape; the Sinkhorn divergence S = OT(a,b) - OT(a,a)/2 - OT(b,b)/2 removes that
bias and equals |v|^2 exactly for a translation by v.
Synthetic data only. NumPy + stdlib.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def sqdist(X, Y):
    return np.maximum((X ** 2).sum(1)[:, None] - 2 * X @ Y.T + (Y ** 2).sum(1)[None, :], 0.0)


def _lse(M, axis):
    m = M.max(axis, keepdims=True)
    return (m + np.log(np.exp(M - m).sum(axis, keepdims=True))).squeeze(axis)


def sinkhorn(X, Y, eps, a=None, b=None, tol=1e-5, max_iter=2000, anneal=0.6):
    """Log-domain Sinkhorn for cost |x - y|^2 with epsilon annealing.

    Solves min_P <P, C> + eps KL(P | a b^T) subject to P 1 = a, P^T 1 = b.
    Returns dict(P, f, g, cost=<P,C>, ot=<a,f>+<b,g> (entropic dual value),
    marginal_err, iters).
    """
    C = sqdist(X, Y)
    n, m = C.shape
    a = np.full(n, 1.0 / n) if a is None else np.asarray(a, float)
    b = np.full(m, 1.0 / m) if b is None else np.asarray(b, float)
    la, lb = np.log(a), np.log(b)
    f, g = np.zeros(n), np.zeros(m)
    e = max(float(C.max()), eps)
    it = 0
    while True:
        e = max(e * anneal, eps)
        for _ in range(10 if e > eps else max_iter):
            f = -e * _lse((g[None, :] - C) / e + lb[None, :], 1)
            g = -e * _lse((f[:, None] - C) / e + la[:, None], 0)
            it += 1
            if e == eps and it % 10 == 0:
                P = np.exp((f[:, None] + g[None, :] - C) / e + la[:, None] + lb[None, :])
                if np.abs(P.sum(1) - a).sum() < tol:
                    break
        if e == eps:
            break
    P = np.exp((f[:, None] + g[None, :] - C) / eps + la[:, None] + lb[None, :])
    return {"P": P, "f": f, "g": g, "cost": float((P * C).sum()), "ot": float(a @ f + b @ g),
            "marginal_err": float(np.abs(P.sum(1) - a).sum() + np.abs(P.sum(0) - b).sum()), "iters": it}


def barycentric_map(X, Y, eps, **kw):
    """Matched position of each X cell in Y: sum_j P_ij y_j / a_i."""
    res = sinkhorn(X, Y, eps, **kw)
    P = res["P"]
    return P @ Y / P.sum(1, keepdims=True), res


def sinkhorn_divergence(X, Y, eps, **kw):
    """Debiased: OT(X,Y) - OT(X,X)/2 - OT(Y,Y)/2 (entropic dual values)."""
    return (sinkhorn(X, Y, eps, **kw)["ot"] - 0.5 * sinkhorn(X, X, eps, **kw)["ot"]
            - 0.5 * sinkhorn(Y, Y, eps, **kw)["ot"])


def sample_ellipsoid(rng, n, axes=(150.0, 100.0, 80.0)):
    u = rng.normal(size=(n, 3))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    return u * (rng.random(n) ** (1 / 3))[:, None] * np.asarray(axes)


def deform(X):
    """Known smooth stage-to-stage map: anisotropic growth, a bend, a shift."""
    x, y, z = X.T
    return np.column_stack([1.2 * x + 10.0, y + 0.003 * x ** 2 - 20.0, 0.9 * z])


def matching_experiment(rng, n=300, eps_grid=(20.0, 80.0, 320.0, 1280.0, 5120.0, 20480.0), noise=3.0):
    X = sample_ellipsoid(rng, n)
    Y = deform(sample_ellipsoid(rng, n)) + rng.normal(0, noise, (n, 3))  # independent cells
    target = deform(X)
    Yc = Y - Y.mean(0)
    spacing = float(np.sqrt(np.sort(sqdist(Y, Y), 1)[:, 1]).mean())
    rows = {}
    for eps in eps_grid:
        T, res = barycentric_map(X, Y, eps)
        err = np.linalg.norm(T - target, axis=1)
        Tc = T - T.mean(0)
        rows["eps_%g" % eps] = {
            "eps_over_spacing_sq": _r(eps / spacing ** 2, 3),
            "rms_map_error_um": _r(np.sqrt((err ** 2).mean()), 2),
            "spread_ratio_T_over_Y": _r(np.sqrt((Tc ** 2).sum(1).mean() / (Yc ** 2).sum(1).mean()), 4),
            "marginal_err": float("%.2e" % res["marginal_err"]),
        }
    best = min(rows, key=lambda k: rows[k]["rms_map_error_um"])
    return {"n_cells": n, "mean_nn_spacing_um": _r(spacing, 2), "by_eps_um2": rows, "best": best}


def debias_experiment(rng, n=300, eps=400.0, shift=(20.0, 0.0, 0.0)):
    X = sample_ellipsoid(rng, n)
    X2 = sample_ellipsoid(rng, n)  # same shape, different cells
    v = np.asarray(shift)
    return {
        "eps_um2": eps,
        "same_shape_raw_entropic_ot": _r(sinkhorn(X, X2, eps)["ot"], 2),
        "same_shape_sinkhorn_divergence": _r(sinkhorn_divergence(X, X2, eps), 2),
        "translated_copy_sinkhorn_divergence": _r(sinkhorn_divergence(X, X + v, eps), 4),
        "translation_sq_norm_um2": _r(v @ v, 4),
        "translated_copy_raw_entropic_ot": _r(sinkhorn(X, X + v, eps)["ot"], 2),
    }


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    return {"item": "107-sinkhorn-matching", "seed": seed,
            "matching_independent_samples": matching_experiment(rng),
            "debiasing": debias_experiment(rng)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
