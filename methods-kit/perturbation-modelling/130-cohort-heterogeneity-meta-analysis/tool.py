"""Methods Kit 130. Comparing fixed and random effects when cohorts disagree."""

import argparse
import json

import numpy as np


def weighted_pool(effects, variances):
    weights = 1 / variances
    return float(weights @ effects / weights.sum()), float(1 / np.sqrt(weights.sum()))


def pool(effects, variances):
    effects, variances = np.asarray(effects, float), np.asarray(variances, float)
    if effects.ndim != 1 or effects.shape != variances.shape or len(effects) < 2:
        raise ValueError("supply two or more matched effect estimates and variances")
    if not np.all(np.isfinite(effects)) or not np.all(np.isfinite(variances) & (variances > 0)):
        raise ValueError("effects must be finite and variances must be finite and positive")
    fixed, fixed_se = weighted_pool(effects, variances)
    weights = 1 / variances
    q = float(weights @ (effects - fixed)**2)
    df = len(effects) - 1
    correction = weights.sum() - (weights @ weights) / weights.sum()
    tau2 = max(0.0, (q - df) / correction)
    random, random_se = weighted_pool(effects, variances + tau2)
    return {"common_effect": fixed, "common_se": fixed_se,
            "random_effects_mean": random, "random_se": random_se,
            "q": q, "tau_squared": tau2, "i_squared": max(0, 1 - df / q) if q else 0.0}


def run_demo(seed):
    rng = np.random.default_rng(seed)
    standard_errors = np.array([0.04, 0.12, 0.16, 0.08, 0.08, 0.09])
    noise = rng.normal(0, standard_errors)
    similar = pool(0.3 + noise, standard_errors**2)
    different = pool(np.array([0.05, 0.65, 0.85, 0.6, 0.35, 0.25]) + noise, standard_errors**2)
    return {label: {k: round(float(v), 4) for k, v in result.items()}
            for label, result in (("similar_cohorts", similar), ("different_cohorts", different))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
