#!/usr/bin/env python3
"""Measure categorical assortativity on a spatial neighbor graph."""

import argparse
import json

import numpy as np


def mixing_matrix(labels, edges):
    """Return sorted classes and their symmetric edge-end fractions."""
    labels, edges = np.asarray(labels), np.asarray(edges, dtype=int).reshape(-1, 2)
    classes, code = np.unique(labels, return_inverse=True)
    if not len(edges) or np.any(edges[:, 0] == edges[:, 1]):
        raise ValueError("provide one or more edges between distinct nodes")
    mixing = np.zeros((len(classes), len(classes)))
    a, b = code[edges].T
    np.add.at(mixing, (a, b), 1.)
    np.add.at(mixing, (b, a), 1.)
    return classes, mixing / mixing.sum()


def assortativity(mixing):
    """Compute Newman's degree-marginal-normalised categorical coefficient."""
    expected = float(mixing.sum(axis=1) @ mixing.sum(axis=0))
    if np.isclose(expected, 1.):
        raise ValueError("assortativity requires at least two types on edge ends")
    return (float(np.trace(mixing)) - expected) / (1 - expected)


def permutation_test(labels, edges, repeats, rng):
    """Test positive assortativity under shuffles within fixed degree strata."""
    labels = np.asarray(labels)
    obs = assortativity(mixing_matrix(labels, edges)[1])
    degree = np.bincount(np.asarray(edges).ravel(), minlength=len(labels))
    groups = [np.flatnonzero(degree == k) for k in np.unique(degree)]
    null = np.empty(repeats)
    for i in range(repeats):
        shuffled = labels.copy()
        for group in groups:
            shuffled[group] = rng.permutation(labels[group])
        null[i] = assortativity(mixing_matrix(shuffled, edges)[1])
    p = (1 + np.count_nonzero(null >= obs - 1e-12)) / (1 + repeats)
    return obs, null, p


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    side = 18
    ids = np.arange(side ** 2).reshape(side, side)
    edges = np.vstack((np.column_stack((ids[:, :-1].ravel(), ids[:, 1:].ravel())),
                       np.column_stack((ids[:-1, :].ravel(), ids[1:, :].ravel()))))
    regional = np.tile(np.repeat([0, 1], side // 2), side)
    indexed = np.indices((side, side)).sum(axis=0).ravel()
    patterns = {"regional": regional, "mixed": rng.permutation(regional), "checkerboard": indexed % 2}
    results = {}
    for name, y in patterns.items():
        r, null, p = permutation_test(y, edges, 199, rng)
        results[name] = {"assortativity": round(r, 4), "permutation_p_for_positive_assortativity": round(p, 4),
                         "permutation_mean": round(float(null.mean()), 4)}
    return {"item": "100-cell-type-assortativity", "seed": seed, "patterns": results}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
