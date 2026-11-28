"""Metacell averages and the bias–variance trade-off."""

import argparse
import json

import numpy as np

def aggregate(expression, labels):
    """Return the mean feature vector of each group, group codes, and sizes."""
    expression = np.asarray(expression, dtype=float)
    groups, codes, counts = np.unique(labels, return_inverse=True, return_counts=True)
    sums = np.zeros((len(groups), expression.shape[1]))
    np.add.at(sums, codes, expression)
    return sums / counts[:, None], codes, counts


def local_groups(coordinate, size):
    """Group contiguous cells along a fixed, externally obtained coordinate."""
    if size < 1:
        raise ValueError("group size must be positive")
    order = np.argsort(coordinate, kind="stable")
    labels = np.empty(len(order), dtype=int)
    labels[order] = np.arange(len(order)) // size
    return labels


def run_demo(seed):
    rng = np.random.default_rng(seed)
    t = np.sort(rng.random(240))
    mean = np.column_stack([np.sin(2 * np.pi * t), t > 0.8])
    observations = mean + rng.normal(0, 0.65, mean.shape)
    results = {}
    for size in (1, 5, 20, 60):
        estimates, codes, counts = aggregate(observations, local_groups(t, size))
        oracle, _, _ = aggregate(mean, local_groups(t, size))
        results[size] = {
            "groups": len(counts),
            "noise_mse": round(float(np.mean((estimates[codes] - oracle[codes]) ** 2)), 4),
            "within_group_signal_mse": round(float(np.mean((oracle[codes] - mean) ** 2)), 4),
        }
    return {"seed": seed, "by_group_size": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
