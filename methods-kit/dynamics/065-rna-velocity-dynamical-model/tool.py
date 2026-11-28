#!/usr/bin/env python3
"""Methods Kit 065: RNA velocity, the dynamical model for one gene.

The steady-state model assumes the gene reached equilibrium in some cells. The
dynamical model drops that assumption. It describes a gene as an induction
phase (transcription rate alpha, from zero) of length t_on followed by a
repression phase (alpha = 0) of length t_off, with splicing rate beta (fixed to
1 here to set the time unit) and degradation rate gamma. Each cell sits at an
unknown time on that loop in (unspliced, spliced) space. Fitting alternates
between giving every cell its nearest point on the model curve (a latent time)
and improving the rates so the curve passes through the cloud. This item
implements that profile-likelihood fit with a plain pattern search, and
compares it with the steady-state line for a gene that never reaches
equilibrium.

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


def model_curve(alpha, gamma, t_on, t_off, n_grid=120, beta=1.0):
    """Points (u, s) on the induction + repression loop and their time along it (0..t_on+t_off)."""
    ti = np.linspace(0, t_on, n_grid)
    tr = np.linspace(0, t_off, n_grid)
    ui, si = kinetics(alpha, beta, gamma, ti)
    u1, s1 = ui[-1], si[-1]
    ur, sr = kinetics(0.0, beta, gamma, tr, u1, s1)
    return np.c_[np.r_[ui, ur], np.r_[si, sr]], np.r_[ti, t_on + tr]


def project(UV, curve, times):
    """Assign each cell the nearest point of the model curve. Returns latent time and squared distance."""
    d2 = ((UV[:, None, :] - curve[None]) ** 2).sum(2)
    j = d2.argmin(1)
    return times[j], d2[np.arange(len(UV)), j]


def _loss(theta, UV):
    a, g, ton, toff = np.exp(theta)
    if abs(g - 1.0) < 1e-3:
        return np.inf
    curve, times = model_curve(a, g, ton, toff)
    return float(project(UV, curve, times)[1].sum())


def pattern_search(f, x0, step=0.4, shrink=0.5, min_step=2e-3, max_iter=400):
    """Coordinate pattern search (no gradients): try +-step on each coordinate, keep improvements,
    shrink the step when none helps."""
    x = np.array(x0, float)
    fx = f(x)
    for _ in range(max_iter):
        improved = False
        for k in range(len(x)):
            for sgn in (1.0, -1.0):
                y = x.copy()
                y[k] += sgn * step
                fy = f(y)
                if fy < fx:
                    x, fx, improved = y, fy, True
                    break
        if not improved:
            step *= shrink
            if step < min_step:
                break
    return x, fx


def fit_dynamical(u, s, starts=None):
    """Fit alpha, gamma, t_on, t_off (beta = 1) to one gene's (u, s) cloud. Returns dict with the rates,
    the final squared error, and the latent time of every cell."""
    UV = np.c_[u, s]
    a0 = max(float(np.quantile(u, 0.98)), 1e-3) * 1.1
    if starts is None:
        starts = [(2.0, 3.0), (4.0, 4.0), (6.0, 2.0)]
    best = None
    for ton, toff in starts:
        for g0 in (0.4, 2.0):
            x0 = np.log([a0, g0, ton, toff])
            x, fx = pattern_search(lambda th: _loss(th, UV), x0)
            if best is None or fx < best[1]:
                best = (x, fx)
    a, g, ton, toff = np.exp(best[0])
    curve, times = model_curve(a, g, ton, toff)
    lat, _ = project(UV, curve, times)
    return {"alpha": float(a), "gamma": float(g), "t_on": float(ton), "t_off": float(toff), "sse": float(best[1]), "latent_time": lat}


def steady_state_gamma(u, s, q=0.05):
    hi = (s >= np.quantile(s, 1 - q)) | (u >= np.quantile(u, 1 - q))
    lo = (s <= np.quantile(s, q)) & (u <= np.quantile(u, q))
    m = hi | lo
    A = np.c_[s[m], np.ones(m.sum())]
    return float(np.linalg.lstsq(A, u[m], rcond=None)[0][0])


def simulate(alpha, gamma, t_on, t_off, n, rng, noise=0.03):
    """Cells at uniform random times on the loop (beta = 1), with additive noise; returns true time too."""
    curve, times = model_curve(alpha, gamma, t_on, t_off, n_grid=4000)
    t = rng.random(n) * (t_on + t_off)
    idx = np.searchsorted(times[:4000], np.minimum(t, t_on), side="left").clip(0, 3999)
    u1, s1 = curve[3999]
    ui, si = kinetics(alpha, 1.0, gamma, np.minimum(t, t_on))
    ur, sr = kinetics(0.0, 1.0, gamma, np.maximum(t - t_on, 0.0), u1, s1)
    on = t <= t_on
    u, s = np.where(on, ui, ur), np.where(on, si, sr)
    sc = max(u.max(), s.max())
    return t, np.maximum(u + rng.normal(0, noise * sc, n), 0), np.maximum(s + rng.normal(0, noise * sc, n), 0)


def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    return float(np.corrcoef(ra, rb)[0, 1])


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    alpha, gamma, t_on, t_off = 5.0, 0.5, 4.0, 6.0
    t, u, s = simulate(alpha, gamma, t_on, t_off, 300, rng)
    fit = fit_dynamical(u, s)
    g_ss = steady_state_gamma(u, s)
    return {
        "item": "065-rna-velocity-dynamical-model", "seed": seed, "n_cells": len(t),
        "true": {"alpha": alpha, "gamma": gamma, "t_on": t_on, "t_off": t_off},
        "dynamical_fit": {k: _r(fit[k]) for k in ("alpha", "gamma", "t_on", "t_off")},
        "relative_error_gamma_dynamical": _r(abs(fit["gamma"] / gamma - 1)),
        "relative_error_gamma_steady_state_line": _r(abs(g_ss / gamma - 1)),
        "spearman_latent_time_vs_true_time": _r(spearman(fit["latent_time"], t)),
        "fit_sse_over_noise_floor": _r(fit["sse"] / (len(t) * 2 * (0.03 * max(u.max(), s.max())) ** 2), 3),
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
