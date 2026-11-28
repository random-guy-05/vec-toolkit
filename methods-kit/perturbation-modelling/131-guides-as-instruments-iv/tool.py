#!/usr/bin/env python3
"""Methods Kit 131: guides as instruments, instrumental-variable estimation of a gene's effect.

Regressing gene B on gene A across cells does not give A's causal effect on B:
shared cell state confounds both, and measurement noise in A biases the slope
towards zero. A guide that knocks A down is randomised by the experiment, it
shifts A, and (assuming it acts on B only through A) it is a valid instrument.
Two-stage least squares replaces A by its guide-predicted value; with one
binary guide it reduces to the Wald ratio of two differences in means.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def ols_slope(y, x):
    xc, yc = x - x.mean(), y - y.mean()
    return float(xc @ yc / (xc @ xc))


def wald(y, x, z):
    """Wald ratio for a single binary instrument z."""
    z = z.astype(bool)
    return float((y[z].mean() - y[~z].mean()) / (x[z].mean() - x[~z].mean()))


def two_stage_ls(y, x, Z):
    """2SLS slope of y on a scalar x using instrument columns Z (n, m). Returns
    (beta, standard_error, first_stage_F). The standard error uses residuals
    computed with the observed x."""
    n = len(y)
    Z1 = np.column_stack([np.ones(n), Z])
    g, *_ = np.linalg.lstsq(Z1, x, rcond=None)
    xhat = Z1 @ g
    m = Z1.shape[1] - 1
    rss1 = ((x - xhat) ** 2).sum()
    tss1 = ((x - x.mean()) ** 2).sum()
    F = ((tss1 - rss1) / m) / (rss1 / (n - m - 1))
    xc = xhat - xhat.mean()
    beta = float(xc @ (y - y.mean()) / (xc @ xc))
    res = (y - y.mean()) - beta * (x - x.mean())
    se = float(np.sqrt((res ** 2).sum() / (n - 2) / (xc @ xc)))
    return beta, se, float(F)


def simulate(rng, n=6000, beta=0.5, efficiencies=(0.8, 0.5, 0.3), conf=1.0, meas_noise=0.7):
    """Cell state u raises both A and B. A is measured with noise. Guide j (carried by 8% of
    cells, one guide per cell) lowers A by efficiencies[j]."""
    u = rng.normal(0, 1, n)
    guide = np.where(rng.random(n) < 0.08 * len(efficiencies), rng.integers(0, len(efficiencies), n), -1)
    Z = np.zeros((n, len(efficiencies)))
    Z[guide >= 0, guide[guide >= 0]] = 1.0
    a_true = conf * u + rng.normal(0, 1, n) - Z @ np.asarray(efficiencies)
    y = beta * a_true + conf * u + rng.normal(0, 1, n)
    a_obs = a_true + rng.normal(0, meas_noise, n)
    return y, a_obs, Z


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    beta = 0.5
    y, x, Z = simulate(rng, beta=beta)
    b, se, F = two_stage_ls(y, x, Z)
    out = {"true_effect": beta, "naive_regression_slope": _r(ols_slope(y, x)),
           "two_stage_ls": {"estimate": _r(b), "se": _r(se), "interval_95": [_r(b - 1.96 * se, 3), _r(b + 1.96 * se, 3)],
                            "first_stage_F": _r(F, 1)}}
    # one guide at a time (Wald), using only cells that carry it or no guide
    out["wald_per_guide"] = []
    for j in range(Z.shape[1]):
        m = (Z.sum(1) == 0) | (Z[:, j] == 1)
        out["wald_per_guide"].append({"guide": j, "estimate": _r(wald(y[m], x[m], Z[m, j]))})
    # a weak instrument
    ws = []
    for _ in range(30):
        yw, xw, Zw = simulate(rng, beta=beta, efficiencies=(0.05,), n=3000)
        bw, sew, Fw = two_stage_ls(yw, xw, Zw)
        ws.append((bw, Fw))
    out["weak_instrument_efficiency_0.05"] = {"median_estimate_over_30_runs": _r(np.median([w[0] for w in ws])),
                                              "spread_iqr": _r(np.subtract(*np.percentile([w[0] for w in ws], [75, 25]))),
                                              "mean_first_stage_F": _r(np.mean([w[1] for w in ws]), 2)}
    return {"item": "131-guides-as-instruments-iv", "seed": seed, "cells": int(len(y)), **out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
