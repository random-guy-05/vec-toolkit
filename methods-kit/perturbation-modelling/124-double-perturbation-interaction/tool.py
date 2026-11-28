#!/usr/bin/env python3
"""Methods Kit 124: additive versus epistatic double perturbations, fitting the interaction term.

For a pair of perturbations A and B with measured effect vectors d_A, d_B and
d_AB (each relative to control, over genes), the additive null says
d_AB = d_A + d_B. A simple and informative generalisation is to regress the
double effect on the two single effects across genes:

    d_AB ~ c1 d_A + c2 d_B + residual.

(c1, c2) = (1, 1) is additivity, (1, 0) means A is epistatic over B, values
above one on both mean synergy, values between zero and one mean buffering,
and a large residual means the double does something neither single does.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=3):
    return float(round(float(x), d))


def fit_pair(dA, dB, dAB):
    """Least squares of dAB on [dA, dB] without intercept. Returns c1, c2, R^2
    (of the fit to dAB) and the residual vector."""
    M = np.column_stack([dA, dB])
    c, *_ = np.linalg.lstsq(M, dAB, rcond=None)
    res = dAB - M @ c
    r2 = 1.0 - (res ** 2).sum() / max((dAB ** 2).sum(), 1e-300)
    return float(c[0]), float(c[1]), float(r2), res


def bootstrap_se(dA, dB, dAB, n_boot=200, rng=None):
    """Bootstrap over genes: standard errors of c1 and c2."""
    rng = rng or np.random.default_rng(0)
    n = len(dA)
    cs = np.empty((n_boot, 2))
    for b in range(n_boot):
        i = rng.integers(0, n, n)
        cs[b] = fit_pair(dA[i], dB[i], dAB[i])[:2]
    return cs.std(0, ddof=1)


def interaction_magnitude(dA, dB, dAB):
    """||d_AB - (d_A + d_B)|| / ||d_A + d_B||: distance from the additive null."""
    s = dA + dB
    return float(np.linalg.norm(dAB - s) / np.linalg.norm(s))


def classify_pair(c1, c2, r2, tol=0.25, r2_min=0.85):
    if r2 < r2_min:
        return "neomorphic (new response)"
    near1 = lambda c: abs(c - 1) <= tol
    near0 = lambda c: abs(c) <= tol
    if near1(c1) and near1(c2):
        return "additive"
    if near1(c1) and near0(c2):
        return "A dominant"
    if near0(c1) and near1(c2):
        return "B dominant"
    if c1 > 1 + tol and c2 > 1 + tol:
        return "synergistic"
    if tol < c1 < 1 - tol and tol < c2 < 1 - tol:
        return "buffering"
    return "mixed"


def simulate_pair(rng, scenario, P=300, noise=0.05):
    """Single effects are sparse and overlap on part of their genes."""
    dA = np.zeros(P)
    dB = np.zeros(P)
    dA[:60] = rng.normal(0, 1, 60)
    dB[30:90] = rng.normal(0, 1, 60)
    if scenario == "additive":
        dAB = dA + dB
    elif scenario == "synergy":
        dAB = 1.6 * (dA + dB)
    elif scenario == "buffering":
        dAB = 0.5 * (dA + dB)
    elif scenario == "A dominant":
        dAB = dA.copy()
    elif scenario == "B dominant":
        dAB = dB.copy()
    elif scenario == "neomorphic":
        u = np.zeros(P)
        u[150:210] = rng.normal(0, 1.5, 60)
        dAB = dA + dB + u
    else:
        raise ValueError(scenario)
    obs = lambda v: v + rng.normal(0, noise, P)
    return obs(dA), obs(dB), obs(dAB)


SCENARIOS = ("additive", "synergy", "buffering", "A dominant", "B dominant", "neomorphic")


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    rows = []
    for sc in SCENARIOS:
        dA, dB, dAB = simulate_pair(rng, sc)
        c1, c2, r2, _ = fit_pair(dA, dB, dAB)
        se = bootstrap_se(dA, dB, dAB, rng=rng)
        rows.append({"scenario": sc, "c1": _r(c1), "c2": _r(c2), "se_c1": _r(se[0]), "se_c2": _r(se[1]),
                     "r2": _r(r2), "interaction_magnitude": _r(interaction_magnitude(dA, dB, dAB)),
                     "call": classify_pair(c1, c2, r2)})
    return {"item": "124-double-perturbation-interaction", "seed": seed, "n_genes": 300, "pairs": rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
