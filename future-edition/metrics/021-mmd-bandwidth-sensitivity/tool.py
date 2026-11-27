#!/usr/bin/env python3
"""Toolkit 021: MMD bandwidth sensitivity (Gaussian kernel, median heuristic).

Illustrative reimplementation; check veckit for the official definition.
Shows that the ranking of two imperfect predictions by unbiased Gaussian MMD^2
depends on the bandwidth, and that a pooled median heuristic gives each
submission its own bandwidth.
"""
import argparse
import json

import numpy as np


def sqdist(a, b):
    """Squared Euclidean distances between rows of a and rows of b."""
    d = (a * a).sum(1)[:, None] + (b * b).sum(1)[None, :] - 2.0 * a @ b.T
    return np.maximum(d, 0.0)


def mmd2_unbiased(x, y, sigma):
    """Unbiased MMD^2 with k(a,b) = exp(-|a-b|^2 / (2 sigma^2))."""
    g = 1.0 / (2.0 * sigma * sigma)
    kxx = np.exp(-g * sqdist(x, x))
    kyy = np.exp(-g * sqdist(y, y))
    kxy = np.exp(-g * sqdist(x, y))
    n, m = len(x), len(y)
    sxx = (kxx.sum() - np.trace(kxx)) / (n * (n - 1))
    syy = (kyy.sum() - np.trace(kyy)) / (m * (m - 1))
    return float(sxx + syy - 2.0 * kxy.mean())


def median_heuristic(z):
    """Median pairwise Euclidean distance over all distinct pairs of z."""
    d = np.sqrt(sqdist(z, z))
    iu = np.triu_indices(len(z), 1)
    return float(np.median(d[iu]))


def large_sigma_limit(x, y):
    """Limit of sigma^2 * unbiased MMD^2 as sigma -> infinity.

    Equals |mean_x - mean_y|^2 plus a small finite-sample term
    (biased minus unbiased total variance of each sample).
    """
    dm = x.mean(0) - y.mean(0)
    corr = 0.0
    for s in (x, y):
        corr += s.var(0, ddof=0).sum() - s.var(0, ddof=1).sum()
    return float(dm @ dm + corr)


def make_data(rng, n=400, g=20, sep=10.0):
    """Truth: 50/50 two-cluster mixture. A: fine-scale error (within-cluster sd x1.35).
    B: coarse error (70/30 proportions)."""
    u = rng.normal(size=g)
    u /= np.linalg.norm(u)
    centers = np.stack([np.zeros(g), sep * u])

    def draw(p1, sd):
        lab = (rng.random(n) < p1).astype(int)
        return centers[lab] + sd * rng.normal(size=(n, g))

    return {"truth": draw(0.5, 1.0), "replicate": draw(0.5, 1.0),
            "A_fine_error": draw(0.5, 1.35), "B_coarse_error": draw(0.7, 1.0)}


def run(seed=7):
    rng = np.random.default_rng(seed)
    d = make_data(rng)
    t = d["truth"]
    med = median_heuristic(t)
    mults = [0.2, 0.3, 0.5, 1.0, 2.0, 4.0, 16.0]
    rows = []
    for m in mults:
        s = m * med
        a = mmd2_unbiased(d["A_fine_error"], t, s)
        b = mmd2_unbiased(d["B_coarse_error"], t, s)
        r = mmd2_unbiased(d["replicate"], t, s)
        rows.append({"sigma_over_median": m, "mmd2_A": round(a, 6), "mmd2_B": round(b, 6),
                     "mmd2_replicate": round(r, 6), "worse": "A" if a > b else "B"})
    worse = [r["worse"] for r in rows]
    flips = [mults[i] for i in range(1, len(mults)) if worse[i] != worse[i - 1]]
    big = 1e3 * med
    lim = {k: {"sigma2_times_mmd2": round(big ** 2 * mmd2_unbiased(d[k], t, big), 4),
               "closed_form_limit": round(large_sigma_limit(d[k], t), 4)}
           for k in ("A_fine_error", "B_coarse_error")}
    pooled = {k: round(median_heuristic(np.vstack([d[k], t])), 4)
              for k in ("replicate", "A_fine_error", "B_coarse_error")}
    return {
        "item": "021-mmd-bandwidth-sensitivity",
        "seed": seed,
        "median_heuristic_truth_only": round(med, 4),
        "sweep": rows,
        "ranking_flips_at_sigma_over_median": flips,
        "large_sigma_check": lim,
        "pooled_median_bandwidth_per_submission": pooled,
        "note": "illustrative reimplementation; check veckit for the official definition",
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
