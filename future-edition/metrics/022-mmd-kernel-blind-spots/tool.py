#!/usr/bin/env python3
"""Toolkit 022: which differences an MMD kernel can and cannot see.

Illustrative reimplementation; check veckit for the official definition.
Linear-kernel MMD^2 is exactly the squared mean difference. A degree-2
polynomial kernel sees means and covariances only. A Gaussian kernel is
characteristic and sees any distribution difference given enough cells.
"""
import argparse
import json

import numpy as np


def sqdist(a, b):
    d = (a * a).sum(1)[:, None] + (b * b).sum(1)[None, :] - 2.0 * a @ b.T
    return np.maximum(d, 0.0)


def k_linear(a, b):
    return a @ b.T


def k_poly2(a, b, c=1.0):
    return (a @ b.T + c) ** 2


def k_gauss(a, b, sigma):
    return np.exp(-sqdist(a, b) / (2.0 * sigma * sigma))


def mmd2_v(x, y, kernel):
    """Biased (V-statistic) MMD^2: mean Kxx + mean Kyy - 2 mean Kxy (always >= 0)."""
    return float(kernel(x, x).mean() + kernel(y, y).mean() - 2.0 * kernel(x, y).mean())


def match_moments(src, ref):
    """Affinely transform src so its empirical mean and covariance equal those of ref."""
    def chol(s):
        return np.linalg.cholesky(np.cov(s, rowvar=False, bias=True))
    z = (src - src.mean(0)) @ np.linalg.inv(chol(src)).T
    return z @ chol(ref).T + ref.mean(0)


def scenarios(rng, n=500, d=8):
    truth = rng.normal(size=(n, d))
    mean_shift = rng.normal(size=(n, d)) + 0.25
    var_change = rng.normal(size=(n, d))
    var_change[:, :3] *= 1.6
    var_change = var_change - var_change.mean(0) + truth.mean(0)  # same empirical mean
    bim = rng.normal(size=(n, d))
    for j in (0, 1, 2):  # three genes become bimodal with unit variance
        bim[:, j] = np.where(rng.random(n) < 0.5, -0.98, 0.98) + 0.2 * rng.normal(size=n)
    shape_only = match_moments(bim, truth)  # same mean and covariance as truth
    return truth, {"mean_shift": mean_shift, "variance_change": var_change,
                   "shape_only_bimodal": shape_only}


def run(seed=7, n_null=20):
    rng = np.random.default_rng(seed)
    truth, preds = scenarios(rng)
    iu = np.triu_indices(len(truth), 1)
    sigma = float(np.median(np.sqrt(sqdist(truth, truth))[iu]))
    kernels = {"linear": k_linear, "poly2": k_poly2,
               "gaussian_median": lambda a, b: k_gauss(a, b, sigma),
               "gaussian_quarter_median": lambda a, b: k_gauss(a, b, 0.25 * sigma)}
    null = {k: [] for k in kernels}
    for _ in range(n_null):
        # null replicate: Gaussian cells with exactly the truth's empirical mean and
        # covariance, so the threshold measures only differences beyond 2nd moments
        rep = match_moments(rng.normal(size=truth.shape), truth)
        for k, f in kernels.items():
            null[k].append(mmd2_v(rep, truth, f))
    thr = {k: max(float(np.mean(v) + 4 * np.std(v)), 1e-9) for k, v in null.items()}
    table = {}
    for name, p in preds.items():
        row = {}
        for k, f in kernels.items():
            v = mmd2_v(p, truth, f)
            row[k] = {"mmd2": round(v, 6), "detected": bool(v > thr[k])}
        table[name] = row
    dm = preds["mean_shift"].mean(0) - truth.mean(0)
    return {
        "item": "022-mmd-kernel-blind-spots",
        "seed": seed,
        "gaussian_median_sigma": round(sigma, 4),
        "null_threshold_mean_plus_4sd_moment_matched": {k: round(v, 6) for k, v in thr.items()},
        "results": table,
        "linear_equals_sq_mean_diff": {"linear_mmd2": round(mmd2_v(preds["mean_shift"], truth, k_linear), 8),
                                       "sq_mean_diff": round(float(dm @ dm), 8)},
        "note": "illustrative reimplementation; check veckit for the official definition",
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
