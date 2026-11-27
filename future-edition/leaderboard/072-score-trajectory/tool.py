#!/usr/bin/env python3
"""Toolkit 072: model each team's score trajectory and flag steps it cannot explain.

Iterating teams usually improve with diminishing returns. Per team the item fits
    y(t) = a - b * exp(-t / tau)
(tau on a log grid, a and b by least squares for each tau), reports the fitted plateau a
and the forecast at the deadline, and runs a one-step-ahead check: fit on submissions
1..j-1, predict submission j, z = (y_j - prediction) / pooled noise sd. A z far above the
team's own noise marks a step change (new method, new data, or someone else's file).
A flag is a prompt to look, not a finding. Synthetic teams only.
"""
import argparse
import json

import numpy as np

WORDS = ("Aster", "Birch", "Cedar", "Dahlia", "Elm", "Fern", "Ginkgo", "Hazel",
         "Iris", "Juniper", "Kelp", "Larch")
TAU_GRID = np.geomspace(1.0, 60.0, 40)
DEADLINE = 30.0


def make_teams(seed, n_teams=10, noise=0.8):
    """{team: (times_days, scores)}; 'Leap-sim' gets a +6 level shift at ~70% of its run.
    Returns (teams, jump_index)."""
    rng = np.random.default_rng(seed)
    teams = {}
    for i in range(n_teams + 1):
        n = int(rng.integers(14, 26))
        t = np.sort(rng.uniform(0, DEADLINE, n))
        a, b, tau = rng.normal(70, 4), rng.uniform(5, 15), float(rng.choice(TAU_GRID[5:30]))
        y = a - b * np.exp(-t / tau) + rng.normal(0, noise, n)
        teams["Leap-sim" if i == n_teams else WORDS[i]] = [t, y]
    t, y = teams["Leap-sim"]
    j = int(0.7 * len(t))
    y[j:] += 6.0
    return {k: (v[0], np.round(v[1], 4)) for k, v in teams.items()}, j


def fit(t, y, grid=TAU_GRID):
    """Grid search over tau, least squares for (a, b). Returns a, b, tau, sse."""
    best = None
    for tau in grid:
        X = np.column_stack([np.ones_like(t), -np.exp(-t / tau)])
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
        sse = float(np.sum((X @ coef - y) ** 2))
        if best is None or sse < best[3]:
            best = (float(coef[0]), float(coef[1]), float(tau), sse)
    return best


def predict(params, t):
    a, b, tau, _ = params
    return a - b * np.exp(-np.asarray(t) / tau)


def pooled_noise_sd(teams):
    """Robust (MAD) sd of full-fit residuals pooled over all teams. Scorer and subsampling
    noise is largely common to everyone, and one team's ~15-25 points are too few to
    estimate its own noise once a 3-parameter curve has been fitted to the first few."""
    res = []
    for t, y in teams.values():
        res.extend(y - predict(fit(t, y), t))
    res = np.asarray(res)
    return float(1.4826 * np.median(np.abs(res - np.median(res))))


def one_step_flags(t, y, sd, min_fit=6, z_flag=4.0):
    """z_j = (y_j - prediction from fit on 1..j-1) / (sd * sqrt(1 + 3/j));
    the sqrt term is a rough allowance for parameter uncertainty with j points."""
    out = []
    for j in range(min_fit, len(t)):
        e = float(y[j] - predict(fit(t[:j], y[:j]), t[j]))
        z = e / (sd * np.sqrt(1 + 3.0 / j))
        if z >= z_flag:
            out.append({"index": j, "day": round(float(t[j]), 2), "z": round(z, 2)})
    return out


def run(seed=7):
    teams, jump = make_teams(seed)
    sd = pooled_noise_sd(teams)
    rows = []
    for name, (t, y) in teams.items():
        p = fit(t, y)
        flags = one_step_flags(t, y, sd)
        rows.append({"team": name, "n_subs": len(t), "best_so_far": float(y.max()),
                     "plateau_a": round(p[0], 2), "tau_days": round(p[2], 2),
                     "forecast_at_deadline": round(float(predict(p, DEADLINE)), 2),
                     "first_flag": flags[0] if flags else None, "n_flags": len(flags)})
    return {"seed": seed, "model": "a - b*exp(-t/tau)", "pooled_noise_sd": round(sd, 3),
            "true_noise_sd": 0.8, "teams": rows,
            "planted_jump": {"team": "Leap-sim", "index": jump}}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
