#!/usr/bin/env python3
"""Toolkit 037: scale log ratio: which scale estimator, and how outliers move it.

Illustrative reimplementation; check veckit for the official definition.
Scale log ratio = |log(s(pred) / s(truth))| for a size estimator s. Every
reasonable s is scale-equivariant, so a pure 1.2x enlargement gives |log 1.2|
for all of them. They disagree on outlier cells (RMS radius has zero breakdown
point) and on shape changes such as a hollow shell with the same RMS radius.
"""
import argparse
import json

import numpy as np


def rms_radius(x):
    return float(np.sqrt(np.mean(np.sum((x - x.mean(0)) ** 2, 1))))


def median_radius(x):
    """Median distance to the coordinate-wise median."""
    return float(np.median(np.linalg.norm(x - np.median(x, 0), axis=1)))


def median_pair_distance(x, max_n=800, rng=None):
    if len(x) > max_n:
        rng = np.random.default_rng(0) if rng is None else rng
        x = x[rng.choice(len(x), max_n, replace=False)]
    i, j = np.triu_indices(len(x), 1)
    return float(np.median(np.linalg.norm(x[i] - x[j], axis=1)))


def trimmed_rms(x, keep=0.95):
    """RMS radius about the coordinate-wise median of the closest `keep` fraction of cells."""
    r = np.linalg.norm(x - np.median(x, 0), axis=1)
    r = np.sort(r)[: max(1, int(round(keep * len(r))))]
    return float(np.sqrt(np.mean(r ** 2)))


ESTIMATORS = {"rms_radius": rms_radius, "median_radius": median_radius,
              "median_pair_distance": median_pair_distance, "trimmed_rms_95": trimmed_rms}


def scale_log_ratio(pred, truth, estimator=rms_radius):
    return float(abs(np.log(estimator(pred) / estimator(truth))))


def ball(rng, n, radius=1.0):
    v = rng.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    return v * radius * (rng.random(n) ** (1 / 3))[:, None]


def shell(rng, n, radius):
    v = rng.normal(size=(n, 3))
    return radius * v / np.linalg.norm(v, axis=1, keepdims=True)


def with_outliers(rng, x, frac, dist):
    k = int(round(frac * len(x)))
    y = x.copy()
    y[:k] = shell(rng, k, dist)
    return y


def run(seed=7, n=800):
    rng = np.random.default_rng(seed)
    t = ball(rng, n)
    rep = ball(rng, n)
    preds = {"replicate": rep, "enlarged_x1.2": 1.2 * rep,
             "outliers_1pct_at_5R": with_outliers(rng, rep, 0.01, 5.0),
             "outliers_5pct_at_5R": with_outliers(rng, rep, 0.05, 5.0),
             "hollow_shell_same_rms": shell(rng, n, np.sqrt(3 / 5))}
    res = {k: {e: round(scale_log_ratio(p, t, f), 4) for e, f in ESTIMATORS.items()} for k, p in preds.items()}
    r0 = rms_radius(t)
    approx = float(abs(np.log(np.sqrt(0.99 * r0 ** 2 + 0.01 * 25.0) / r0)))
    return {"item": "037-scale-log-ratio-robustness", "seed": seed, "n_cells": n,
            "scale_log_ratio": res,
            "rms_outlier_approx_1pct": round(approx, 4),
            "log_1.2": round(float(np.log(1.2)), 4),
            "note": "illustrative reimplementation; check veckit for the official definition"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
