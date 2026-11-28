"""Choosing the cluster count by the gap statistic."""

import argparse
import json

import numpy as np

def dispersion(x, k, rng, restarts=8):
    """Best within-cluster sum of squares across random initial centres."""
    best = np.inf
    for _ in range(restarts):
        centres = x[rng.choice(len(x), k, replace=False)].copy()
        for _ in range(100):
            distance = np.sum((x[:, None] - centres[None, :]) ** 2, axis=2)
            labels = distance.argmin(axis=1)
            updated = centres.copy()
            for j in range(k):
                members = x[labels == j]
                if len(members):
                    updated[j] = members.mean(axis=0)
            if np.allclose(updated, centres):
                break
            centres = updated
        best = min(best, np.min(np.sum((x[:, None] - centres[None, :]) ** 2, axis=2), axis=1).sum())
    return best


def gap_statistic(features, ks, rng, n_reference=16):
    """Use uniform reference data in a principal-axis-aligned bounding box."""
    x = np.asarray(features, dtype=float)
    _, _, axes = np.linalg.svd(x - x.mean(axis=0), full_matrices=False)
    x = (x - x.mean(axis=0)) @ axes.T
    ks = np.asarray(ks)
    if len(ks) == 0 or np.any(np.diff(ks) != 1) or ks[0] < 1 or ks[-1] >= len(x) or n_reference < 2:
        raise ValueError("provide consecutive valid cluster counts and at least two references")
    ref = [rng.uniform(x.min(axis=0), x.max(axis=0), x.shape) for _ in range(n_reference)]

    def log_w(points, k):
        return np.log(max(dispersion(points, k, rng), np.finfo(float).tiny))

    observed = np.array([log_w(x, k) for k in ks])
    null = np.array([[log_w(points, k) for k in ks] for points in ref])
    gap = null.mean(axis=0) - observed
    spread = null.std(axis=0, ddof=1) * np.sqrt(1 + 1 / n_reference)
    acceptable = np.flatnonzero(gap[:-1] >= gap[1:] - spread[1:])
    chosen = ks[acceptable[0]] if acceptable.size else ks[np.argmax(gap)]
    return gap, spread, int(chosen)


def run_demo(seed):
    rng = np.random.default_rng(seed)
    centers = np.array([[0, 0], [7, 0], [4, 7]])
    x = (centers[:, None] + rng.normal(0, 0.35, size=(3, 24, 2))).reshape(-1, 2)
    ks = list(range(1, 6))
    gap, spread, chosen = gap_statistic(x, ks, rng)
    return {"seed": seed, "k": ks, "gap": gap.round(3).tolist(),
            "reference_spread": spread.round(3).tolist(), "chosen_k": chosen}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
