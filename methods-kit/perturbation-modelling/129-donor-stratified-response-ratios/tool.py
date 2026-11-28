"""Methods Kit 129. Donor-stratified response ratios with uncertainty."""

import argparse
import json

import numpy as np


def paired_ratio(control, treatment, rng, draws=3000):
    control, treatment = np.asarray(control, float), np.asarray(treatment, float)
    if control.ndim != 1 or control.shape != treatment.shape or len(control) < 2:
        raise ValueError("supply matching arrays of at least two donor means")
    if np.any(control <= 0) or np.any(treatment <= 0) or draws < 2:
        raise ValueError("means must be positive and draws must be at least two")
    log_ratio = np.log(treatment) - np.log(control)
    index = rng.integers(len(control), size=(draws, len(control)))
    interval = np.exp(np.quantile(log_ratio[index].mean(axis=1), [0.025, 0.975]))
    return float(np.exp(log_ratio.mean())), interval


def run_demo(seed):
    rng = np.random.default_rng(seed)
    control = rng.uniform(1.0, 2.0, 12)
    treatment = control * np.exp(np.linspace(-0.10, 0.55, 12) + rng.normal(0, 0.05, 12))
    cells = np.array([40] * 11 + [850])
    estimate, interval = paired_ratio(control, treatment, rng)
    return {"donor_count": len(control), "donor_level_ratio": round(estimate, 3),
            "donor_bootstrap_95_percent": interval.round(3).tolist(),
            "cell_weighted_ratio": round(float((cells @ treatment) / (cells @ control)), 3)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
