"""Toolkit 160: factorial ablations. Test several method choices together, not one at a time.

With k on/off choices in a pipeline (say: coherence smoothing, depth matching,
cell-type reweighting, a geometry tweak), the common habit is one-at-a-time
(OAT): switch each choice on from a baseline and keep it if the score rises.
OAT cannot see interactions, so it can reject two choices that only help
together. A 2^k full factorial with the same number of runs estimates every
main effect from all runs (SE = 2 sigma / sqrt(N)) and also estimates the
interactions.
"""
import argparse
import itertools
import json

import numpy as np

FACTORS = ("A", "B", "C", "D")
# true model in +/-1 coding: y = mu + sum beta_j x_j + beta_AB x_A x_B + noise
TRUE = {"mu": 70.0, "A": 0.15, "B": 0.15, "C": 0.10, "D": -0.20, "A:B": 0.30}


def full_factorial(k):
    """(2^k, k) design in +/-1 coding, standard order."""
    return np.array(list(itertools.product((-1.0, 1.0), repeat=k)))


def model_matrix(design, order=2):
    """Intercept, main effects and all interactions up to `order`. Returns (X, names)."""
    k = design.shape[1]
    cols, names = [np.ones(len(design))], ["mu"]
    for r in range(1, order + 1):
        for combo in itertools.combinations(range(k), r):
            cols.append(np.prod(design[:, combo], axis=1))
            names.append(":".join(FACTORS[i] if k <= len(FACTORS) else f"x{i}" for i in combo))
    return np.column_stack(cols), names


def true_response(design, truth=TRUE):
    X, names = model_matrix(design, 2)
    beta = np.array([truth.get(n, 0.0) for n in names])
    return X @ beta


def fit_coefficients(design, y, order=2):
    X, names = model_matrix(design, order)
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    return dict(zip(names, coef))


def factorial_choice(design, y):
    """Pick the configuration maximising the fitted main-effect + 2-way model."""
    coef = fit_coefficients(design, y, 2)
    cand = full_factorial(design.shape[1])
    X, names = model_matrix(cand, 2)
    return cand[int(np.argmax(X @ np.array([coef[n] for n in names])))], coef


def oat_choice(rng, k, reps, sigma, truth=TRUE):
    """One-at-a-time from the all-off baseline; keep each choice whose mean beats baseline."""
    base = -np.ones(k)
    yb = true_response(base[None, :], truth)[0] + rng.normal(0, sigma, reps).mean()
    choice, effects = base.copy(), {}
    for j in range(k):
        cfg = base.copy()
        cfg[j] = 1.0
        yj = true_response(cfg[None, :], truth)[0] + rng.normal(0, sigma, reps).mean()
        effects[FACTORS[j]] = yj - yb
        if yj > yb:
            choice[j] = 1.0
    return choice, effects


def compare(rng, sims=500, sigma=0.6, k=4):
    """Budget 16 runs: full 2^4 factorial once vs OAT with 5 configs x 3 reps (15 runs)."""
    design = full_factorial(k)
    all_cfg = full_factorial(k)
    vals = true_response(all_cfg)
    best_val = vals.max()
    out = {"factorial": [], "oat": []}
    ab = []
    for _ in range(sims):
        y = true_response(design) + rng.normal(0, sigma, len(design))
        c_f, coef = factorial_choice(design, y)
        c_o, _ = oat_choice(rng, k, 3, sigma)
        ab.append(coef["A:B"])
        for name, c in (("factorial", c_f), ("oat", c_o)):
            v = true_response(c[None, :])[0]
            out[name].append((v >= best_val - 1e-12, best_val - v))
    res = {n: {"p_pick_true_best": float(np.mean([a for a, _ in v])),
               "mean_regret": float(np.mean([b for _, b in v]))} for n, v in out.items()}
    res["ab_interaction_estimate_mean"] = float(np.mean(ab))
    res["ab_interaction_estimate_sd"] = float(np.std(ab))
    return res


def demo(seed=7, sigma=0.6):
    rng = np.random.default_rng(seed)
    design = full_factorial(4)
    y = true_response(design) + rng.normal(0, sigma, 16)
    coef = fit_coefficients(design, y)
    _, oat_eff = oat_choice(rng, 4, 3, sigma)
    vals = true_response(design)
    r = lambda v: round(float(v), 4)
    return {
        "true_coefficients_pm1_coding": TRUE,
        "noise_sd": sigma, "budget_runs": 16,
        "true_best_config": "".join("+" if v > 0 else "-" for v in design[int(np.argmax(vals))]),
        "true_gain_best_vs_baseline": r(vals.max() - vals[0]),
        "one_factorial_run": {"fitted": {k: r(v) for k, v in coef.items() if k != "mu" and (":" not in k or k == "A:B")},
                              "se_per_coefficient": r(sigma / 4.0)},
        "one_oat_run_effects_vs_baseline": {k: r(v) for k, v in oat_eff.items()},
        "oat_expected_effect_A_from_baseline": r(2 * (TRUE["A"] - TRUE["A:B"])),
        "over_500_sims": {k: (r(v) if isinstance(v, float) else {kk: r(vv) for kk, vv in v.items()})
                          for k, v in compare(rng, sigma=sigma).items()},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
