#!/usr/bin/env python3
"""Methods Kit 064: RNA velocity, the steady-state model.

Spliced and unspliced counts of a gene follow
    du/dt = alpha(t) - beta u,     ds/dt = beta u - gamma s.
If a gene sits at equilibrium in some cells (high plateau and zero), those
cells fall on the line u = (gamma / beta) s. Cells above that line have more
unspliced RNA than equilibrium predicts and are inducing the gene; cells below
are repressing it. The steady-state model fits the line from the extreme cells
and calls the signed distance u - gamma_hat s the velocity. This item gives
the closed-form two-state solution used to simulate data, the extreme-quantile
fit, and the velocity, and tests them against planted rates.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def kinetics(alpha, beta, gamma, t, u0=0.0, s0=0.0):
    """Exact solution of du/dt = alpha - beta u, ds/dt = beta u - gamma s from (u0, s0), beta != gamma."""
    t = np.asarray(t, float)
    u_inf, s_inf = alpha / beta, alpha / gamma
    eb, eg = np.exp(-beta * t), np.exp(-gamma * t)
    u = u_inf + (u0 - u_inf) * eb
    c = beta * (u0 - u_inf) / (gamma - beta)
    s = s_inf + (s0 - s_inf) * eg + c * (eb - eg)
    return u, s


def simulate_gene(alpha, beta, gamma, t_on, t_total, n, rng, noise=0.03):
    """Induction on [0, t_on] then repression until t_total; n cells at uniform random times.
    Returns t, noisy u, noisy s, and the true ds/dt of each cell."""
    t = rng.random(n) * t_total
    u1, s1 = kinetics(alpha, beta, gamma, t_on)
    ui, si = kinetics(alpha, beta, gamma, np.minimum(t, t_on))
    ur, sr = kinetics(0.0, beta, gamma, np.maximum(t - t_on, 0.0), u1, s1)
    on = t <= t_on
    u, s = np.where(on, ui, ur), np.where(on, si, sr)
    ds = beta * u - gamma * s
    scale = max(float(u.max()), float(s.max()))
    un = np.maximum(u + rng.normal(0, noise * scale, n), 0.0)
    sn = np.maximum(s + rng.normal(0, noise * scale, n), 0.0)
    return t, un, sn, ds


def fit_steady_state(u, s, quantile=0.05, offset=True):
    """Fit u = gamma s (+ offset) on cells in the extreme quantiles of the phase portrait: both u and s
    in their top `quantile` (upper equilibrium) or both in their bottom `quantile` (lower equilibrium).
    Returns gamma_hat (= gamma / beta), offset, and the boolean mask of cells used."""
    hi = (s >= np.quantile(s, 1 - quantile)) | (u >= np.quantile(u, 1 - quantile))
    lo = (s <= np.quantile(s, quantile)) & (u <= np.quantile(u, quantile))
    m = hi | lo
    if m.sum() < 5:
        m = np.ones(len(u), bool)
    if offset:
        A = np.c_[s[m], np.ones(m.sum())]
        g, o = np.linalg.lstsq(A, u[m], rcond=None)[0]
    else:
        g, o = float(s[m] @ u[m] / (s[m] @ s[m])), 0.0
    return float(g), float(o), m


def velocity(u, s, gamma_hat, offset=0.0):
    """Steady-state velocity: u - (gamma_hat s + offset). Positive = more unspliced than equilibrium (rising)."""
    return u - (gamma_hat * s + offset)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    G = 40
    rows = []
    for g in range(G):
        beta = rng.uniform(0.6, 1.6)
        gamma = beta * rng.uniform(0.3, 2.5)
        if abs(gamma - beta) < 0.1:
            gamma += 0.2
        alpha = rng.uniform(2, 10)
        settle = 7.0 / min(beta, gamma)
        for kind, t_on, t_tot in (("reaches_equilibrium", settle, 2 * settle), ("short_pulse", 0.6 / gamma, 2.0 / gamma + 1.0 / beta)):
            t, u, s, ds = simulate_gene(alpha, beta, gamma, t_on, t_tot, 800, rng)
            gh, off, _ = fit_steady_state(u, s)
            v = velocity(u, s, gh, off)
            big = np.abs(ds) > 0.1 * np.abs(ds).max()
            rows.append((kind, gh / (gamma / beta), float(np.mean(np.sign(v[big]) == np.sign(ds[big])))))
    out = {"item": "064-rna-velocity-steady-state", "seed": seed, "n_genes_per_kind": G}
    for kind in ("reaches_equilibrium", "short_pulse"):
        ratio = np.array([r[1] for r in rows if r[0] == kind])
        sign = np.array([r[2] for r in rows if r[0] == kind])
        out[kind] = {
            "median_gamma_hat_over_true_gamma_over_beta": _r(np.median(ratio)),
            "median_abs_relative_error": _r(np.median(np.abs(ratio - 1))),
            "mean_sign_agreement_of_velocity_with_true_ds_dt": _r(sign.mean()),
        }
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
