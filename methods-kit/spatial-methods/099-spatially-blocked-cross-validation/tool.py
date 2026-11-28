#!/usr/bin/env python3
"""Compare random and spatially blocked validation for a tissue regression."""

import argparse
import json

import numpy as np


def block_folds(coords, n_folds, axis=0):
    """Assign points to equal-width contiguous slabs along a coordinate axis."""
    column = np.asarray(coords, dtype=float)[:, axis]
    extent = np.ptp(column)
    if n_folds < 2 or extent == 0:
        raise ValueError("blocking needs multiple folds and a nonconstant axis")
    return np.minimum((n_folds * (column - column.min()) / extent).astype(int), n_folds - 1)


def _distances_squared(a, b):
    return np.sum((a[:, None] - b[None, :]) ** 2, axis=-1)


def blocked_splits(coords, folds, buffer=0.):
    """Yield spatial train/test indices after removing train points in a buffer."""
    coords, folds = np.asarray(coords, dtype=float), np.asarray(folds)
    if buffer < 0:
        raise ValueError("buffer must be nonnegative")
    for fold in np.unique(folds):
        test = np.flatnonzero(folds == fold)
        train = np.flatnonzero(folds != fold)
        if buffer:
            train = train[np.all(_distances_squared(coords[train], coords[test]) > buffer ** 2, axis=1)]
        if len(train) == 0:
            raise ValueError("a fold has no usable training points")
        yield train, test


def knn_predict(train_coords, y, query, k=5):
    if not 1 <= k <= len(train_coords):
        raise ValueError("k must fit the training set")
    distances = _distances_squared(query, train_coords)
    nearest = np.argsort(distances, axis=1, kind="stable")[:, :k]
    return y[nearest].mean(axis=1)


def evaluate(coords, y, folds, buffer=0.):
    """Estimate held-out error and nearest training distance across cells."""
    prediction = np.empty(len(y))
    gap = np.empty(len(y))
    for train, test in blocked_splits(coords, folds, buffer):
        prediction[test] = knn_predict(coords[train], y[train], coords[test])
        gap[test] = np.sqrt(_distances_squared(coords[test], coords[train]).min(axis=1))
    return {"rmse": round(float(np.sqrt(np.mean((y - prediction) ** 2))), 4),
            "median_nearest_training_distance": round(float(np.median(gap)), 4)}


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    coords = rng.uniform(0, 1, (650, 2))
    field = np.sin(7 * np.pi * coords[:, 0]) + 0.35 * np.cos(5 * np.pi * coords[:, 1])
    expression = field + rng.normal(0, 0.12, len(field))
    n_folds = 5
    random = rng.permutation(len(coords)) % n_folds
    blocks = block_folds(coords, n_folds)
    return {"item": "099-spatially-blocked-cross-validation", "seed": seed, "n_folds": n_folds,
            "random": evaluate(coords, expression, random),
            "spatial_block": evaluate(coords, expression, blocks),
            "buffered_spatial_block": evaluate(coords, expression, blocks, buffer=0.075)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
