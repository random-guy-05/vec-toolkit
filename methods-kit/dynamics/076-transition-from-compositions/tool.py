"""Estimating state transitions from compositions over time."""

import argparse
import json

import numpy as np

def project_simplex(row):
    """Euclidean projection onto the set of nonnegative unit-sum vectors."""
    ranked = np.sort(row)[::-1]
    shifts = (np.cumsum(ranked) - 1) / np.arange(1, len(row) + 1)
    offset = shifts[np.nonzero(ranked > shifts)[0][-1]]
    return np.maximum(row - offset, 0)


def estimate_transition(compositions, max_iter=4000, tolerance=1e-11):
    """Fit one row-stochastic transition matrix to adjacent composition rows."""
    if max_iter < 1 or tolerance <= 0:
        raise ValueError("require a positive iteration limit and tolerance")
    observations = np.asarray(compositions, dtype=float)
    if observations.ndim != 2 or len(observations) < 2 or observations.shape[1] < 2:
        raise ValueError("supply at least two time points and two states")
    if np.any(observations < 0) or not np.allclose(observations.sum(axis=1), 1):
        raise ValueError("each row must be a nonnegative composition summing to one")
    x, y = observations[:-1], observations[1:]
    size = x.shape[1]
    transition = np.full((size, size), 1 / size)
    step = 1 / np.linalg.norm(x, ord=2) ** 2
    for _ in range(max_iter):
        proposal = transition - step * (x.T @ (x @ transition - y))
        updated = np.stack([project_simplex(row) for row in proposal])
        if np.linalg.norm(updated - transition) <= tolerance:
            break
        transition = updated
    return updated, int(np.linalg.matrix_rank(x)), float(np.linalg.norm(x @ updated - y))


def run_demo(seed):
    rng = np.random.default_rng(seed)
    transition = np.array([[0.7, 0.24, 0.06], [0.02, 0.79, 0.19], [0.03, 0.07, 0.90]])
    points = [np.array([0.95, 0.04, 0.01])]
    for _ in range(15):
        points.append(points[-1] @ transition)
    estimated, rank, residual = estimate_transition(points, max_iter=15000)
    observed = np.array([rng.multinomial(2000, p) / 2000 for p in points])
    noisy, _, _ = estimate_transition(observed)
    _, stationary_rank, _ = estimate_transition(np.full((8, 3), 1 / 3))
    return {"seed": seed, "true_transition": transition.tolist(),
            "estimated_transition_exact": estimated.round(3).tolist(),
            "residual_exact": round(residual, 5), "rank": rank,
            "estimated_transition_sampling_noise": noisy.round(3).tolist(), "rank_constant_series": stationary_rank}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
