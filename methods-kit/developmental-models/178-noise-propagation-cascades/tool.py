"""Methods Kit 178 — Noise propagation in gene expression cascades."""
import argparse
import json

import numpy as np


def stationary_covariance(upstream_decay, downstream_decay, coupling, upstream_noise, downstream_noise):
    """Stationary covariance of a linear two-stage cascade with white-noise inputs."""
    a, b = upstream_decay, downstream_decay
    if min(a, b) <= 0 or min(upstream_noise, downstream_noise) < 0:
        raise ValueError("decay must be positive and noise scales nonnegative")
    upstream_variance = upstream_noise ** 2 / (2 * a)
    covariance = coupling * upstream_variance / (a + b)
    downstream_variance = (coupling * covariance + downstream_noise ** 2 / 2) / b
    return np.array([[upstream_variance, covariance], [covariance, downstream_variance]])


def simulate(rng, n_paths, steps, dt, upstream_decay, downstream_decay, coupling,
             upstream_noise, downstream_noise):
    """Sample exact Gaussian state transitions from zero for each independent path."""
    if dt <= 0 or n_paths < 1 or steps < 0:
        raise ValueError("provide a positive time step, at least one path and nonnegative steps")
    a, b = upstream_decay, downstream_decay
    covariance = stationary_covariance(a, b, coupling, upstream_noise, downstream_noise)
    ea, eb = np.exp(-dt * np.array([a, b]))
    difference = abs(b - a)
    integral = dt * ea if difference == 0 else max(ea, eb) * (-np.expm1(-difference * dt)) / difference
    transition = np.array([[ea, 0], [coupling * integral, eb]])
    innovation = covariance - transition @ covariance @ transition.T
    eigenvalues, eigenvectors = np.linalg.eigh(innovation)
    load = eigenvectors * np.sqrt(np.maximum(eigenvalues, 0))
    paths = np.zeros((steps + 1, n_paths, 2))
    for step in range(steps):
        paths[step + 1] = paths[step] @ transition.T + rng.standard_normal((n_paths, 2)) @ load.T
    return paths


def run_demo(seed):
    rng = np.random.default_rng(seed)
    rows = {}
    for rate in (0.4, 2.5):
        params = dict(upstream_decay=1.2, downstream_decay=rate, coupling=0.8,
                      upstream_noise=0.7, downstream_noise=0.12)
        theoretical = stationary_covariance(**params)
        paths = simulate(rng, 5000, 70, 0.25, **params)
        empirical = np.cov(paths[-1], rowvar=False)
        rows[str(rate)] = {"theoretical_covariance": theoretical.round(5).tolist(),
                           "empirical_covariance": empirical.round(5).tolist()}
    return {"seed": seed, "by_downstream_decay": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
