"""Methods Kit 040 — Geometric sketching versus uniform subsampling for rare states."""
import argparse
import json

import numpy as np


def sketch(points, size, bins, rng):
    """Select without replacement by giving each occupied grid box one draw per round."""
    points = np.asarray(points, dtype=float)
    if points.ndim != 2 or not points.shape[1] or not np.isfinite(points).all():
        raise ValueError("provide a finite sample-by-feature matrix")
    if not 0 <= size <= len(points) or bins < 1:
        raise ValueError("the requested size must fit the data and at least one bin is required")
    if size == 0:
        return np.empty(0, dtype=int)
    shifted = points - points.min(axis=0)
    span = shifted.max(axis=0)
    unit = shifted / np.where(span > 0, span, 1)
    grid = np.minimum(np.floor(unit * bins).astype(int), bins - 1)
    buckets = {}
    for index, coordinate in enumerate(grid):
        buckets.setdefault(tuple(coordinate), []).append(index)
    pools = [rng.permutation(members).tolist() for members in buckets.values()]
    selected = []
    while len(selected) < size:
        for pool_index in rng.permutation(len(pools)):
            pool = pools[pool_index]
            selected.append(pool.pop())
            if len(selected) == size:
                break
        pools = [pool for pool in pools if pool]
    return np.asarray(selected)


def run_demo(seed):
    rng = np.random.default_rng(seed)
    common = rng.normal(0, 0.35, (500, 2))
    rarer = rng.normal([2, 0], 0.18, (35, 2))
    rarest = rng.normal([-2, 2], 0.10, (6, 2))
    points = np.concatenate((common, rarer, rarest))
    known = np.repeat([0, 1, 2], [len(common), len(rarer), len(rarest)])
    size = 40
    trials = 60

    def rare_state_hits(select):
        counts = [np.bincount(known[select()], minlength=3) for _ in range(trials)]
        return {"average_cells_per_state": np.mean(counts, axis=0).round(2).tolist(),
                "probability_of_including_rarest_state": round(float(np.mean(np.asarray(counts)[:, 2] > 0)), 3)}

    return {"seed": seed, "original_cells_per_state": [500, 35, 6], "sketch_size": size,
            "uniform": rare_state_hits(lambda: rng.choice(len(points), size, replace=False)),
            "geometric": rare_state_hits(lambda: sketch(points, size, 9, rng))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
