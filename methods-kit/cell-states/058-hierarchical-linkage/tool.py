"""Hierarchical clustering by linkage and tree cuts."""

import argparse
import json

import numpy as np

def linkage(features, method):
    """Return (left, right, merge distance, merged size) rows for Euclidean data."""
    if method not in {"single", "complete", "average"}:
        raise ValueError("method must be single, complete, or average")
    x = np.asarray(features, dtype=float)
    n = len(x)
    distance = np.full((2 * n - 1, 2 * n - 1), np.inf)
    distance[:n, :n] = np.linalg.norm(x[:, None] - x[None, :], axis=2)
    np.fill_diagonal(distance, np.inf)
    counts = np.ones(2 * n - 1, dtype=int)
    nodes = list(range(n))
    merges = []
    for new in range(n, 2 * n - 1):
        grid = distance[np.ix_(nodes, nodes)]
        i, j = np.unravel_index(np.argmin(grid), grid.shape)
        a, b = nodes[i], nodes[j]
        counts[new] = counts[a] + counts[b]
        merges.append((a, b, distance[a, b], counts[new]))
        nodes = [node for node in nodes if node != a and node != b]
        left, right = distance[a, nodes], distance[b, nodes]
        if method == "single":
            merged = np.minimum(left, right)
        elif method == "complete":
            merged = np.maximum(left, right)
        else:
            merged = (counts[a] * left + counts[b] * right) / counts[new]
        distance[new, nodes] = distance[nodes, new] = merged
        nodes.append(new)
    return np.asarray(merges, dtype=float).reshape(-1, 4)


def cut(merges, n_clusters):
    """Cut after the first n - n_clusters merges."""
    n = len(merges) + 1
    if not 1 <= n_clusters <= n:
        raise ValueError("n_clusters must be between 1 and n")
    groups = {i: [i] for i in range(n)}
    for i, (left, right, _, _) in enumerate(merges[:n - n_clusters]):
        groups[n + i] = groups.pop(int(left)) + groups.pop(int(right))
    labels = np.empty(n, dtype=int)
    for code, group in enumerate(groups.values()):
        labels[group] = code
    return labels


def run_demo(seed):
    rng = np.random.default_rng(seed)
    x = np.r_[rng.normal(0, 0.08, 10), np.arange(0.4, 4.0, 0.4), rng.normal(4, 0.08, 10)]
    return {"seed": seed, "by_linkage": {
        name: {"two_cluster_sizes": sorted(np.bincount(cut(tree, 2)).tolist()),
               "final_height": round(float(tree[-1, 2]), 3)}
        for name in ("single", "complete", "average")
        for tree in [linkage(x[:, None], name)]
    }}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
