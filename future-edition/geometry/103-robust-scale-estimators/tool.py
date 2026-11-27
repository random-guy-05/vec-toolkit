#!/usr/bin/env python3
"""Toolkit 103: choosing a scale estimator for a cell cloud.

Compares common size summaries (RMS radius, mean radius, median radius about a
geometric median, 90 % trimmed RMS radius, bounding-box diagonal, 5-95 %
quantile box, covariance determinant root) on three stresses: a few far debris
cells, a single extreme cell, and random subsampling. All estimators are scale
equivariant; they differ a lot in robustness. Synthetic data only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def geometric_median(X, iters=200, tol=1e-9):
    """Weiszfeld iterations for the point minimising the sum of distances."""
    m = np.median(X, 0)
    for _ in range(iters):
        d = np.linalg.norm(X - m, axis=1)
        d = np.maximum(d, 1e-12)
        w = 1.0 / d
        m_new = (w[:, None] * X).sum(0) / w.sum()
        if np.linalg.norm(m_new - m) < tol * (1 + np.linalg.norm(m)):
            return m_new
        m = m_new
    return m


def _pca_rotate(X, center):
    C = np.cov((X - center).T)
    _, V = np.linalg.eigh(C)
    return (X - center) @ V


def rms_radius(X):
    return float(np.sqrt(((X - X.mean(0)) ** 2).sum(1).mean()))


def mean_radius(X):
    return float(np.linalg.norm(X - X.mean(0), axis=1).mean())


def median_radius(X):
    return float(np.median(np.linalg.norm(X - geometric_median(X), axis=1)))


def trimmed_rms_radius(X, keep=0.9):
    d = np.linalg.norm(X - geometric_median(X), axis=1)
    d = np.sort(d)[: max(1, int(keep * len(d)))]
    return float(np.sqrt((d ** 2).mean()))


def bbox_diagonal(X):
    return float(np.linalg.norm(X.max(0) - X.min(0)))


def quantile_box(X, lo=0.05, hi=0.95):
    """Geometric mean of the 5-95 % spans along the principal axes."""
    P = _pca_rotate(X, geometric_median(X))
    spans = np.quantile(P, hi, axis=0) - np.quantile(P, lo, axis=0)
    return float(np.prod(spans) ** (1 / 3))


def cov_det_root(X):
    """det(cov)^(1/6): geometric mean of the principal standard deviations."""
    return float(np.linalg.det(np.cov(X.T)) ** (1 / 6))


ESTIMATORS = {
    "rms_radius": rms_radius,
    "mean_radius": mean_radius,
    "median_radius": median_radius,
    "trimmed_rms_radius_90": trimmed_rms_radius,
    "bbox_diagonal": bbox_diagonal,
    "quantile_box_5_95": quantile_box,
    "cov_det_root": cov_det_root,
}

# closed forms for a uniform solid ball of radius R (value / R)
BALL_CLOSED_FORM = {
    "rms_radius": np.sqrt(3 / 5),
    "mean_radius": 0.75,
    "median_radius": 0.5 ** (1 / 3),
    "cov_det_root": np.sqrt(1 / 5),
}


def ellipsoid(rng, n, axes):
    u = rng.normal(size=(n, 3))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    return u * (rng.random(n) ** (1 / 3))[:, None] * np.asarray(axes)


def add_debris(rng, X, frac, dist_lo=3.0, dist_hi=6.0):
    """Replace a fraction of cells by debris at 3-6 x the RMS radius."""
    Y = X.copy()
    k = int(round(frac * len(X)))
    idx = rng.choice(len(X), k, replace=False)
    u = rng.normal(size=(k, 3))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    Y[idx] = X.mean(0) + u * rng.uniform(dist_lo, dist_hi, k)[:, None] * rms_radius(X)
    return Y


def stress_table(X, rng, n_sub=40, sub_frac=0.1):
    out = {}
    X1 = add_debris(rng, X, 0.01)
    X5 = add_debris(rng, X, 0.05)
    Xs = X.copy()
    Xs[0] = X.mean(0) + np.array([50.0, 0, 0]) * rms_radius(X)
    subs = [X[rng.choice(len(X), int(sub_frac * len(X)), replace=False)] for _ in range(n_sub)]
    for name, f in ESTIMATORS.items():
        base = f(X)
        vals = np.array([f(S) for S in subs])
        out[name] = {
            "bias_1pct_debris": _r(f(X1) / base - 1, 4),
            "bias_5pct_debris": _r(f(X5) / base - 1, 4),
            "bias_one_far_cell": _r(f(Xs) / base - 1, 4),
            "cv_10pct_subsample": _r(vals.std() / vals.mean(), 4),
        }
    return out


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X = ellipsoid(rng, 5000, (300.0, 200.0, 150.0))
    table = stress_table(X, rng)
    B = ellipsoid(rng, 100000, (1.0, 1.0, 1.0))
    ball = {k: {"closed_form": _r(v, 4), "sample": _r(ESTIMATORS[k](B), 4)}
            for k, v in BALL_CLOSED_FORM.items()}
    robust = [k for k, v in table.items() if abs(v["bias_5pct_debris"]) < 0.05 and abs(v["bias_one_far_cell"]) < 0.01]
    return {"item": "103-robust-scale-estimators", "seed": seed, "n_cells": 5000,
            "stress_relative_change": table,
            "unit_ball_check": ball,
            "robust_to_debris_and_single_outlier": robust}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
