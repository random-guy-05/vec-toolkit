"""Methods Kit 169 — Persistent random walks and mean-squared displacement of migrating cells."""
import argparse
import json

import numpy as np


def simulate(rng, n_tracks, n_steps, step_length, angular_sd):
    """Return randomly oriented planar tracks as (tracks, steps + 1, 2)."""
    initial = rng.uniform(-np.pi, np.pi, (n_tracks, 1))
    turns = rng.normal(0, angular_sd, (n_tracks, n_steps - 1))
    heading = initial + np.column_stack((np.zeros(n_tracks), turns)).cumsum(axis=1)
    displacement = step_length * np.stack((np.cos(heading), np.sin(heading)), axis=-1)
    return np.concatenate((np.zeros((n_tracks, 1, 2)), displacement.cumsum(axis=1)), axis=1)


def mean_squared_displacement(tracks, lags):
    """Average squared displacements over tracks and all valid time origins."""
    return np.array([np.mean(np.sum((tracks[:, lag:] - tracks[:, :-lag]) ** 2, axis=-1))
                     for lag in lags])


def expected_msd(lags, step_length, angular_sd):
    """Exact discrete-time MSD for Gaussian turning increments."""
    correlation = np.exp(-angular_sd ** 2 / 2)
    return step_length ** 2 * np.array([
        lag + 2 * sum((lag - k) * correlation ** k for k in range(1, lag))
        for lag in lags
    ])


def run_demo(seed):
    rng = np.random.default_rng(seed)
    lags = [1, 4, 16, 64]
    rows = {}
    for sd in (0.35, 2.0):
        tracks = simulate(rng, 1800, 80, 1.0, sd)
        rows[str(sd)] = {
            "empirical_msd": mean_squared_displacement(tracks, lags).round(2).tolist(),
            "expected_msd": expected_msd(lags, 1.0, sd).round(2).tolist(),
        }
    return {"seed": seed, "lags": lags, "by_angular_sd": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
