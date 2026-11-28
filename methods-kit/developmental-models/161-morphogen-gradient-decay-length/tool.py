#!/usr/bin/env python3
"""Methods Kit 161: morphogen gradients from diffusion and degradation.

A localised source, diffusion with coefficient D and first-order degradation
with rate k give, at steady state, an exponential gradient with decay length
lambda = sqrt(D / k). This item solves the 1D reaction-diffusion equation
numerically (a linear solve for the steady state and an explicit time stepper
for the approach to it), checks both against closed forms, and shows the two
facts a modeller needs most: where a threshold concentration sits moves by
lambda * ln(f) when the source changes by a factor f, and a gradient only
scales with tissue length L if lambda is tied to L (here through k ~ 1/L^2).

Toy model: one species, linear degradation, a fixed concentration at x = 0
and no flux at x = L. All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def decay_length(D, k):
    """lambda = sqrt(D / k)."""
    return math.sqrt(D / k)


def steady_state_numeric(D, k, c0, L, n):
    """Steady state of D c'' - k c = 0 on [0, L].

    Nodes x_j = j dx (j = 0..n), c(0) = c0, no flux at x = L (ghost node
    c_{n+1} = c_{n-1}). Second-order finite differences, one tridiagonal solve.
    """
    dx = L / n
    a = D / dx ** 2
    A = np.diag(np.full(n, -2 * a - k)) + np.diag(np.full(n - 1, a), 1) + np.diag(np.full(n - 1, a), -1)
    A[-1, -2] = 2 * a
    b = np.zeros(n)
    b[0] = -a * c0
    x = np.linspace(0.0, L, n + 1)
    return x, np.concatenate([[c0], np.linalg.solve(A, b)])


def steady_state_analytic(x, D, k, c0, L):
    """c0 cosh((L - x) / lambda) / cosh(L / lambda)."""
    lam = decay_length(D, k)
    return c0 * np.cosh((L - x) / lam) / np.cosh(L / lam)


def explicit_simulation(D, k, c0, L, n, t_end, cfl=0.25):
    """Forward Euler in time, centred differences in space, from c = 0.

    Stable if dt <= 2 / (4 D / dx^2 + k); we use dt = cfl * dx^2 / D with
    cfl = 0.25 (the diffusive limit alone is cfl = 0.5) and also dt <= 0.5 / k.
    dt is shrunk slightly so the run ends exactly at t_end.
    """
    dx = L / n
    dt0 = min(cfl * dx ** 2 / D, 0.5 / k)
    steps = int(math.ceil(t_end / dt0))
    dt = t_end / steps
    c = np.zeros(n + 1)
    c[0] = c0
    for _ in range(steps):
        lap = np.empty_like(c)
        lap[1:-1] = c[2:] - 2 * c[1:-1] + c[:-2]
        lap[-1] = 2 * (c[-2] - c[-1])
        c[1:] += dt * (D * lap[1:] / dx ** 2 - k * c[1:])
        c[0] = c0
        if not np.all(np.isfinite(c)) or np.max(np.abs(c)) > 1e6 * c0:
            break
    return np.linspace(0.0, L, n + 1), c, steps, dt


def transient_analytic(x, t, D, k, c0):
    """Semi-infinite domain, c(0, t) = c0 switched on at t = 0, c(x, 0) = 0:
    c = c0/2 [exp(-x/lam) erfc(x / (2 sqrt(D t)) - sqrt(k t))
              + exp(+x/lam) erfc(x / (2 sqrt(D t)) + sqrt(k t))]."""
    lam = decay_length(D, k)
    erfc = np.vectorize(math.erfc)
    s = x / (2 * math.sqrt(D * t))
    return 0.5 * c0 * (np.exp(-x / lam) * erfc(s - math.sqrt(k * t)) + np.exp(x / lam) * erfc(s + math.sqrt(k * t)))


def fit_decay_length(x, c, xmin, xmax):
    """Least-squares line through ln c over [xmin, xmax]; lambda = -1 / slope."""
    m = (x >= xmin) & (x <= xmax) & (c > 0)
    slope, icpt = np.polyfit(x[m], np.log(c[m]), 1)
    return -1.0 / slope, float(np.exp(icpt))


def threshold_position(x, c, theta):
    """Position where a monotonically decreasing profile crosses theta."""
    return float(np.interp(-np.log(theta), -np.log(c), x))


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    D, k, c0 = 20.0, 0.02, 100.0                 # um^2/s, 1/s, arbitrary units: lambda ~ 31.6 um
    lam = decay_length(D, k)
    L = 12 * lam
    out = {"item": "161-morphogen-gradient-decay-length", "seed": seed,
           "D_um2_per_s": D, "k_per_s": k, "lambda_theory_um": _r(lam, 3)}

    errs = {}
    for n in (60, 120, 240, 480):
        x, c = steady_state_numeric(D, k, c0, L, n)
        errs[str(n)] = _r(np.max(np.abs(c - steady_state_analytic(x, D, k, c0, L))) / c0, 8)
    x, c = steady_state_numeric(D, k, c0, L, 480)
    lam_fit, _ = fit_decay_length(x, c, 0.3 * lam, 5 * lam)
    out["steady_state"] = {"max_rel_error_vs_cosh_by_n": errs, "lambda_fitted_um": _r(lam_fit, 3)}

    t_end = 8.0 / k
    xe, ce, steps, dt = explicit_simulation(D, k, c0, L, 240, t_end)
    xs, cs = steady_state_numeric(D, k, c0, L, 240)
    out["explicit_time_stepping"] = {
        "t_end_s": _r(t_end, 1), "steps": steps, "dt_s": _r(dt, 5),
        "dt_limit_s": _r(2.0 / (4 * D / (L / 240) ** 2 + k), 5),
        "max_abs_diff_from_steady_over_c0": _r(np.max(np.abs(ce - cs)) / c0, 6),
        "stays_within_0_and_c0": bool(ce.min() >= -1e-12 and ce.max() <= c0 + 1e-9)}

    t1 = 2.0 / k
    xt, ct, _, _ = explicit_simulation(D, k, c0, L, 240, t1)
    out["transient_vs_closed_form"] = {
        "t_s": _r(t1, 1),
        "max_abs_diff_over_c0": _r(np.max(np.abs(ct - transient_analytic(xt, t1, D, k, c0))) / c0, 5)}

    theta = 10.0
    shifts = {}
    for f in (0.5, 2.0, 4.0):
        xa = threshold_position(x, c, theta)
        xb = threshold_position(*steady_state_numeric(D, k, f * c0, L, 480), theta)
        shifts["source_x%g" % f] = {"numeric_shift_um": _r(xb - xa, 3), "lambda_ln_f_um": _r(lam * math.log(f), 3)}
    out["threshold_shift_when_source_changes"] = shifts

    rows = {}
    for scale in (0.5, 1.0, 2.0):
        Ls = 12 * lam * scale
        xf, cf = steady_state_numeric(D, k, c0, Ls, 400)                    # same k
        ks = D * (1.0 / (lam * scale)) ** 2                                  # k ~ 1 / L^2
        xg, cg = steady_state_numeric(D, ks, c0, Ls, 400)
        rows["L=%.0f_um" % Ls] = {"threshold_position_over_L_fixed_k": _r(threshold_position(xf, cf, theta) / Ls, 4),
                                 "threshold_position_over_L_k_prop_1_over_L2": _r(threshold_position(xg, cg, theta) / Ls, 4)}
    out["scaling_with_tissue_length"] = rows

    lams = []
    for _ in range(200):
        noisy = c * np.exp(rng.normal(0, 0.1, c.shape))
        lams.append(fit_decay_length(x, noisy, 0.3 * lam, 5 * lam)[0])
    out["noisy_profiles_10pct_lognormal"] = {"n": 200, "mean_fitted_lambda_um": _r(np.mean(lams), 3),
                                              "sd_fitted_lambda_um": _r(np.std(lams, ddof=1), 3)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
