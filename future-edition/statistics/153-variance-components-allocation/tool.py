"""Toolkit 153: where does score variance come from? Truth-vs-seed components and run allocation.

A method's score varies because the truth sample varies (which specimen,
which held-out stage) and because the method is stochastic (seed). One-way
random-effects ANOVA on a truths x seeds pilot grid separates the two:
    y_ts = mu + a_t + e_ts,  Var(a) = s_t^2,  Var(e) = s_s^2
    SE(mean over T truths x S seeds) = sqrt(s_t^2 / T + s_s^2 / (T S)).
With a fixed budget, extra seeds stop helping once s_s^2/S << s_t^2; the
classic optimum is S* = sqrt(c_t s_s^2 / s_t^2) when a truth costs c_t runs.
"""
import argparse
import json
import math

import numpy as np


def variance_components(y):
    """y: (T truths, S seeds). Returns ANOVA estimates (s_t^2 truncated at 0)."""
    y = np.asarray(y, float)
    t, s = y.shape
    msb = s * y.mean(1).var(ddof=1)
    msw = y.var(1, ddof=1).mean()
    sig_t2 = max(0.0, (msb - msw) / s)
    return {"sigma_truth2": float(sig_t2), "sigma_seed2": float(msw),
            "icc": float(sig_t2 / (sig_t2 + msw)) if sig_t2 + msw > 0 else 0.0,
            "msb": float(msb), "msw": float(msw)}


def se_of_mean(sig_t2, sig_s2, n_truths, n_seeds):
    return math.sqrt(sig_t2 / n_truths + sig_s2 / (n_truths * n_seeds))


def best_allocation(budget, sig_t2, sig_s2, truth_cost=0.0):
    """Integer (T, S) minimising SE subject to T * (truth_cost + S) <= budget."""
    best = None
    for s in range(1, int(budget) + 1):
        t = int(budget // (truth_cost + s))
        if t < 1:
            break
        se = se_of_mean(sig_t2, sig_s2, t, s)
        if best is None or se < best[2] - 1e-15:
            best = (t, s, se)
    return {"truths": best[0], "seeds": best[1], "se": best[2],
            "continuous_optimum_seeds": math.sqrt(truth_cost * sig_s2 / sig_t2) if sig_t2 > 0 else float("inf")}


def simulate_grid(rng, n_truths, n_seeds, sigma_truth=1.5, sigma_seed=0.5, mu=70.0):
    a = rng.normal(0, sigma_truth, (n_truths, 1))
    return mu + a + rng.normal(0, sigma_seed, (n_truths, n_seeds))


def demo(seed=7, budget=48):
    rng = np.random.default_rng(seed)
    st, ss = 1.5, 0.5
    pilot = simulate_grid(rng, 6, 4, st, ss)
    vc = variance_components(pilot)
    r = lambda v: round(float(v), 4)
    allocs = []
    for t, s in ((2, 24), (4, 12), (8, 6), (12, 4), (24, 2), (48, 1)):
        sims = np.array([simulate_grid(rng, t, s, st, ss).mean() for _ in range(1500)])
        allocs.append({"truths": t, "seeds": s, "se_formula_true": r(se_of_mean(st ** 2, ss ** 2, t, s)),
                       "se_simulated": r(sims.std()),
                       "se_formula_pilot_estimates": r(se_of_mean(vc["sigma_truth2"], vc["sigma_seed2"], t, s))})
    b0 = best_allocation(budget, st ** 2, ss ** 2, 0.0)
    b4 = best_allocation(budget, ss ** 2 * 4, ss ** 2, 20.0)
    return {
        "true": {"sigma_truth": st, "sigma_seed": ss, "icc": r(st ** 2 / (st ** 2 + ss ** 2))},
        "pilot_6_truths_x_4_seeds": {"sigma_truth": r(math.sqrt(vc["sigma_truth2"])),
                                     "sigma_seed": r(math.sqrt(vc["sigma_seed2"])), "icc": r(vc["icc"])},
        "budget_runs": budget,
        "allocations": allocs,
        "best_when_truths_free": {k: r(v) for k, v in b0.items()},
        "best_when_truth_costs_20_runs_and_sigma_truth_1.0": {k: r(v) for k, v in b4.items()},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
