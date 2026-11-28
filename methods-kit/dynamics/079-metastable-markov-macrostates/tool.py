"""Metastable macrostates from a reversible cell-state chain."""

import argparse
import json

import numpy as np

def reversible_spectrum(weights):
    """Return reversible eigenvalues, right eigenvectors and stationary mass."""
    weights = np.asarray(weights, dtype=float)
    if weights.ndim != 2 or weights.shape[0] != weights.shape[1] or len(weights) < 2:
        raise ValueError("expected a square graph with at least two states")
    if np.any(weights < 0) or not np.allclose(weights, weights.T):
        raise ValueError("expected symmetric nonnegative weights")
    degree = weights.sum(axis=1)
    if np.any(degree == 0):
        raise ValueError("degrees must be positive")
    root = np.sqrt(degree)
    spectrum, symmetric_vectors = np.linalg.eigh(weights / root[:, None] / root[None, :])
    return spectrum[::-1], symmetric_vectors[:, ::-1] / root[:, None], degree / degree.sum()


def two_macrostates(weights):
    """Find a low-cut bipartition by sweeping the slowest nonconstant mode."""
    weights = np.asarray(weights, dtype=float)
    spectrum, vectors, stationary = reversible_spectrum(weights)
    order = np.argsort(vectors[:, 1], kind="stable")
    best = None
    smallest = np.inf
    for i in range(1, len(order)):
        in_group = np.zeros(len(order), dtype=bool)
        in_group[order[:i]] = True
        cut_flux = weights[np.ix_(in_group, ~in_group)].sum() / weights.sum()
        mass = stationary[in_group].sum()
        escape = cut_flux / min(mass, 1 - mass)
        if escape < smallest:
            best, smallest = in_group, escape
    return best, spectrum, smallest


def run_demo(seed):
    rng = np.random.default_rng(seed)
    n = 18
    weights = np.zeros((n, n))
    for sl in (slice(0, n // 2), slice(n // 2, n)):
        matrix = rng.uniform(0.5, 1.5, (n // 2, n // 2))
        weights[sl, sl] = (matrix + matrix.T) / 2
    weights[0, -1] = weights[-1, 0] = 0.15
    labels, eigenvalues, escape = two_macrostates(weights)
    return {"seed": seed, "leading_eigenvalues": eigenvalues[:4].round(5).tolist(),
            "mean_one_step_escape_max_group": round(float(escape), 5),
            "macrostate_sizes": sorted(np.bincount(labels).tolist()),
            "matches_blocks": bool(np.all(labels == (np.arange(n) < n // 2))
                                   or np.all(~labels == (np.arange(n) < n // 2)))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
