#!/usr/bin/env python3
"""Toolkit 023: energy distance versus Gaussian MMD.

Illustrative reimplementation; check veckit for the official definition.
Energy distance is MMD^2 with a distance-induced kernel. It has no bandwidth,
scales linearly with the data, and keeps growing for far-off predictions,
whereas a fixed-bandwidth Gaussian MMD saturates.
"""
import argparse
import json

import numpy as np


def pdist(a, b):
    d = (a * a).sum(1)[:, None] + (b * b).sum(1)[None, :] - 2.0 * a @ b.T
    return np.sqrt(np.maximum(d, 0.0))


def energy_distance(x, y, unbiased=False):
    """2 E|X-Y| - E|X-X'| - E|Y-Y'|. V-statistic by default; unbiased drops i=j pairs."""
    dxy = pdist(x, y).mean()
    dxx, dyy = pdist(x, x), pdist(y, y)
    if unbiased:
        n, m = len(x), len(y)
        exx, eyy = dxx.sum() / (n * (n - 1)), dyy.sum() / (m * (m - 1))
    else:
        exx, eyy = dxx.mean(), dyy.mean()
    return float(2 * dxy - exx - eyy)


def distance_kernel(z0):
    """k(a,b) = |a-z0| + |b-z0| - |a-b|, the kernel that turns MMD^2 into energy distance."""
    def k(a, b):
        da = np.linalg.norm(a - z0, axis=1)[:, None]
        db = np.linalg.norm(b - z0, axis=1)[None, :]
        return da + db - pdist(a, b)
    return k


def mmd2_v(x, y, kernel):
    return float(kernel(x, x).mean() + kernel(y, y).mean() - 2.0 * kernel(x, y).mean())


def gauss_mmd2_v(x, y, sigma):
    g = 1.0 / (2 * sigma * sigma)
    return mmd2_v(x, y, lambda a, b: np.exp(-g * pdist(a, b) ** 2))


def run(seed=7, n=300, d=10):
    rng = np.random.default_rng(seed)
    truth = rng.normal(size=(n, d))
    u = rng.normal(size=d)
    u /= np.linalg.norm(u)
    iu = np.triu_indices(n, 1)
    sigma = float(np.median(pdist(truth, truth)[iu]))
    base = rng.normal(size=(n, d))
    curve = []
    for s in [0.0, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0]:
        p = base + s * u
        curve.append({"shift": s, "energy": round(energy_distance(p, truth), 5),
                      "gauss_mmd2_fixed_sigma": round(gauss_mmd2_v(p, truth, sigma), 5)})
    z0 = rng.normal(size=d) * 3
    p = base + 0.5 * u
    ident = {"energy_V": round(energy_distance(p, truth), 10),
             "mmd2_V_distance_kernel": round(mmd2_v(p, truth, distance_kernel(z0)), 10)}
    c = 2.5
    homog = {"energy(cX,cY)/energy(X,Y)": round(energy_distance(c * p, c * truth) / energy_distance(p, truth), 8),
             "gauss_fixed_sigma_ratio": round(gauss_mmd2_v(c * p, c * truth, sigma) / gauss_mmd2_v(p, truth, sigma), 4),
             "c": c}
    return {
        "item": "023-energy-distance-vs-mmd",
        "seed": seed,
        "gaussian_sigma_fixed_from_truth": round(sigma, 4),
        "shift_curve": curve,
        "identity_energy_equals_distance_kernel_mmd2": ident,
        "homogeneity": homog,
        "far_increment": {"energy_32_minus_16": round(curve[-1]["energy"] - curve[-2]["energy"], 4),
                          "gauss_32_minus_16": round(curve[-1]["gauss_mmd2_fixed_sigma"] - curve[-2]["gauss_mmd2_fixed_sigma"], 6)},
        "note": "illustrative reimplementation; check veckit for the official definition",
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
