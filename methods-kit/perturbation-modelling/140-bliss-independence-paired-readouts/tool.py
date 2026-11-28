"""Methods Kit 140. Bliss independence and synergy for combination perturbations."""

import argparse
import json

import numpy as np


def bliss_expected(a, b):
    a, b = np.broadcast_arrays(np.asarray(a, float), np.asarray(b, float))
    if not np.all((0 <= a) & (a <= 1) & (0 <= b) & (b <= 1)):
        raise ValueError("responses must be fractions in [0, 1]")
    return a + b - a * b


def paired_excess(replicates, rng, draws=3000):
    replicates = np.asarray(replicates, float)
    if replicates.ndim != 2 or replicates.shape[1] != 3 or len(replicates) < 2 or draws < 2:
        raise ValueError("expected at least two replicate rows of A, B and A+B")
    a, b, combined = replicates.T
    if not np.all((0 <= combined) & (combined <= 1)):
        raise ValueError("combined responses must be fractions in [0, 1]")
    delta = combined - bliss_expected(a, b)
    samples = rng.choice(delta, (draws, len(delta))).mean(axis=1)
    return float(delta.mean()), np.quantile(samples, [0.025, 0.975])


def run_demo(seed):
    rng = np.random.default_rng(seed)
    a = rng.uniform(0.1, 0.35, 24)
    b = rng.uniform(0.2, 0.4, 24)
    baseline = bliss_expected(a, b) + rng.normal(0, 0.025, len(a))
    result = {}
    for label, increment in (("independent_case", 0), ("above_independence", 0.1)):
        mean, interval = paired_excess(np.column_stack((a, b, baseline + increment)), rng)
        result[label] = {"mean_excess": round(mean, 3), "paired_95_percent": interval.round(3).tolist()}
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
