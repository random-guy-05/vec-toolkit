#!/usr/bin/env python3
"""Toolkit 035: gene-gene co-variation: what per-gene marginal checks cannot see.

Permuting each gene column independently keeps every per-gene distribution
exactly but destroys gene modules. Per-gene metrics score that as perfect; a
correlation-matrix distance and a joint kernel metric do not. Use the
correlation distance as a cheap extra diagnostic for generated cells.
"""
import argparse
import json

import numpy as np


def marginal_w1(x, y):
    """Mean over genes of the 1D Wasserstein-1 distance (equal cell counts: sorted matching)."""
    return float(np.mean(np.abs(np.sort(x, 0) - np.sort(y, 0))))


def corr_distance(x, y):
    """RMS difference of off-diagonal Pearson correlations between genes."""
    rx, ry = np.corrcoef(x, rowvar=False), np.corrcoef(y, rowvar=False)
    iu = np.triu_indices(rx.shape[0], 1)
    return float(np.sqrt(np.mean((rx[iu] - ry[iu]) ** 2)))


def mmd2_median(x, y):
    sq = lambda a, b: np.maximum((a * a).sum(1)[:, None] + (b * b).sum(1)[None] - 2 * a @ b.T, 0)
    z = np.vstack([x, y])
    s2 = np.median(sq(z, z)[np.triu_indices(len(z), 1)])
    k = lambda a, b: np.exp(-sq(a, b) / (2 * s2))
    n, m = len(x), len(y)
    return float((k(x, x).sum() - n) / (n * (n - 1)) + (k(y, y).sum() - m) / (m * (m - 1)) - 2 * k(x, y).mean())


def column_shuffle(x, rng):
    return np.stack([rng.permutation(x[:, j]) for j in range(x.shape[1])], 1)


def modules(rng, n=500, g=24, k=3, noise=0.6):
    load = np.zeros((k, g))
    for m in range(k):
        load[m, m * (g // k):(m + 1) * (g // k)] = rng.uniform(0.7, 1.2, g // k)
    return rng.normal(size=(n, k)) @ load + noise * rng.normal(size=(n, g)) + np.linspace(1, 3, g)


def run(seed=7):
    rng = np.random.default_rng(seed)
    t = modules(rng)
    rep = modules(rng)
    preds = {"replicate": rep, "column_shuffled_truth": column_shuffle(t, rng),
             "column_shuffled_replicate": column_shuffle(rep, rng),
             "weaker_modules_noise_1.2": modules(rng, noise=1.2)}
    res = {k: {"marginal_w1": round(marginal_w1(p, t), 4), "corr_distance": round(corr_distance(p, t), 4),
               "mmd2_median": round(mmd2_median(p, t), 5)} for k, p in preds.items()}
    return {"item": "035-gene-covariation-distance", "seed": seed, "cells": int(len(t)), "genes": int(t.shape[1]),
            "results": res,
            "note": "MMD here is an illustrative reimplementation; check veckit for the official definition"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
