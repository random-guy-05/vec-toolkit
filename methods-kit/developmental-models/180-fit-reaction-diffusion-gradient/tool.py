"""Methods Kit 180 — Fitting a reaction–diffusion model's parameters to a measured gradient."""
import argparse
import json

import numpy as np


def fit_profile(position, values, length_bounds, weights=None):
    """Fit B + A exp(-(x-min(x))/L) by profiling over length L in log space."""
    position, values = np.asarray(position, dtype=float), np.asarray(values, dtype=float)
    if position.ndim != 1 or position.shape != values.shape or np.unique(position).size < 3:
        raise ValueError("provide at least three distinct positions and matching values")
    if not np.isfinite(position).all() or not np.isfinite(values).all():
        raise ValueError("profile samples must be finite")
    low, high = length_bounds
    if not 0 < low < high or not np.isfinite(high):
        raise ValueError("choose finite positive increasing length bounds")
    x = position - position.min()
    weights = np.ones_like(x) if weights is None else np.asarray(weights, dtype=float)
    if weights.shape != x.shape or not np.isfinite(weights).all() or np.any(weights <= 0):
        raise ValueError("weights must be finite positive values for each sample")
    root_weight = np.sqrt(weights)

    def evaluate(log_length):
        length = np.exp(log_length)
        design = np.column_stack((np.exp(-x / length), np.ones_like(x)))
        coeff, _, _, _ = np.linalg.lstsq(design * root_weight[:, None], values * root_weight, rcond=None)
        if coeff[0] < 0:
            coeff = np.array([0.0, np.average(values, weights=weights)])
        residual = root_weight * (design @ coeff - values)
        return float(residual @ residual), float(coeff[0]), float(coeff[1])

    grid = np.linspace(np.log(low), np.log(high), 81)
    sampled = [evaluate(length)[0] for length in grid]
    best = int(np.argmin(sampled))
    left, right = grid[max(0, best - 1)], grid[min(best + 1, grid.size - 1)]
    for _ in range(40):
        first, second = (2 * left + right) / 3, (left + 2 * right) / 3
        if evaluate(first)[0] <= evaluate(second)[0]:
            right = second
        else:
            left = first
    log_length = (left + right) / 2
    error, amplitude, background = evaluate(log_length)
    if amplitude <= 1e-12 * max(1.0, abs(background)) or np.ptp(values) == 0:
        raise ValueError("the data do not identify a positive decaying profile")
    return {"length": float(np.exp(log_length)), "amplitude": amplitude,
            "background": background, "weighted_residual_sum_squares": error}


def run_demo(seed):
    rng = np.random.default_rng(seed)
    x = np.linspace(0, 14, 90)
    length, amplitude, background, diffusion = 2.5, 1.8, 0.24, 0.14
    values = background + amplitude * np.exp(-x / length) + rng.normal(0, 0.025, x.size)
    fit = fit_profile(x, values, (0.5, 10))
    rate_if_diffusion_known = diffusion / fit["length"] ** 2
    return {"seed": seed, "planted_length": length, "fit": {key: round(value, 5) for key, value in fit.items()},
            "decay_rate_if_diffusion_known": round(rate_if_diffusion_known, 5),
            "provided_diffusion": diffusion}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
