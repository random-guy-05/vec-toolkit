#!/usr/bin/env python3
"""Methods Kit 126: E-distance between perturbed populations with a permutation test.

The energy distance between two samples X (n cells) and Y (m cells) in any
Euclidean space (for example the top principal components) is

    E(X, Y) = 2 mean |x - y| - mean |x - x'| - mean |y - y'|.

It is zero only when the two distributions are identical, grows with both mean
shifts and changes in spread, and needs no cell pairing. A permutation test
(shuffle the population labels) gives a p-value without distributional
assumptions. This item implements the statistic, a vectorised permutation
test with the +1 rule, and checks them against closed forms.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def pairwise_euclidean(A, B):
    d2 = (A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None, :] - 2 * A @ B.T
    return np.sqrt(np.maximum(d2, 0.0))


def e_distance(X, Y):
    """V-statistic version (the diagonal zeros are included in the within-sample means),
    which is non-negative."""
    return float(2 * pairwise_euclidean(X, Y).mean() - pairwise_euclidean(X, X).mean()
                 - pairwise_euclidean(Y, Y).mean())


def e_test(X, Y, n_perm=499, rng=None):
    """Permutation test of equal distributions. Returns (E, p) with
    p = (1 + #{E_perm >= E_obs}) / (1 + n_perm)."""
    rng = rng or np.random.default_rng(0)
    n, m = len(X), len(Y)
    Z = np.vstack([X, Y])
    D = pairwise_euclidean(Z, Z)
    N = n + m
    U = np.zeros((n_perm + 1, N))
    U[0, :n] = 1.0
    for b in range(1, n_perm + 1):
        U[b, rng.permutation(N)[:n]] = 1.0
    V = 1.0 - U
    DU = U @ D
    DV = V @ D
    uu = (DU * U).sum(1) / n ** 2
    vv = (DV * V).sum(1) / m ** 2
    uv = (DU * V).sum(1) / (n * m)
    E = 2 * uv - uu - vv
    p = (1 + int(np.sum(E[1:] >= E[0] - 1e-12))) / (1 + n_perm)
    return float(E[0]), float(p)


def expected_abs_normal(mu, sd):
    """E|Z| for Z ~ N(mu, sd^2)."""
    a = mu / sd
    Phi = 0.5 * (1 + math.erf(a / math.sqrt(2)))
    return sd * math.sqrt(2 / math.pi) * math.exp(-a * a / 2) + mu * (2 * Phi - 1)


def e_distance_normal_1d(delta, sx=1.0, sy=1.0):
    """Population E-distance between N(0, sx^2) and N(delta, sy^2) in one dimension."""
    return (2 * expected_abs_normal(delta, math.hypot(sx, sy))
            - expected_abs_normal(0, math.sqrt(2) * sx) - expected_abs_normal(0, math.sqrt(2) * sy))


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    d = 10
    n = 150
    ctrl = rng.normal(0, 1, (n, d))
    rows = []
    for name, f in [("no effect", lambda x: x),
                    ("mean shift 0.3 in 3 dims", lambda x: x + np.r_[0.3, 0.3, 0.3, np.zeros(d - 3)]),
                    ("mean shift 0.6 in 3 dims", lambda x: x + np.r_[0.6, 0.6, 0.6, np.zeros(d - 3)]),
                    ("variance x1.5 in all dims", lambda x: x * 1.5)]:
        pert = f(rng.normal(0, 1, (n, d)))
        E, p = e_test(ctrl, pert, 499, rng)
        rows.append({"perturbation": name, "e_distance": _r(E), "p_value": _r(p, 4)})
    # sanity: the estimator against the exact 1D normal value
    x = rng.normal(0, 1, (3000, 1))
    y = rng.normal(0.5, 1, (3000, 1))
    return {"item": "126-e-distance-permutation-test", "seed": seed, "cells_per_population": n, "dims": d,
            "tests": rows,
            "check_1d_normal_shift_0.5": {"estimate_n3000": _r(e_distance(x, y)), "closed_form": _r(e_distance_normal_1d(0.5))}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
