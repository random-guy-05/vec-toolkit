"""Truth-collection planning: more cells or more specimens for a reliable ranking?

Score = squared error between a team's predicted mean profile and the truth mean profile.
The truth mean deviates from the population mean by specimen effects (sd tau per gene,
shrinks only with the number of specimens S) and cell sampling noise (sd sigma, shrinks
with S*n cells). Ranking reliability is the Kendall tau between team rankings on two
independent truth collections of the same design.
"""
import argparse
import json

import numpy as np


def kendall_tau(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    i, j = np.triu_indices(len(a), 1)
    sa, sb = np.sign(a[i] - a[j]), np.sign(b[i] - b[j])
    return float((sa * sb).sum() / len(i))


def truth_mean_var(S, n, tau, sigma):
    """Per-gene variance of the pooled truth mean: tau^2/S + sigma^2/(S n)."""
    return tau ** 2 / S + sigma ** 2 / (S * n)


def reliability(S, n, rng, n_teams=12, d=30, tau=0.15, sigma=1.0, bias_sd=0.3, reps=300):
    sd = np.sqrt(truth_mean_var(S, n, tau, sigma))
    taus = []
    for _ in range(reps):
        b = rng.normal(0, bias_sd, (n_teams, d))
        ea, eb = rng.normal(0, sd, d), rng.normal(0, sd, d)       # exact in distribution
        taus.append(kendall_tau(((b - ea) ** 2).sum(1), ((b - eb) ** 2).sum(1)))
    return float(np.mean(taus))


def run_demo(seed, budget=4000):
    rng = np.random.default_rng(seed)
    one_specimen = {str(n): round(reliability(1, n, rng), 3) for n in (250, 1000, 4000, 16000)}
    fixed_budget = {f"S={S},n={budget // S}": round(reliability(S, budget // S, rng), 3) for S in (1, 2, 4, 8)}
    return {"tau_specimen_sd": 0.15, "sigma_cell_sd": 1.0, "cell_budget": budget,
            "reliability_one_specimen_vs_cells": one_specimen,
            "reliability_fixed_budget_vs_specimens": fixed_budget,
            "variance_floor_one_specimen": round(truth_mean_var(1, 10 ** 9, 0.15, 1.0), 5)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
