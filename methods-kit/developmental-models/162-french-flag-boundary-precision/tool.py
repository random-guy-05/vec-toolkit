#!/usr/bin/env python3
"""Methods Kit 162: the French flag model and boundary precision under noise.

Cells read the local concentration of an exponential morphogen gradient and
pick a fate by comparing it with two thresholds (blue, white, red). Two kinds
of noise limit how precisely a boundary is placed:

* embryo-to-embryo variation in the source amplitude c0 (log-normal, sd s_a):
  the boundary x_b = lambda ln(c0/theta) moves with sd lambda * s_a;
* cell-to-cell noise in the reading of the local concentration (log-normal,
  sd s_l): a cell at distance d from the mean boundary picks the "inner" fate
  with probability Phi(-d / (lambda s_l)), so the boundary is a ragged zone
  whose width is lambda * s_l.

Both follow from d ln c / dx = -1/lambda: a log-concentration error becomes a
position error of lambda times that error. Toy model: fixed exponential
gradient, one reading per cell, no temporal averaging, no cell-cell
communication. All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def _phi(z):
    return 0.5 * (1.0 + np.vectorize(math.erf)(np.asarray(z, float) / math.sqrt(2.0)))


def concentration(x, c0, lam):
    return c0 * np.exp(-np.asarray(x, float) / lam)


def assign_fates(c, thresholds):
    """Fate index 0 (highest concentration) .. len(thresholds) (lowest).

    thresholds are given in decreasing order, e.g. [theta_blue_white, theta_white_red].
    """
    th = np.asarray(thresholds, float)
    return (c[..., None] < th).sum(-1)


def boundary_position(c0, theta, lam):
    """Exact boundary of a noiseless gradient: x_b = lam ln(c0 / theta)."""
    return lam * np.log(np.asarray(c0, float) / theta)


def simulate_embryos(rng, n_embryos, n_cells, dx, lam, thresholds, c0=1.0, sd_amp=0.0, sd_local=0.0):
    """Fates of n_cells cells at x = (i + 0.5) dx for n_embryos embryos.

    Returns an (n_embryos, n_cells) integer array. The source amplitude of each
    embryo is c0 * exp(sd_amp * N(0,1)); each cell multiplies its reading by an
    independent exp(sd_local * N(0,1)).
    """
    x = (np.arange(n_cells) + 0.5) * dx
    amp = c0 * np.exp(sd_amp * rng.standard_normal((n_embryos, 1)))
    reading = concentration(x, amp, lam) * np.exp(sd_local * rng.standard_normal((n_embryos, n_cells)))
    return assign_fates(reading, thresholds)


def boundary_estimates(fates, dx, domain=0):
    """Boundary of the first domain per embryo = dx * number of cells with that fate
    (equals the position of the boundary for a clean flag; with ragged noise it
    is the position that balances stray cells on both sides)."""
    return dx * (fates == domain).sum(1)


def ragged_profile(fates, dx, domain=0):
    """Fraction of embryos in which the cell at each position has the given fate."""
    return (fates == domain).mean(0)


def expected_ragged_fraction(x, x_b, lam, sd_local):
    """P(cell at x reads 'inner' fate) = Phi((x_b - x) / (lam sd_local))."""
    return _phi((x_b - np.asarray(x, float)) / (lam * sd_local))


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    thresholds = [0.5, 0.15]                         # blue | white | red, in units of c0
    dx = 0.02                                       # cell size as a fraction of tissue length
    n_cells = 100
    out = {"item": "162-french-flag-boundary-precision", "seed": seed, "thresholds": thresholds,
           "cell_size_over_L": dx}

    clean = simulate_embryos(rng, 1, n_cells, dx, 0.3, thresholds)[0]
    out["noiseless_flag_lambda_0.3"] = {
        "cells_blue_white_red": [int((clean == k).sum()) for k in range(3)],
        "boundary_1_exact_over_L": _r(boundary_position(1.0, thresholds[0], 0.3), 4),
        "boundary_2_exact_over_L": _r(boundary_position(1.0, thresholds[1], 0.3), 4)}

    rows = {}
    for lam in (0.1, 0.2, 0.4):
        sd_amp = 0.2
        c0 = np.exp(sd_amp * rng.standard_normal(4000))
        xb = boundary_position(c0, thresholds[0], lam)
        rows["lambda=%.1f" % lam] = {"boundary_sd_over_L": _r(xb.std(), 4),
                                    "theory_lambda_sd_amp": _r(lam * sd_amp, 4),
                                    "boundary_sd_in_cells": _r(xb.std() / dx, 2)}
    out["amplitude_noise_sd_0.2"] = rows

    lam, sd_local = 0.2, 0.2
    fates = simulate_embryos(rng, 2000, n_cells, dx, lam, thresholds, sd_local=sd_local)
    x = (np.arange(n_cells) + 0.5) * dx
    xb = boundary_position(1.0, thresholds[0], lam)
    prof = ragged_profile(fates, dx)
    probe = {}
    for z in (-1.0, 0.0, 1.0):
        i = int(np.argmin(np.abs(x - (xb + z * lam * sd_local))))
        probe["boundary%+.0f_sd" % z] = {"simulated": _r(prof[i], 3),
                                         "closed_form": _r(expected_ragged_fraction(x[i], xb, lam, sd_local), 3)}
    est = boundary_estimates(fates, dx)
    pe = expected_ragged_fraction(x, xb, lam, sd_local)
    out["cell_reading_noise_sd_0.2_lambda_0.2"] = {
        "ragged_zone_sd_over_L": _r(lam * sd_local, 4),
        "fraction_inner_fate_at_distance_from_boundary": probe,
        "boundary_estimate_mean_over_L": _r(est.mean(), 4), "boundary_exact_over_L": _r(xb, 4),
        "boundary_estimate_sd_over_L": _r(est.std(), 4),
        "boundary_estimate_sd_predicted_over_L": _r(dx * math.sqrt(np.sum(pe * (1 - pe))), 4)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
