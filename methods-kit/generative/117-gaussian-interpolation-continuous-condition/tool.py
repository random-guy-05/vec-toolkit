"""Methods Kit 117. Interpolating a generative model across a continuous condition."""

import argparse
import json

import numpy as np


def matrix_power(matrix, power):
    matrix = np.asarray(matrix, float)
    if not np.allclose(matrix, matrix.T):
        raise ValueError("covariance must be symmetric")
    values, vectors = np.linalg.eigh(matrix)
    if np.any(values <= 0):
        raise ValueError("covariance must be positive definite")
    return (vectors * values**power) @ vectors.T


def interpolate(mean0, cov0, mean1, cov1, t):
    if not 0 <= t <= 1:
        raise ValueError("t must be in [0, 1]")
    mean0, mean1, cov0, cov1 = map(np.asarray, (mean0, mean1, cov0, cov1))
    sqrt0 = matrix_power(cov0, 0.5)
    inv0 = matrix_power(cov0, -0.5)
    transport = inv0 @ matrix_power(sqrt0 @ cov1 @ sqrt0, 0.5) @ inv0
    movement = (1 - t) * np.eye(len(mean0)) + t * transport
    return (1 - t) * mean0 + t * mean1, movement @ cov0 @ movement.T


def run_demo(seed):
    rng = np.random.default_rng(seed)
    early = rng.multivariate_normal([0, 0], [[1, 0.4], [0.4, 1]], size=600)
    late = rng.multivariate_normal([3, 1], [[4, -0.8], [-0.8, 2]], size=600)
    return {str(t): {"mean": mean.round(3).tolist(), "covariance": cov.round(3).tolist()}
            for t in (0, 0.5, 1)
            for mean, cov in [interpolate(early.mean(0), np.cov(early.T), late.mean(0),
                                          np.cov(late.T), t)]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
