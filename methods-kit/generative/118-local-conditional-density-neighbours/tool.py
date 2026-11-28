"""Methods Kit 118. Conditional density by nearest neighbours in condition space."""

import argparse
import json

import numpy as np


def neighbour_outcomes(conditions, y, query, k):
    conditions = np.asarray(conditions, float)
    y, query = np.asarray(y, float), np.asarray(query, float)
    if conditions.ndim != 2 or y.shape != (len(conditions),) or query.shape != conditions.shape[1:]:
        raise ValueError("expected a condition matrix and matching outcomes and query")
    if not 1 <= k <= len(y):
        raise ValueError("k must lie between one and the number of rows")
    distance = np.sum((conditions - query)**2, axis=1)
    return y[np.argsort(distance, kind="stable")[:k]]


def density(grid, outcomes, bandwidth):
    if bandwidth <= 0:
        raise ValueError("bandwidth must be positive")
    z = (np.asarray(grid)[:, None] - np.asarray(outcomes)) / bandwidth
    return np.exp(-z**2 / 2).mean(axis=1) / (np.sqrt(2 * np.pi) * bandwidth)


def sample(outcomes, bandwidth, n, rng):
    if bandwidth <= 0:
        raise ValueError("bandwidth must be positive")
    return rng.choice(outcomes, n) + rng.normal(0, bandwidth, n)


def run_demo(seed):
    rng = np.random.default_rng(seed)
    conditions = rng.uniform(-1, 1, (600, 1))
    y = 2 * conditions[:, 0] + rng.choice([-0.6, 0.6], 600) + rng.normal(0, 0.15, 600)
    result = {}
    for query in (-0.7, 0, 0.7):
        neighbours = neighbour_outcomes(conditions, y, [query], 55)
        draws = sample(neighbours, 0.2, 2000, rng)
        result[str(query)] = {"mean": round(float(neighbours.mean()), 3),
                              "central_90_percent": np.quantile(draws, [0.05, 0.95]).round(3).tolist()}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
