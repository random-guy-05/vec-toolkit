#!/usr/bin/env python3
"""Methods Kit 149: repressilator oscillations and parameter sensitivity (teach).

Three genes repress each other in a ring: gene 0 represses gene 1, gene 1 represses gene 2, gene 2
represses gene 0. A protein-only, dimensionless model is
    dx_i/dt = alpha / (1 + x_{i-1}^n) - x_i      (indices mod 3, protein lifetime = 1).
An odd ring of repressors is a delayed negative feedback loop, so it can oscillate. This item
derives the exact stability boundary of the symmetric state (a Hopf bifurcation), checks it by
simulation, and measures how the oscillation amplitude and period change with the production
rate alpha and the repression steepness n. It is a model for clocks in development, such as
segmentation oscillators, not a model of any particular one.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return None if x is None else float(round(float(x), d))


def rhs(x, alpha, n):
    return alpha / (1.0 + np.roll(x, 1) ** n) - x


def rk4(x0, alpha, n, t_end, dt=0.05):
    """Returns times and a (steps+1, 3) trajectory."""
    steps = int(round(t_end / dt))
    x = np.array(x0, float)
    traj = np.empty((steps + 1, 3))
    traj[0] = x
    for s in range(steps):
        k1 = rhs(x, alpha, n)
        k2 = rhs(x + 0.5 * dt * k1, alpha, n)
        k3 = rhs(x + 0.5 * dt * k2, alpha, n)
        k4 = rhs(x + dt * k3, alpha, n)
        x = x + dt / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
        traj[s + 1] = x
    return np.arange(steps + 1) * dt, traj


def symmetric_fixed_point(alpha, n):
    """Root of x (1 + x^n) = alpha by bisection."""
    lo, hi = 0.0, alpha
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if mid * (1 + mid ** n) < alpha:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def loop_gain(alpha, n):
    """s = n x^n / (1 + x^n) at the symmetric fixed point, the strength of one repression step."""
    x = symmetric_fixed_point(alpha, n)
    return n * x ** n / (1 + x ** n)


def eigenvalues_symmetric(alpha, n):
    """Exact eigenvalues -1 - s w^k of the Jacobian, with w the cube roots of unity."""
    s = loop_gain(alpha, n)
    w = np.exp(2j * np.pi * np.arange(3) / 3)
    return -1.0 - s * w


def hopf_alpha(n):
    """Production rate at which the symmetric state loses stability (needs n > 2).

    The complex pair has real part -1 + s/2, so the boundary is s = 2, i.e. x^n = 2 / (n - 2),
    and alpha_c = x_c (1 + x_c^n). For n <= 2 the symmetric state is stable for every alpha.
    """
    if n <= 2:
        return None
    xc = (2.0 / (n - 2.0)) ** (1.0 / n)
    return xc * (1.0 + xc ** n)


def hopf_period(n):
    """Linear prediction of the period at onset: the imaginary part is s sqrt(3)/2 = sqrt(3)."""
    return 2 * np.pi / np.sqrt(3.0)


def measure(alpha, n, t_end=300.0, dt=0.05, kick=0.2):
    """Simulate from a perturbed symmetric state; return (amplitude, period) over the second half.

    Amplitude is half the peak-to-trough range of gene 0; it is reported as 0 below 1e-4 and the
    period (mean spacing of upward mean-crossings) is None when there are too few crossings.
    """
    x0 = np.full(3, symmetric_fixed_point(alpha, n)) * np.array([1 + kick, 1.0, 1.0])
    t, tr = rk4(x0, alpha, n, t_end, dt)
    h = len(t) // 2
    y = tr[h:, 0]
    amp = 0.5 * (y.max() - y.min())
    if amp < 1e-4:
        return 0.0, None
    m = y.mean()
    up = np.nonzero((y[:-1] < m) & (y[1:] >= m))[0]
    if len(up) < 3:
        return amp, None
    tc = t[h:][up] + dt * (m - y[up]) / (y[up + 1] - y[up])
    return amp, float(np.mean(np.diff(tc)))


def peak_phases(alpha, n, t_end=300.0, dt=0.05):
    """Phase lags of genes 1 and 2 behind gene 0, as fractions of the period (in [0, 1))."""
    x0 = np.full(3, symmetric_fixed_point(alpha, n)) * np.array([1.2, 1.0, 1.0])
    t, tr = rk4(x0, alpha, n, t_end, dt)
    _, T = measure(alpha, n, t_end, dt)
    h = len(t) // 2
    seg = tr[h:h + int(round(T / dt))]            # exactly one period
    pk = np.argmax(seg, axis=0)
    return [((pk[i] - pk[0]) * dt / T) % 1.0 for i in (1, 2)]


def run_demo(seed=7):
    n = 3.0
    ac = hopf_alpha(n)
    xs = symmetric_fixed_point(ac, n)
    ev = eigenvalues_symmetric(ac, n)
    out = {"item": "149-repressilator-oscillations-parameter-sensitivity", "seed": seed,
           "n": n, "alpha_critical_closed_form": _r(ac),
           "symmetric_state_at_critical": _r(xs),
           "eigenvalue_real_part_at_critical": _r(max(ev.real), 10),
           "predicted_period_at_onset": _r(hopf_period(n))}
    rows = {}
    for mult in (0.8, 0.95, 1.05, 1.3, 2.0, 4.0):
        amp, per = measure(mult * ac, n, t_end=600.0 if mult < 1.2 else 300.0)
        rows["alpha=%.2f x critical" % mult] = {"amplitude": _r(amp), "period": _r(per, 3)}
    out["n=3_sweep_over_alpha"] = rows
    steep = {}
    for nn in (2.0, 3.0, 4.0, 6.0):
        a_c = hopf_alpha(nn)
        a_test = 50.0 if a_c is None else 1.5 * a_c
        amp, per = measure(a_test, nn)
        steep["n=%.0f" % nn] = {"alpha_critical": _r(a_c), "alpha_tested": _r(a_test, 3),
                                "amplitude": _r(amp), "period": _r(per, 3)}
    out["effect_of_steepness"] = steep
    a1, a2 = 1.5 * ac, 1.5 * ac * 1.02
    (am1, p1), (am2, p2) = measure(a1, n), measure(a2, n)
    out["elasticity_at_1.5_critical"] = {"d_ln_period_d_ln_alpha": _r(np.log(p2 / p1) / np.log(1.02), 3),
                                         "d_ln_amplitude_d_ln_alpha": _r(np.log(am2 / am1) / np.log(1.02), 3)}
    out["phase_lag_of_genes_1_and_2_behind_gene_0_in_periods"] = [_r(v, 3) for v in peak_phases(1.5 * ac, n)]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
