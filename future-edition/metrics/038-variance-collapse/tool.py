#!/usr/bin/env python3
"""Toolkit 038: variance collapse: the best per-cell guess is the worst population.

Predicting each cell as its expected profile (cell-type centroid) minimises
matched per-cell squared error, at exactly half the error of an equally good
sampled cell (sigma^2 versus 2 sigma^2). The same prediction has the wrong
spread, so distribution metrics (MMD, energy) rank it last. Choose generation
strategy by the metric family you are scored on.
"""
import argparse
import json

import numpy as np


def sqdist(a, b):
    return np.maximum((a * a).sum(1)[:, None] + (b * b).sum(1)[None] - 2 * a @ b.T, 0)


def mmd2_median(x, y):
    z = np.vstack([x, y])
    s2 = np.median(sqdist(z, z)[np.triu_indices(len(z), 1)])
    k = lambda a, b: np.exp(-sqdist(a, b) / (2 * s2))
    n, m = len(x), len(y)
    return float((k(x, x).sum() - n) / (n * (n - 1)) + (k(y, y).sum() - m) / (m * (m - 1)) - 2 * k(x, y).mean())


def energy(x, y):
    d = lambda a, b: np.sqrt(sqdist(a, b))
    return float(2 * d(x, y).mean() - d(x, x).mean() - d(y, y).mean())


def matched_mse(pred, truth):
    return float(np.mean((pred - truth) ** 2))


def pseudobulk_mse(pred, truth):
    return float(np.mean((pred.mean(0) - truth.mean(0)) ** 2))


def run(seed=7, n=500, g=20, k=5, sigma=0.8):
    rng = np.random.default_rng(seed)
    centres = rng.normal(size=(k, g)) * 1.5
    lab = rng.integers(0, k, n)
    truth = centres[lab] + sigma * rng.normal(size=(n, g))
    preds = {"sampled_cells": centres[lab] + sigma * rng.normal(size=(n, g)),
             "shrunk_halfway": centres[lab] + 0.5 * sigma * rng.normal(size=(n, g)),
             "centroid_per_cell": centres[lab].copy()}
    res = {}
    for name, p in preds.items():
        res[name] = {"matched_mse": round(matched_mse(p, truth), 4),
                     "pseudobulk_mse": round(pseudobulk_mse(p, truth), 5),
                     "mmd2_median": round(mmd2_median(p, truth), 5),
                     "energy": round(energy(p, truth), 4),
                     "mean_gene_variance_ratio": round(float(np.mean(p.var(0) / truth.var(0))), 3)}
    return {"item": "038-variance-collapse", "seed": seed, "sigma": sigma,
            "expected_matched_mse": {"sampled_cells": round(2 * sigma ** 2, 4),
                                     "shrunk_halfway": round(1.25 * sigma ** 2, 4),
                                     "centroid_per_cell": round(sigma ** 2, 4)},
            "results": res,
            "note": "MMD/energy are illustrative reimplementations; check veckit for the official definitions"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
