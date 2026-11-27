#!/usr/bin/env python3
"""Toolkit 039: precision and recall for generated cell populations.

A single distribution distance (MMD) says "how different", not "how". The
k-NN manifold estimate of precision (are predicted cells inside the truth's
support?) and recall (is the truth's support covered?) separates mode collapse
(missing cell types) from over-dispersion (cells in impossible states).
Method after Kynkaanniemi et al. (2019). Not a challenge metric.
"""
import argparse
import json

import numpy as np


def sqdist(a, b):
    return np.maximum((a * a).sum(1)[:, None] + (b * b).sum(1)[None] - 2 * a @ b.T, 0)


def knn_radii(x, k):
    d = sqdist(x, x)
    return np.sqrt(np.sort(d, 1)[:, k])  # column 0 is the point itself


def coverage(support, queries, k):
    """Fraction of query points inside the union of k-NN balls of `support`."""
    r = knn_radii(support, k)
    d = np.sqrt(sqdist(queries, support))
    return float(np.mean((d <= r[None, :]).any(1)))


def precision_recall(pred, truth, k=5):
    return {"precision": coverage(truth, pred, k), "recall": coverage(pred, truth, k)}


def mmd2_median(x, y):
    z = np.vstack([x, y])
    s2 = np.median(sqdist(z, z)[np.triu_indices(len(z), 1)])
    kf = lambda a, b: np.exp(-sqdist(a, b) / (2 * s2))
    n, m = len(x), len(y)
    return float((kf(x, x).sum() - n) / (n * (n - 1)) + (kf(y, y).sum() - m) / (m * (m - 1)) - 2 * kf(x, y).mean())


def clusters(rng, n, centres, keep=None, sd=1.0):
    idx = np.arange(len(centres)) if keep is None else np.asarray(keep)
    lab = rng.choice(idx, n)
    return centres[lab] + sd * rng.normal(size=(n, centres.shape[1]))


def run(seed=7, n=600, k=5):
    rng = np.random.default_rng(seed)
    centres = rng.normal(size=(6, 8)) * 4.0
    truth = clusters(rng, n, centres)
    preds = {"replicate": clusters(rng, n, centres),
             "mode_collapse_3_of_6_types": clusters(rng, n, centres, keep=[0, 1, 2]),
             "overdispersed_sd_x2": clusters(rng, n, centres, sd=2.0),
             "underdispersed_sd_x0.5": clusters(rng, n, centres, sd=0.5)}
    res = {name: {**{m: round(v, 4) for m, v in precision_recall(p, truth, k).items()},
                  "mmd2_median": round(mmd2_median(p, truth), 5)} for name, p in preds.items()}
    return {"item": "039-distribution-precision-recall", "seed": seed, "k": k, "n_cells": n,
            "results": res,
            "note": "diagnostic, not a challenge metric; MMD is an illustrative reimplementation"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
