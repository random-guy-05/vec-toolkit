"""The telegraph model of bursty transcription."""

import argparse
import json

import numpy as np

def stationary_sample(k_on, k_off, synthesis, decay, size, rng):
    """Draw stationary counts from the beta–Poisson representation."""
    if min(k_on, k_off, synthesis, decay) <= 0:
        raise ValueError("rates must be positive")
    activity = rng.beta(k_on / decay, k_off / decay, size=size)
    return rng.poisson(synthesis / decay * activity)


def fit_promoter_rates(counts, synthesis, decay):
    """Estimate two switching rates by moments given known synthesis and decay."""
    counts = np.asarray(counts, dtype=float)
    if len(counts) < 2 or synthesis <= 0 or decay <= 0 or np.any(counts < 0):
        raise ValueError("require multiple nonnegative counts and positive known rates")
    mean = counts.mean()
    active_fraction = mean * decay / synthesis
    excess_variance = counts.var(ddof=1) - mean
    max_excess = (synthesis / decay) ** 2 * active_fraction * (1 - active_fraction)
    if not 0 < active_fraction < 1 or not 0 < excess_variance < max_excess:
        raise ValueError("sample moments do not give positive switching rates")
    switches = decay * (max_excess / excess_variance - 1)
    return switches * active_fraction, switches * (1 - active_fraction)


def run_demo(seed):
    rng = np.random.default_rng(seed)
    synthesis, decay = 25.0, 1.0
    k_on, k_off = 1.2, 3.0
    counts = stationary_sample(k_on, k_off, synthesis, decay, 5000, rng)
    fit = fit_promoter_rates(counts, synthesis, decay)
    return {"seed": seed, "counts_mean": round(float(counts.mean()), 3),
            "counts_variance": round(float(counts.var(ddof=1)), 3),
            "true_switching_rates": [k_on, k_off],
            "fitted_switching_rates": np.round(fit, 3).tolist(),
            "fitted_active_synthesis_per_off_switch": round(float(synthesis / fit[1]), 3)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
