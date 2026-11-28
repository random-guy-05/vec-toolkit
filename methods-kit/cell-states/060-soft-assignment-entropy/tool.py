"""Soft assignments and entropy for annotation uncertainty."""

import argparse
import json

import numpy as np

def soft_assign(features, centres, variance):
    """Posterior memberships under equal priors and isotropic Gaussian classes."""
    x = np.asarray(features, dtype=float)
    centres = np.asarray(centres, dtype=float)
    if variance <= 0 or len(centres) < 2:
        raise ValueError("positive variance and at least two reference classes required")
    logits = -np.sum((x[:, None] - centres[None, :]) ** 2, axis=2) / (2 * variance)
    weights = np.exp(logits - logits.max(axis=1, keepdims=True))
    return weights / weights.sum(axis=1, keepdims=True)


def entropy(probabilities):
    """Shannon entropy rescaled to [0, 1] for a common number of classes."""
    p = np.asarray(probabilities, dtype=float)
    if p.ndim != 2 or p.shape[1] < 2 or np.any(p < 0) or not np.allclose(p.sum(axis=1), 1):
        raise ValueError("expected a 2D matrix of valid class probabilities")
    return -np.sum(p * np.log(np.maximum(p, np.finfo(float).tiny)), axis=1) / np.log(p.shape[1])


def run_demo(seed):
    rng = np.random.default_rng(seed)
    centers = np.array([[-2, 0], [2, 0]])
    x = np.array([[-2, 0], [0, 0], [2, 0], [8, 8]]) + rng.normal(0, 0.07, (4, 2))
    memberships = soft_assign(x, centers, 1.0)
    distance = np.min(np.linalg.norm(x[:, None] - centers, axis=2), axis=1)
    return {"seed": seed, "points": ["near A", "midpoint", "near B", "far from both"],
            "memberships": memberships.round(4).tolist(),
            "normalized_entropy": entropy(memberships).round(4).tolist(),
            "nearest_reference_distance": distance.round(3).tolist()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
