"""Mapping pseudotime to developmental time with monotone regression."""

import argparse
import json

import numpy as np

def fit_monotone(pseudotime, observed_time, weights=None):
    """Pool adjacent violators with optional positive sample weights."""
    x = np.asarray(pseudotime, dtype=float)
    y = np.asarray(observed_time, dtype=float)
    weights = np.ones(len(x)) if weights is None else np.asarray(weights, dtype=float)
    if x.ndim != 1 or not len(x) or x.shape != y.shape or x.shape != weights.shape or np.any(weights <= 0):
        raise ValueError("provide aligned nonempty vectors and positive weights")
    knots, codes = np.unique(x, return_inverse=True)
    totals = np.bincount(codes, weights=weights)
    sums = np.bincount(codes, weights=weights * y)
    blocks = []
    for i, (total, value) in enumerate(zip(totals, sums)):
        new = (i, i + 1, total, value)
        while blocks and blocks[-1][3] / blocks[-1][2] > new[3] / new[2]:
            left, _, weight, subtotal = blocks.pop()
            new = (left, new[1], weight + new[2], subtotal + new[3])
        blocks.append(new)
    fitted = np.empty(len(knots))
    for start, stop, weight, value in blocks:
        fitted[start:stop] = value / weight
    return knots, fitted


def predict_time(pseudotime, knots, fitted):
    """Interpolate between fitted knots and clamp beyond their range."""
    return np.interp(pseudotime, knots, fitted)


def run_demo(seed):
    rng = np.random.default_rng(seed)
    train = rng.uniform(0, 1, 100)
    actual = lambda t: 8 + 50 * t ** 2
    noisy = actual(train) + rng.normal(0, 3.0, len(train))
    x, y = fit_monotone(train, noisy)
    holdout = np.linspace(0, 1, 101)
    estimated = predict_time(holdout, x, y)
    linear = np.polyval(np.polyfit(train, noisy, 1), holdout)
    truth = actual(holdout)
    return {"seed": seed, "flat_neighbour_pairs": int(np.sum(np.diff(y) == 0)),
            "holdout_rmse_monotone": round(float(np.sqrt(np.mean((estimated - truth) ** 2))), 3),
            "holdout_rmse_linear": round(float(np.sqrt(np.mean((linear - truth) ** 2))), 3)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
