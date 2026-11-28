#!/usr/bin/env python3
"""Methods Kit 173: Hox-like collinearity, sequential activation becoming spatial order.

Toy model of temporal-to-spatial collinearity during axis elongation. A
posterior growth zone moves posteriorly with speed v(t). Cells in the zone
switch on gene i (i = 1..G) at time t_i = i * tau (plus per-cell timing noise
of sd sigma). A cell leaves the zone at time t_exit, is laid down at axial
position X(t_exit) = integral of v from 0 to t_exit, and keeps the genes it
had switched on by then. Anterior expression boundaries therefore sit at
X(i tau): a temporal sequence becomes an ordered spatial code, with spacing
v tau where the speed is constant. Under posterior prevalence a cell's axial
identity is its most posterior (highest i) active gene.

Closed forms used in the tests:
- noiseless boundary of gene i: x_i = X(i tau);
- with timing noise, the fraction of cells expressing gene i at position x is
  Phi((t_exit(x) - i tau) / sigma), i.e. width v sigma in space;
- probability that a cell switches gene i+1 on before gene i:
  Phi(-tau / (sigma sqrt 2)).

There is no time stepping: exit times are computed exactly from X(t), which is
piecewise linear. All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def norm_cdf(z):
    z = np.asarray(z, float)
    return 0.5 * (1.0 + np.vectorize(math.erf)(z / math.sqrt(2.0)))


def make_speed_schedule(breaks, speeds):
    """Piecewise-constant speed: speeds[j] on [breaks[j], breaks[j+1]); last speed runs on.

    breaks[0] must be 0. Returns (X, X_inv) for position as a function of
    time and its inverse (time at which the zone passed position x)."""
    b = np.asarray(breaks, float)
    v = np.asarray(speeds, float)
    Xb = np.concatenate([[0.0], np.cumsum(np.diff(b) * v[:-1])])

    def X(t):
        t = np.asarray(t, float)
        j = np.clip(np.searchsorted(b, t, side="right") - 1, 0, len(b) - 1)
        return Xb[j] + v[j] * (t - b[j])

    def X_inv(x):
        x = np.asarray(x, float)
        j = np.clip(np.searchsorted(Xb, x, side="right") - 1, 0, len(b) - 1)
        return b[j] + (x - Xb[j]) / v[j]

    return X, X_inv


def lay_down_axis(rng, X_inv, n_genes, tau, sigma, positions, cells_per_position, t0=0.0):
    """Expression code of cells along the axis.

    positions: (P,) axial positions; each position gets cells_per_position cells
    that left the zone at t_exit = X_inv(position). Each cell has its own
    activation times t0 + i tau + sigma * N(0, 1).
    Returns (on, t_exit): on is a boolean array (P, C, G); gene index g = i - 1.
    """
    t_exit = X_inv(positions)
    i = np.arange(1, n_genes + 1)
    t_act = t0 + i * tau + sigma * rng.standard_normal((len(positions), cells_per_position, n_genes))
    on = t_act <= t_exit[:, None, None]
    return on, t_exit


def identity_posterior_prevalence(on):
    """Most posterior active gene (1..G), 0 if none."""
    G = on.shape[-1]
    idx = np.where(on, np.arange(1, G + 1), 0)
    return idx.max(axis=-1)


def boundary_positions(positions, frac_on):
    """Anterior boundary of each gene: where the fraction of expressing cells
    first reaches 1/2 (linear interpolation). frac_on: (P, G)."""
    out = []
    for g in range(frac_on.shape[1]):
        f = frac_on[:, g]
        k = np.flatnonzero(f >= 0.5)
        if len(k) == 0:
            out.append(float("nan"))
        elif k[0] == 0:
            out.append(float(positions[0]))
        else:
            j = k[0]
            out.append(float(np.interp(0.5, [f[j - 1], f[j]], [positions[j - 1], positions[j]])))
    return np.array(out)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    G, tau, v = 8, 2.0, 5.0                     # genes, hours between activations, um per hour
    positions = np.arange(0.25, 100.0, 0.5)     # um along the axis (cell centres)
    C = 200
    out = {"item": "173-hox-collinearity-sequential-activation", "seed": seed, "genes": G, "tau_h": tau,
           "speed_um_per_h": v, "cells_per_position": C}

    X, Xi = make_speed_schedule([0.0], [v])
    on, _ = lay_down_axis(rng, Xi, G, tau, 0.0, positions, C)
    b = boundary_positions(positions, on.mean(axis=1))
    ident = identity_posterior_prevalence(on[:, 0, :])
    out["noiseless_constant_speed"] = {
        "boundaries_um": [_r(z, 2) for z in b], "predicted_um": [_r(X(i * tau), 2) for i in range(1, G + 1)],
        "mean_spacing_um": _r(np.mean(np.diff(b)), 3), "predicted_spacing_v_tau": _r(v * tau, 3),
        "identity_never_decreases_posteriorly": bool(np.all(np.diff(ident) >= 0))}

    X2, Xi2 = make_speed_schedule([0.0, 8.0], [v, v / 2])
    on2, _ = lay_down_axis(rng, Xi2, G, tau, 0.0, positions, 1)
    b2 = boundary_positions(positions, on2.mean(axis=1))
    out["elongation_slows_after_8h"] = {
        "boundaries_um": [_r(z, 2) for z in b2], "predicted_um": [_r(X2(i * tau), 2) for i in range(1, G + 1)],
        "spacing_um": [_r(z, 2) for z in np.diff(b2)]}

    noise = {}
    g = 4                                        # gene i = 4, boundary at 40 um
    for sigma in (0.5, 1.0, 2.0):
        onn, t_exit = lay_down_axis(rng, Xi, G, tau, sigma, positions, C)
        frac = onn.mean(axis=1)
        pred = norm_cdf((t_exit - g * tau) / sigma)
        bn = boundary_positions(positions, frac)
        acts = tau * np.arange(1, G + 1) + sigma * rng.standard_normal((20000, G))
        inv = float(np.mean(acts[:, 1:] < acts[:, :-1]))
        ident = identity_posterior_prevalence(onn)
        ok_order = float(np.mean(np.diff(ident, axis=0) >= 0))
        noise["sigma=%g_h" % sigma] = {
            "boundary_width_v_sigma_um": _r(v * sigma, 2),
            "gene4_max_abs_dev_from_normal_cdf": _r(np.max(np.abs(frac[:, g - 1] - pred)), 4),
            "gene4_boundary_um": _r(bn[g - 1], 2),
            "order_inversion_prob_simulated": _r(inv, 4),
            "order_inversion_prob_closed_form": _r(norm_cdf(-tau / (sigma * math.sqrt(2.0))), 4),
            "posterior_neighbour_has_lower_identity_fraction": _r(1 - ok_order, 4)}
    out["timing_noise"] = noise
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
