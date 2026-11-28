"""Methods Kit 156. The PC algorithm skeleton with partial-correlation tests."""

import argparse
import json

import numpy as np


from itertools import combinations
from math import atanh, erfc, sqrt


def independence_pvalue(samples, a, b, conditioned):
    n = len(samples)
    dof = n - len(conditioned) - 3
    if dof <= 0:
        raise ValueError("not enough rows for the conditioning set")
    design = np.column_stack((np.ones(n), samples[:, conditioned]))
    pair = samples[:, [a, b]]
    error = pair - design @ np.linalg.lstsq(design, pair, rcond=None)[0]
    norm = np.linalg.norm(error, axis=0)
    if np.any(norm <= 1e-12):
        raise ValueError("partial correlation is undefined for deterministic residuals")
    corr = float(error[:, 0] @ error[:, 1] / np.prod(norm))
    return erfc(abs(atanh(np.clip(corr, -1 + 1e-12, 1 - 1e-12))) * sqrt(dof / 2))


def skeleton(samples, alpha=0.01, depth=2):
    samples = np.asarray(samples, float)
    if samples.ndim != 2 or not 0 < alpha < 1 or depth < 0:
        raise ValueError("expected a matrix, alpha in (0, 1), and nonnegative depth")
    count = samples.shape[1]
    edges = ~np.eye(count, dtype=bool)
    separators = {}
    for size in range(min(depth, count - 2) + 1):
        before = edges.copy()
        for a, b in zip(*np.where(np.triu(before, 1))):
            left = tuple(j for j in np.flatnonzero(before[a]) if j != b)
            right = tuple(j for j in np.flatnonzero(before[b]) if j != a)
            subsets = sorted(set(combinations(left, size)) | set(combinations(right, size)))
            for condition in subsets:
                if independence_pvalue(samples, a, b, condition) > alpha:
                    edges[a, b] = edges[b, a] = False
                    separators[(a, b)] = condition
                    break
    return edges, separators


def simulate(seed, collider=False):
    rng = np.random.default_rng(seed)
    x, y, z = rng.normal(size=(3, 1000))
    if collider:
        return np.column_stack((x, x + z + y / 2, z))
    middle = x + y / 2
    return np.column_stack((x, middle, middle + z / 2))


def run_demo(seed):
    data = simulate(seed)
    graph, removed = skeleton(data)
    return {"adjacency": graph.astype(int).tolist(),
            "separating_sets": {f"{a}-{b}": [int(i) for i in c] for (a, b), c in removed.items()}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
