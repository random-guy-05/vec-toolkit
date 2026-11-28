#!/usr/bin/env python3
"""Methods Kit 068: unbalanced optimal transport with growth rates between time points.

Optimal transport couples cells at time t1 to cells at t2 with minimal total
squared displacement. Classic (balanced) transport forces every ancestor to
send out exactly its own mass, so it cannot represent a population in which
one state proliferates and another does not. The unbalanced version relaxes the
two marginal constraints with KL penalties of strength lambda; the amount of
mass an ancestor actually sends out, relative to its own mass, is then an
estimate of how many descendants it has (its growth). This item implements the
entropic unbalanced problem by log-domain scaling iterations with a separate
penalty on each side, and shows on a two-population example why the sides must
be treated differently: with equal penalties the recovered growth ratio is
pulled towards 1 (at best to roughly the square root of the true ratio, and
closer to 1 as the penalties grow), while keeping every observed descendant
fully used and letting ancestor mass float recovers it. Balanced
transport with normalised masses cannot see growth at all.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def lse(M, axis):
    m = M.max(axis=axis, keepdims=True)
    return (m + np.log(np.exp(M - m).sum(axis=axis, keepdims=True))).squeeze(axis)


def sq_cost(X, Y):
    return ((X[:, None, :] - Y[None, :, :]) ** 2).sum(2)


def unbalanced_sinkhorn(a, b, C, eps, lam_a, lam_b=None, n_iter=3000, tol=1e-10):
    """Minimise <pi, C> + eps KL(pi | 1) + lam_a KL(pi 1 | a) + lam_b KL(pi^T 1 | b) over pi >= 0
    (Chizat, Peyre, Schmitzer, Vialard 2018 scaling algorithm, in the log domain).
    lam_b defaults to lam_a. A penalty of np.inf on both sides gives balanced entropic transport
    (a and b must then have equal total mass); inf on one side fixes that marginal exactly.
    Returns the plan pi (n1, n2)."""
    lam_b = lam_a if lam_b is None else lam_b
    fa = 1.0 if np.isinf(lam_a) else lam_a / (lam_a + eps)
    fb = 1.0 if np.isinf(lam_b) else lam_b / (lam_b + eps)
    la, lb = np.log(a), np.log(b)
    lu = np.zeros(len(a))
    lv = np.zeros(len(b))
    L = -C / eps
    for _ in range(n_iter):
        lu_new = fa * (la - lse(L + lv[None, :], 1))
        lv_new = fb * (lb - lse(L.T + lu_new[None, :], 1))
        err = max(np.abs(lu_new - lu).max(), np.abs(lv_new - lv).max())
        lu, lv = lu_new, lv_new
        if err < tol:
            break
    return np.exp(lu[:, None] + L + lv[None, :])


def growth_from_plan(pi, a):
    """Estimated descendants per unit ancestor mass: row mass of the plan divided by the ancestor mass."""
    return pi.sum(1) / a


def two_population_data(n_a, n_b, growth_a, growth_b, rng, sd=0.3):
    """Two cell states in 2D at t1; at t2 each state has moved and has growth_x times as many cells."""
    A1 = rng.normal([0.0, 0.0], sd, (n_a, 2))
    B1 = rng.normal([3.0, 0.0], sd, (n_b, 2))
    A2 = rng.normal([0.5, 1.0], sd, (int(n_a * growth_a), 2))
    B2 = rng.normal([3.5, -1.0], sd, (int(n_b * growth_b), 2))
    return np.vstack([A1, B1]), np.vstack([A2, B2]), np.r_[np.zeros(n_a), np.ones(n_b)]


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X1, X2, lab = two_population_data(150, 150, 3.0, 1.0, rng)
    n1, n2 = len(X1), len(X2)
    C = sq_cost(X1, X2)
    C = C / np.median(C)
    a = np.full(n1, 1.0 / n1)
    b = np.full(n2, 1.0 / n1)            # each t2 cell weighs as much as one t1 cell
    out = {"item": "068-unbalanced-ot-growth", "seed": seed, "n_t1": n1, "n_t2": n2,
           "true_growth_ratio_A_over_B": 3.0}
    eps = 0.05
    for name, pairs in (("equal_penalties", [(1.0, 1.0), (10.0, 10.0)]),
                        ("descendants_fixed_ancestors_free", [(1.0, 100.0), (0.1, 100.0), (0.01, 100.0)])):
        rows = {}
        for la, lb in pairs:
            pi = unbalanced_sinkhorn(a, b, C, eps, la, lb)
            g = growth_from_plan(pi, a)
            rows["lam_ancestors_%g_lam_descendants_%g" % (la, lb)] = {
                "growth_A": _r(g[lab == 0].mean()), "growth_B": _r(g[lab == 1].mean()),
                "ratio_A_over_B": _r(g[lab == 0].mean() / g[lab == 1].mean()),
            }
        out[name] = rows
    bn = np.full(n2, 1.0 / n2)           # balanced: both marginals normalised to total mass 1
    pib = unbalanced_sinkhorn(a, bn, C, eps, np.inf)
    gb = growth_from_plan(pib, a)
    out["balanced_with_normalised_masses"] = {
        "ratio_A_over_B": _r(gb[lab == 0].mean() / gb[lab == 1].mean()),
        "max_row_marginal_error": _r(np.abs(pib.sum(1) - a).max(), 10),
    }
    # the single-pair closed form
    aa, bb, cc, ee, la, lb = 0.5, 2.0, 0.7, 0.1, 2.0, 3.0
    x = unbalanced_sinkhorn(np.array([aa]), np.array([bb]), np.array([[cc]]), ee, la, lb)[0, 0]
    out["single_pair_check"] = {"solver": _r(x, 10),
                                "closed_form": _r(np.exp((la * np.log(aa) + lb * np.log(bb) - cc) / (ee + la + lb)), 10)}
    # with equal penalties and zero cost the plan mass is the geometric mean sqrt(a b)
    x = unbalanced_sinkhorn(np.array([0.5]), np.array([2.0]), np.array([[0.0]]), 0.3, 5.0)[0, 0]
    out["equal_penalties_single_pair_mass_vs_sqrt_ab"] = {"solver": _r(x, 4), "sqrt_ab": _r(np.sqrt(0.5 * 2.0), 4)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
