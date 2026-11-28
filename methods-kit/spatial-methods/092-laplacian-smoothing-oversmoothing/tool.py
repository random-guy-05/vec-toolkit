#!/usr/bin/env python3
"""Smooth tissue expression with a graph Laplacian and measure boundary loss."""

import argparse
import json

import numpy as np


def laplacian(n, edges, weights=None):
    """Return the unnormalised Laplacian of a weighted undirected graph."""
    edges = np.asarray(edges, dtype=int).reshape(-1, 2)
    adjacency = np.zeros((n, n))
    weights = np.ones(len(edges)) if weights is None else np.asarray(weights, dtype=float)
    if np.any(weights < 0):
        raise ValueError("edge weights must be nonnegative")
    left, right = edges.T
    np.add.at(adjacency, (left, right), weights)
    np.add.at(adjacency, (right, left), weights)
    return np.diag(adjacency.sum(axis=1)) - adjacency


def smooth(values, graph_laplacian, strength):
    """Minimise squared data error plus strength times graph roughness."""
    if strength < 0:
        raise ValueError("strength must be nonnegative")
    return np.linalg.solve(np.eye(len(graph_laplacian)) + strength * graph_laplacian, values)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    side = 15
    ids = np.arange(side * side).reshape(side, side)
    left = np.column_stack((ids[:, :-1].ravel(), ids[:, 1:].ravel()))
    above = np.column_stack((ids[:-1, :].ravel(), ids[1:, :].ravel()))
    edges = np.vstack((left, above))
    graph = laplacian(ids.size, edges)
    truth = np.tile(np.arange(side) >= side // 2, side).astype(float)
    measured = truth + rng.normal(0, 0.37, truth.size)
    boundary = left.reshape(side, side - 1, 2)[:, side // 2 - 1, :]
    results = {}
    for strength in (0., 0.3, 1., 5., 50.):
        v = smooth(measured, graph, strength)
        results[str(strength)] = {
            "mse": round(float(np.mean((v - truth) ** 2)), 4),
            "mean_boundary_contrast": round(float(np.mean(v[boundary[:, 1]] - v[boundary[:, 0]])), 4),
            "mean_squared_edge_difference": round(float(v @ graph @ v / len(edges)), 4),
        }
    return {"item": "092-laplacian-smoothing-oversmoothing", "seed": seed,
            "truth_boundary_contrast": 1.0, "results_by_strength": results}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
