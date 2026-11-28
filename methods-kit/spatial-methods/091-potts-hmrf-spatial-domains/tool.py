#!/usr/bin/env python3
"""Segment synthetic spatial domains with a Gaussian Potts model."""

import argparse
import json

import numpy as np


def grid_edges(shape):
    """One undirected edge per horizontal or vertical adjacency."""
    ids = np.arange(np.prod(shape)).reshape(shape)
    horizontal = np.column_stack((ids[:, :-1].ravel(), ids[:, 1:].ravel()))
    vertical = np.column_stack((ids[:-1, :].ravel(), ids[1:, :].ravel()))
    return np.vstack((horizontal, vertical))


def potts_energy(cost, edges, labels, strength):
    """Evaluate the sum of unary costs and one penalty per unlike edge."""
    return float(cost[np.arange(len(cost)), labels].sum()
                 + strength * np.count_nonzero(labels[edges[:, 0]] != labels[edges[:, 1]]))


def smooth_labels(cost, edges, strength, max_sweeps=40):
    """Minimise the Potts energy locally by sequential coordinate updates."""
    cost = np.asarray(cost, dtype=float)
    if strength < 0:
        raise ValueError("strength must be nonnegative")
    neighbors = [[] for _ in cost]
    for left, right in edges:
        neighbors[left].append(right)
        neighbors[right].append(left)
    labels = cost.argmin(axis=1)
    history = [potts_energy(cost, edges, labels, strength)]
    for _ in range(max_sweeps):
        changes = 0
        for node, incident in enumerate(neighbors):
            same = np.bincount(labels[incident], minlength=cost.shape[1])
            local_cost = cost[node] + strength * (len(incident) - same)
            best = int(local_cost.argmin())
            if local_cost[best] < local_cost[labels[node]] - 1e-12:
                labels[node] = best
                changes += 1
        history.append(potts_energy(cost, edges, labels, strength))
        if not changes:
            break
    return labels, np.array(history)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    rows, cols = np.indices((21, 24))
    labels_true = (cols > 11 + 2 * np.sin(rows / 4)).ravel().astype(int)
    centers = np.array([-0.8, 0.8])
    observations = centers[labels_true] + rng.normal(0, 1, len(labels_true))
    cost = 0.5 * (observations[:, None] - centers[None, :]) ** 2
    edges = grid_edges(rows.shape)
    results = {}
    for strength in (0., 0.45, 1.0, 2.0):
        labels, energy = smooth_labels(cost, edges, strength)
        results[str(strength)] = {
            "accuracy": round(float(np.mean(labels == labels_true)), 4),
            "unlike_edges": int(np.count_nonzero(labels[edges[:, 0]] != labels[edges[:, 1]])),
            "energy_decrease": round(float(energy[0] - energy[-1]), 3),
        }
    return {"item": "091-potts-hmrf-spatial-domains", "seed": seed, "grid_shape": list(rows.shape),
            "results_by_strength": results}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
