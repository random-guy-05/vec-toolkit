#!/usr/bin/env python3
"""Toolkit 032: severity slope: magnitude calibration of a predicted perturbation.

Illustrative reimplementation; check veckit for the official definition.
Severity = least-squares slope through the origin of predicted per-gene change
on true per-gene change, b = sum(dp*dt) / sum(dt^2). b = 1 means the knockout
effect has the right overall size. Noise in the *truth* estimate attenuates b
(regression dilution) and selecting genes on the truth estimate inflates the
denominator (winner's curse), so a perfect prediction can score b < 1.
"""
import argparse
import json

import numpy as np


def severity_slope(d_pred, d_true, mask=None):
    if mask is not None:
        d_pred, d_true = d_pred[mask], d_true[mask]
    den = float(np.sum(d_true * d_true))
    return float(np.sum(d_pred * d_true) / den) if den > 0 else None


def expected_dilution(delta, se_truth, c=1.0):
    """E[b] when dp = c*delta and dt = delta + N(0, se_truth^2) on every gene (first order)."""
    s = float(np.sum(delta ** 2))
    return c * s / (s + len(delta) * se_truth ** 2)


def simulate(rng, g=500, n_eff=100, sd=0.6):
    d = np.zeros(g)
    idx = rng.choice(g, n_eff, replace=False)
    d[idx] = rng.normal(0, sd, n_eff)
    return d


def run(seed=7, reps=100):
    rng = np.random.default_rng(seed)
    d = simulate(rng)
    g = len(d)
    rows = {}

    def avg(fn):
        return round(float(np.mean([fn() for _ in range(reps)])), 4)

    rows["exact_truth_pred_x0.5"] = round(severity_slope(0.5 * d, d), 6)
    rows["pred_noise_0.3_exact_truth"] = avg(lambda: severity_slope(d + rng.normal(0, 0.3, g), d))
    se_t = 0.15
    rows["perfect_pred_truth_noise_0.15"] = avg(lambda: severity_slope(d, d + rng.normal(0, se_t, g)))
    rows["expected_dilution_formula"] = round(expected_dilution(d, se_t), 4)
    rows["reverse_regression_truth_on_pred_noise_0.3"] = avg(lambda: severity_slope(d, d + rng.normal(0, 0.3, g)))

    def selected():
        dt = d + rng.normal(0, se_t, g)
        return severity_slope(d, dt, np.abs(dt) >= 0.25)
    rows["perfect_pred_on_truth_selected_|dt|>=0.25"] = avg(selected)
    return {"item": "032-severity-slope", "seed": seed, "n_genes": g, "replicates": reps,
            "mean_slope": rows,
            "note": "illustrative reimplementation; check veckit for the official definition"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
