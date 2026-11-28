#!/usr/bin/env python3
"""Find expression gradients with respect to a tissue boundary."""

import argparse
import json

import numpy as np


def distance_to_boundary(coordinates, polyline):
    """Compute Euclidean distance from each cell to its nearest line segment."""
    points = np.asarray(coordinates, dtype=float)
    vertices = np.asarray(polyline, dtype=float)
    start, step = vertices[:-1], np.diff(vertices, axis=0)
    offsets = points[:, None] - start
    lengths = np.sum(step ** 2, axis=1)
    if not len(lengths) or np.any(lengths == 0):
        raise ValueError("boundary needs at least one segment and no repeated consecutive points")
    position = np.clip(np.einsum("nsd,sd->ns", offsets, step) / lengths, 0., 1.)
    return np.linalg.norm(offsets - position[:, :, None] * step, axis=2).min(axis=1)


def boundary_trend(distances, expression, specimens, permutations, rng):
    """Estimate expression slope after removing each specimen's mean."""
    x = np.asarray(distances, dtype=float).copy()
    y = np.asarray(expression, dtype=float).copy()
    specimens = np.asarray(specimens)
    groups = [np.flatnonzero(specimens == group) for group in np.unique(specimens)]
    for rows in groups:
        x[rows] -= x[rows].mean()
        y[rows] -= y[rows].mean(axis=0)
    denominator = x @ x
    if denominator <= 0:
        raise ValueError("distance must vary within specimens")
    slope = x @ y / denominator
    more_extreme = np.zeros(y.shape[1], dtype=int)
    for _ in range(permutations):
        shuffled = x.copy()
        for rows in groups:
            shuffled[rows] = rng.permutation(x[rows])
        more_extreme += np.abs(shuffled @ y / denominator) >= np.abs(slope) - 1e-12
    return slope, (more_extreme + 1) / (permutations + 1)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    specimens = np.repeat(np.arange(6), 75)
    coords = rng.uniform(0, 1, (len(specimens), 2))
    coords[:, 0] *= (specimens + 2) / 5.
    boundary = [[0.15, 0.], [0.24, 0.5], [0.1, 1.]]
    distances = distance_to_boundary(coords, boundary)
    y = rng.normal(0, 0.18, (len(specimens), 3)) + specimens[:, None] * [0.35, 0.6, 0.25]
    y += distances[:, None] * [-1.2, 0.0, 1.8]
    slope, p = boundary_trend(distances, y, specimens, 199, rng)
    naive = np.linalg.lstsq(np.column_stack((np.ones(len(y)), distances)), y, rcond=None)[0][1]
    return {"item": "095-genes-vs-boundary-distance", "seed": seed,
            "planted_slopes": [-1.2, 0., 1.8], "unadjusted_slopes": np.round(naive, 3).tolist(),
            "specimen_adjusted_slopes": np.round(slope, 3).tolist(),
            "within_specimen_permutation_p": np.round(p, 4).tolist()}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
