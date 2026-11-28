#!/usr/bin/env python3
"""Estimate a three-dimensional cell density with leave-one-out bandwidth selection."""

import argparse
import json

import numpy as np


def _sqdist(points, reference):
    return np.sum((points[:, None] - reference[None, :]) ** 2, axis=-1)


def _log_density(distance2, bandwidth, count):
    if bandwidth <= 0:
        raise ValueError("bandwidth must be positive")
    log_kernel = -distance2 / (2 * bandwidth ** 2)
    top = log_kernel.max(axis=1, keepdims=True)
    normalizer = np.log(count) + 3 * np.log(bandwidth * np.sqrt(2 * np.pi))
    return top.ravel() + np.log(np.exp(log_kernel - top).sum(axis=1)) - normalizer


def density(cells, query, bandwidth):
    """Return isotropic Gaussian KDE at 3D query locations, in inverse volume."""
    cells, query = np.asarray(cells, dtype=float), np.asarray(query, dtype=float)
    return np.exp(_log_density(_sqdist(query, cells), bandwidth, len(cells)))


def select_bandwidth(cells, candidates):
    """Choose bandwidth by leave-one-cell-out predictive log likelihood."""
    cells = np.asarray(cells, dtype=float)
    if len(cells) < 2:
        raise ValueError("bandwidth selection needs at least two cells")
    candidates = np.asarray(candidates, dtype=float)
    distance2 = _sqdist(cells, cells)
    np.fill_diagonal(distance2, np.inf)
    objectives = np.array([_log_density(distance2, h, len(cells) - 1).mean() for h in candidates])
    return float(candidates[objectives.argmax()]), objectives


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    centers = np.array([[-0.75, 0, 0], [0.75, 0, 0]])
    cells = centers[rng.integers(0, 2, 220)] + rng.normal(0, 0.24, (220, 3))
    candidates = np.geomspace(0.07, 1.1, 11)
    bandwidth, objectives = select_bandwidth(cells, candidates)
    probe = np.vstack((centers[0], [0., 0., 0.], centers[1]))
    return {"item": "098-kde-3d-density-bandwidth", "seed": seed,
            "bandwidth_candidates": np.round(candidates, 4).tolist(),
            "loo_mean_log_density": np.round(objectives, 4).tolist(),
            "selected_bandwidth": round(bandwidth, 4),
            "density_left_midpoint_right": np.round(density(cells, probe, bandwidth), 4).tolist()}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
