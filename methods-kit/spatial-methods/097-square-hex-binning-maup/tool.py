#!/usr/bin/env python3
"""Compare square and hexagonal aggregation of tissue measurements."""

import argparse
import json

import numpy as np


def grid_ids(points, spacing, shape, origin=(0., 0.)):
    """Map 2D coordinates to square or pointy-top hexagonal lattice indices."""
    points = np.asarray(points, dtype=float)
    if spacing <= 0:
        raise ValueError("spacing must be positive")
    x, y = ((points - origin) / spacing).T
    if shape == "square":
        return np.floor(np.column_stack((x, y))).astype(int)
    if shape != "hex":
        raise ValueError("shape must be square or hex")

    # A pointy-top hex of area spacing**2 has this circumradius in scaled units.
    radius = np.sqrt(2 / (3 * np.sqrt(3)))
    q = (np.sqrt(3) / 3 * x - y / 3) / radius
    r = (2 * y / 3) / radius
    cube = np.column_stack((q, r, -q - r))
    rounded = np.rint(cube).astype(int)
    worst = np.argmax(np.abs(rounded - cube), axis=1)
    rows = np.arange(len(points))
    rounded[rows, worst] -= rounded.sum(axis=1)
    return rounded[:, :2]


def bin_means(values, ids):
    """Return sorted occupied bin IDs, sample counts and arithmetic means."""
    unique, group, counts = np.unique(ids, axis=0, return_inverse=True, return_counts=True)
    sums = np.bincount(group.ravel(), weights=values)
    return unique, counts, sums / counts


def spatial_variability(points, values, width, shape, origin):
    """Weighted between-bin standard deviation, retaining the global mean."""
    _, counts, means = bin_means(values, grid_ids(points, width, shape, origin))
    overall = np.average(means, weights=counts)
    return len(counts), float(np.sqrt(np.average((means - overall) ** 2, weights=counts))), float(overall)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    xy = rng.uniform(0, 1, (2400, 2))
    signal = np.sin(7 * np.pi * xy[:, 0] + 3 * np.pi * xy[:, 1])
    values = signal + rng.normal(0, 0.28, len(signal))
    results = []
    for width in (0.09, 0.24):
        for shape in ("square", "hex"):
            for phase in (0., 0.45):
                n, sd, mu = spatial_variability(xy, values, width, shape, (width * phase, width * phase))
                results.append({"spacing": width, "shape": shape, "origin_fraction": phase,
                                "occupied_bins": n, "between_bin_sd": round(sd, 4),
                                "global_weighted_mean": round(mu, 4)})
    return {"item": "097-square-hex-binning-maup", "seed": seed, "binning_comparisons": results}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
