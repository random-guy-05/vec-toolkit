#!/usr/bin/env python3
"""Methods Kit 172: pattern scaling with tissue size, the expansion-repression model.

A morphogen M is held at M0 at x = 0, diffuses (D_M) and is degraded at a
rate k / (1 + E / K_E). The expander E is produced where M is low,
beta / (1 + (M / theta)^h), diffuses fast (D_E) and is degraded slowly
(delta_E). Because E widens the M gradient, and E keeps rising while any
part of the tissue is far from M, the loop acts like integral feedback: at
steady state with small delta_E the far end must sit near M(L) = theta. That
fixes L / lambda_eff = acosh(M0 / theta), so the decay length grows in
proportion to L and every read-out threshold lands at the same fraction of L.

Numerics: 1D grid with n intervals, both species advanced by implicit
(backward) Euler in diffusion and decay, with the coupling terms taken from
the latest values (semi-implicit). Each linear step is unconditionally stable,
so dt is chosen for accuracy, not stability; convergence is checked with the
relative change per unit time.

Toy model after Ben-Zvi and Barkai (PNAS 2010). All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


DEFAULTS = dict(D_M=1.0, k=1.0, M0=1.0, K_E=1.0, D_E=50.0, beta=1.0, theta=0.05, h=32, delta_E=3e-4)


def _laplacian_neumann(n, dx):
    """(n+1) x (n+1) second-difference matrix with no flux at both ends (ghost nodes)."""
    T = np.diag(np.full(n + 1, -2.0)) + np.diag(np.ones(n), 1) + np.diag(np.ones(n), -1)
    T[0, 1] = 2.0
    T[-1, -2] = 2.0
    return T / dx ** 2


def simulate(L, p=None, expander=True, n=80, dt=0.5, t_max=8000.0, tol=1e-7, E_init=None):
    """Run to steady state. Returns dict with x, M, E, t, converged.

    M: Dirichlet M(0) = M0, no flux at L. E: no flux at both ends.
    Steady state is declared when max |dM|/dt and max |dE|/dt / (1 + max E)
    both fall below tol.
    """
    p = dict(DEFAULTS, **(p or {}))
    dx = L / n
    x = np.linspace(0.0, L, n + 1)
    Lap = _laplacian_neumann(n, dx)
    I = np.eye(n + 1)
    A_E = I - dt * p["D_E"] * Lap + dt * p["delta_E"] * I
    M = p["M0"] * np.exp(-x / math.sqrt(p["D_M"] / p["k"]))
    E = np.zeros(n + 1) if E_init is None else np.array(E_init, float) * np.ones(n + 1)
    t, converged = 0.0, False
    while t < t_max:
        kd = p["k"] / (1.0 + E / p["K_E"])
        A_M = I - dt * p["D_M"] * Lap + dt * np.diag(kd)
        A_M[0, :] = 0.0
        A_M[0, 0] = 1.0
        rhs = M.copy()
        rhs[0] = p["M0"]
        M_new = np.linalg.solve(A_M, rhs)
        if expander:
            prod = p["beta"] / (1.0 + (np.maximum(M_new, 0.0) / p["theta"]) ** p["h"])
            E_new = np.linalg.solve(A_E, E + dt * prod)
        else:
            E_new = E
        t += dt
        dM = np.max(np.abs(M_new - M)) / dt
        dE = np.max(np.abs(E_new - E)) / dt / (1.0 + np.max(np.abs(E_new)))
        M, E = M_new, E_new
        if dM < tol and dE < tol:
            converged = True
            break
    return {"x": x, "M": M, "E": E, "t": t, "converged": converged}


def threshold_position(x, c, theta):
    """First position where a decreasing profile c falls to theta (NaN if never)."""
    if c[-1] > theta:
        return float("nan")
    return float(np.interp(-np.log(theta), -np.log(np.maximum(c, 1e-300)), x))


def ideal_fraction(M0, theta, theta_r):
    """Perfect-scaling prediction for the read-out position x_r / L.

    With M(L) = theta and uniform E the profile is M0 cosh(c (1 - u)) / cosh(c),
    c = acosh(M0 / theta); solving M = theta_r gives u = 1 - acosh(theta_r / theta) / c.
    """
    return 1.0 - math.acosh(theta_r / theta) / math.acosh(M0 / theta)


def minimum_scaling_length(p=None):
    """Smallest L that can scale: lambda cannot drop below sqrt(D_M / k) (E >= 0)."""
    p = dict(DEFAULTS, **(p or {}))
    return math.sqrt(p["D_M"] / p["k"]) * math.acosh(p["M0"] / p["theta"])


def effective_lambda(res, p=None):
    p = dict(DEFAULTS, **(p or {}))
    return math.sqrt(p["D_M"] * (1.0 + float(np.mean(res["E"])) / p["K_E"]) / p["k"])


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    p = dict(DEFAULTS)
    theta_r = 0.3
    Ls = (5.0, 10.0, 20.0, 40.0)
    out = {"item": "172-expansion-repression-scaling", "seed": seed, "parameters": p, "readout_threshold": theta_r,
           "ideal_readout_fraction": _r(ideal_fraction(p["M0"], p["theta"], theta_r)),
           "minimum_scaling_length": _r(minimum_scaling_length(p), 3), "numerics": {"n": 80, "dt": 0.5}}
    rows, fr_on, fr_off = {}, [], []
    for L in Ls:
        on = simulate(L, p, True)
        off = simulate(L, p, False)
        f_on = threshold_position(on["x"], on["M"], theta_r) / L
        f_off = threshold_position(off["x"], off["M"], theta_r) / L
        fr_on.append(f_on)
        fr_off.append(f_off)
        rows["L=%g" % L] = {"readout_fraction_with_expander": _r(f_on), "readout_fraction_without": _r(f_off),
                            "M_at_far_end_over_theta": _r(on["M"][-1] / p["theta"], 3),
                            "lambda_eff": _r(effective_lambda(on, p), 3), "lambda_eff_over_L": _r(effective_lambda(on, p) / L),
                            "mean_E": _r(np.mean(on["E"]), 3), "time_to_steady": _r(on["t"], 1),
                            "converged": bool(on["converged"] and off["converged"])}
    out["by_tissue_length"] = rows
    out["readout_fraction_range_with_expander"] = _r(max(fr_on) - min(fr_on))
    out["readout_fraction_range_without"] = _r(max(fr_off) - min(fr_off))

    dep = {}
    for dE in (3e-4, 3e-3, 3e-2):
        f = [threshold_position(r["x"], r["M"], theta_r) / L
             for L, r in ((L, simulate(L, dict(p, delta_E=dE), True)) for L in (10.0, 40.0))]
        dep["delta_E=%g" % dE] = {"fraction_L10": _r(f[0]), "fraction_L40": _r(f[1]), "difference": _r(f[1] - f[0])}
    out["leaky_expander_breaks_scaling"] = dep

    E0 = rng.uniform(0.0, 50.0, 3)
    finals = [simulate(20.0, p, True, E_init=e)["M"] for e in E0]
    out["independent_of_initial_expander_L20"] = {
        "initial_E_values": [_r(e, 2) for e in E0],
        "max_abs_difference_in_final_M": _r(max(np.max(np.abs(f - finals[0])) for f in finals), 9)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
