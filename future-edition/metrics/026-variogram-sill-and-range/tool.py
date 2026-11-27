#!/usr/bin/env python3
"""Toolkit 026: empirical variogram of spatial expression; sill versus range.

Illustrative reimplementation; check veckit for the official definition.
gamma(h) = 1/(2 N(h)) * sum over pairs at distance ~h of (z_i - z_j)^2.
A raw variogram difference mixes amplitude (sill) with spatial scale (range);
dividing by the sample variance separates them.
"""
import argparse
import json

import numpy as np


def semivariogram(xyz, z, edges):
    """Binned empirical semivariogram over all pairs i<j. Returns (gamma, counts)."""
    i, j = np.triu_indices(len(z), 1)
    d = np.linalg.norm(xyz[i] - xyz[j], axis=1)
    sv = 0.5 * (z[i] - z[j]) ** 2
    b = np.digitize(d, edges) - 1
    ok = (b >= 0) & (b < len(edges) - 1)
    cnt = np.bincount(b[ok], minlength=len(edges) - 1).astype(float)
    tot = np.bincount(b[ok], weights=sv[ok], minlength=len(edges) - 1)
    gamma = np.divide(tot, cnt, out=np.full_like(tot, np.nan), where=cnt > 0)
    return gamma, cnt


def gaussian_field(rng, xyz, length, n_feat=300):
    """Random-Fourier-feature field with covariance ~ exp(-d^2 / (2 length^2)), unit variance."""
    w = rng.normal(size=(3, n_feat)) / length
    b = rng.uniform(0, 2 * np.pi, n_feat)
    return np.sqrt(2.0 / n_feat) * np.cos(xyz @ w + b) @ rng.normal(size=n_feat)


def variogram_distance(gp, gt, counts):
    """Mean absolute difference over non-empty bins, each bin weighted equally.

    Count weighting would let the many long-distance pairs (where gamma is at
    the sill anyway) drown out the short-range bins that carry spatial structure.
    """
    ok = counts > 0
    return float(np.mean(np.abs(gp[ok] - gt[ok])))


def practical_range(centres, gamma_norm, level=0.95):
    """First bin centre where normalised gamma reaches `level` of the sill (=1); None if never."""
    hit = np.where(gamma_norm >= level)[0]
    return float(centres[hit[0]]) if len(hit) else None


def _r(v):
    return None if v is None else round(v, 3)


def sample(rng, n, length, nugget=0.2, amp=1.0):
    xyz = rng.random((n, 3))
    z = amp * (gaussian_field(rng, xyz, length) + np.sqrt(nugget) * rng.normal(size=n))
    return xyz, z


def run(seed=7, n=600):
    rng = np.random.default_rng(seed)
    edges = np.linspace(0, 0.6, 13)
    centres = 0.5 * (edges[1:] + edges[:-1])
    xt, zt = sample(rng, n, 0.2)
    gt, ct = semivariogram(xt, zt, edges)
    preds = {
        "replicate_same_process": sample(rng, n, 0.2),
        "amplitude_x1.5": (xt, 1.5 * zt),
        "shuffled_across_cells": (xt, rng.permutation(zt)),
        "longer_range_0.4": sample(rng, n, 0.4),
    }
    res = {}
    for k, (xp, zp) in preds.items():
        gp, _ = semivariogram(xp, zp, edges)
        res[k] = {
            "raw_distance": round(variogram_distance(gp, gt, ct), 4),
            "normalised_distance": round(variogram_distance(gp / zp.var(ddof=1), gt / zt.var(ddof=1), ct), 4),
            "practical_range": _r(practical_range(centres, gp / zp.var(ddof=1))),
        }
    _, all_e = semivariogram(xt, zt, np.array([0.0, 10.0]))  # one bin holding every pair
    g_all, _ = semivariogram(xt, zt, np.array([0.0, 10.0]))
    pooled = float(g_all[0])
    return {
        "item": "026-variogram-sill-and-range",
        "seed": seed,
        "truth": {"variance": round(float(zt.var(ddof=1)), 4),
                  "gamma_over_all_pairs": round(pooled, 4),
                  "practical_range": _r(practical_range(centres, gt / zt.var(ddof=1))),
                  "gamma_by_bin": [round(float(g), 4) for g in gt]},
        "bin_centres": [round(float(c), 3) for c in centres],
        "predictions": res,
        "note": "illustrative reimplementation; check veckit for the official definition",
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
