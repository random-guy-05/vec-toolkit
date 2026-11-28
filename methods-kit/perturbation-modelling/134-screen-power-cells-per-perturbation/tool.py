#!/usr/bin/env python3
"""Methods Kit 134: power of a perturbation screen, cells per perturbation.

For one gene with mean count mu (per cell, at the screen's depth) and
negative-binomial dispersion phi, the log of a group's mean count has variance
about (1/mu + phi) / n over n cells. A Wald test of the log fold change lfc
between n perturbed cells (mean mu e^lfc) and r*n control cells (mean mu)
therefore has standard error

    se = sqrt((1/(mu e^lfc) + phi) / n + (1/mu + phi) / (r n))

and power  Phi(|lfc|/se - z) + Phi(-|lfc|/se - z),  z = z_{1 - alpha/2}.
Solving for n gives the cells per perturbation needed for a target power.
Testing many genes means a smaller alpha (here Bonferroni), which raises n.
The formula is checked against simulated negative-binomial screens.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=3):
    return float(round(float(x), d))


def norm_cdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p):
    """Inverse standard normal CDF by bisection on erf (accurate to ~1e-12)."""
    if not 0.0 < p < 1.0:
        raise ValueError("p must be in (0, 1)")
    lo, hi = -40.0, 40.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if norm_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _unit_var(lfc, mu, phi, ratio=1.0):
    """n * var(log fold change) for n perturbed and ratio*n control cells."""
    return (1.0 / (mu * math.exp(lfc)) + phi) + (1.0 / mu + phi) / ratio


def wald_se(n, lfc, mu, phi, ratio=1.0):
    """Standard error of log(mean_pert / mean_ctrl) with n perturbed and ratio*n control cells,
    where mu is the control mean and the perturbed mean is mu * exp(lfc)."""
    return math.sqrt(_unit_var(lfc, mu, phi, ratio) / n)


def power(n, lfc, mu, phi, alpha=0.05, ratio=1.0):
    """Two-sided power of the Wald test of the natural-log fold change lfc."""
    z = norm_ppf(1.0 - alpha / 2.0)
    s = abs(lfc) / wald_se(n, lfc, mu, phi, ratio)
    return norm_cdf(s - z) + norm_cdf(-s - z)


def cells_needed(lfc, mu, phi, alpha=0.05, target=0.8, ratio=1.0):
    """Smallest n (perturbed cells) whose power reaches `target`, ignoring the tiny opposite tail:
    n = (z_a + z_b)^2 * n var(lfc_hat) / lfc^2, rounded up."""
    za, zb = norm_ppf(1.0 - alpha / 2.0), norm_ppf(target)
    return int(math.ceil((za + zb) ** 2 * _unit_var(lfc, mu, phi, ratio) / lfc ** 2))


def rnbinom(rng, mu, phi, size):
    """Negative-binomial counts with mean mu and variance mu + phi mu^2 (gamma-Poisson)."""
    if phi <= 0:
        return rng.poisson(mu, size)
    lam = rng.gamma(1.0 / phi, mu * phi, size)
    return rng.poisson(lam)


def simulated_power(rng, n, lfc, mu, phi, alpha=0.05, ratio=1.0, reps=2000):
    """Fraction of simulated experiments where the Wald test rejects. Each experiment draws
    n perturbed and ratio*n control cells; se uses the moment-estimated dispersion."""
    n0 = int(round(ratio * n))
    z = norm_ppf(1.0 - alpha / 2.0)
    x1 = rnbinom(rng, mu * math.exp(lfc), phi, (reps, n)).astype(float)
    x0 = rnbinom(rng, mu, phi, (reps, n0)).astype(float)
    m1, m0 = x1.mean(1) + 1e-9, x0.mean(1) + 1e-9
    v1, v0 = x1.var(1, ddof=1), x0.var(1, ddof=1)
    # variance of log mean by the delta method: var(x) / (n m^2)
    se = np.sqrt(v1 / (n * m1 ** 2) + v0 / (n0 * m0 ** 2) + 1e-12)
    return float(np.mean(np.abs(np.log(m1 / m0)) / se > z))


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    phi, lfc = 0.2, math.log(1.5)
    n_genes_tested = 2000
    alpha_bonf = 0.05 / n_genes_tested
    rows = []
    for mu in (0.1, 0.5, 2.0):
        n_req = cells_needed(lfc, mu, phi, alpha=alpha_bonf)
        rows.append({"mean_umi_per_cell": mu,
                     "cells_needed_power_0.8_bonferroni": n_req,
                     "cells_needed_power_0.8_single_test": cells_needed(lfc, mu, phi, alpha=0.05),
                     "power_at_100_cells": _r(power(100, lfc, mu, phi, alpha=alpha_bonf))})
    checks = []
    for mu, n in ((0.5, 150), (2.0, 60), (0.5, 400)):
        checks.append({"mean_umi_per_cell": mu, "cells": n,
                       "power_formula": _r(power(n, lfc, mu, phi, alpha=0.05)),
                       "power_simulated": _r(simulated_power(rng, n, lfc, mu, phi, alpha=0.05, reps=2000))})
    ratio_rows = [{"control_to_perturbed_ratio": r, "cells_needed": cells_needed(lfc, 0.5, phi, alpha=alpha_bonf, ratio=r)}
                  for r in (1, 4, 20)]
    return {"item": "134-screen-power-cells-per-perturbation", "seed": seed,
            "setting": {"fold_change": 1.5, "dispersion_phi": phi, "genes_tested": n_genes_tested,
                        "bonferroni_alpha": alpha_bonf},
            "cells_per_perturbation_by_expression": rows,
            "formula_vs_simulation_alpha_0.05": checks,
            "more_control_cells_mean_0.5": ratio_rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
