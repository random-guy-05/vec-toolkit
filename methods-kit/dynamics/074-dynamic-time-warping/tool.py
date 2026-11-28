"""Aligning two trajectories with dynamic time warping."""

import argparse
import json

import numpy as np

def dtw(first, second, window=None):
    """Find a minimum squared-distance monotone alignment and its matching path."""
    a = np.asarray(first, dtype=float)
    b = np.asarray(second, dtype=float)
    if a.ndim == 1:
        a = a[:, None]
    if b.ndim == 1:
        b = b[:, None]
    if a.ndim != 2 or b.ndim != 2 or a.shape[1] != b.shape[1] or not len(a) or not len(b):
        raise ValueError("use two nonempty known-order trajectories with common feature dimensions")
    n, m = len(a), len(b)
    if window is None:
        window = max(n, m)
    if window < abs(n - m):
        raise ValueError("the window cannot reach the final point")
    accumulated = np.full((n + 1, m + 1), np.inf)
    steps = np.zeros((n, m), dtype=np.int8)
    accumulated[0, 0] = 0
    offsets = ((1, 1), (1, 0), (0, 1))
    for i in range(1, n + 1):
        for j in range(max(1, i - window), min(m, i + window) + 1):
            prior = [accumulated[i - di, j - dj] for di, dj in offsets]
            move = np.argmin(prior)
            steps[i - 1, j - 1] = move
            accumulated[i, j] = np.sum((a[i - 1] - b[j - 1]) ** 2) + prior[move]
    path = []
    i, j = n, m
    while i and j:
        path.append((i - 1, j - 1))
        di, dj = offsets[steps[i - 1, j - 1]]
        i, j = i - di, j - dj
    return float(accumulated[n, m]), np.asarray(path[::-1])


def run_demo(seed):
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 1, 80)
    before = np.column_stack([t, np.sin(2 * np.pi * t)])
    after = np.column_stack([t ** 1.8, np.sin(2 * np.pi * t ** 1.8)])
    after += rng.normal(0, 0.04, after.shape)
    cost, path = dtw(before, after, window=30)
    return {"seed": seed, "mean_squared_cost_unaligned": round(float(np.mean(np.sum((before - after) ** 2, axis=1))), 4),
            "mean_squared_cost_warped": round(cost / len(path), 4),
            "path_length": len(path), "largest_index_displacement": int(np.abs(np.diff(path, axis=1)).max())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
