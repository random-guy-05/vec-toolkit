#!/usr/bin/env python3
"""Toolkit 073: a team's best row is inflated by how many times it submitted.

A board that shows each team's best of k noisy submissions rewards volume: with
submission-to-submission noise sigma, the expected best of k equal-quality files is
mu + sigma * e_k, where e_k = E[max of k standard normals]
    e_k = integral x * k * phi(x) * Phi(x)^(k-1) dx    (e_1 = 0, e_2 = 1/sqrt(pi)).
The item estimates sigma from within-team spread, subtracts sigma * e_k from each best,
and checks on synthetic teams (known true quality) whether the corrected order is closer
to the truth than the raw board.
"""
import argparse
import json
import math

import numpy as np

WORDS = ("Aster", "Birch", "Cedar", "Dahlia", "Elm", "Fern", "Ginkgo", "Hazel", "Iris",
         "Juniper", "Kelp", "Larch", "Maple", "Nettle", "Olive", "Poppy", "Quince", "Rowan")


def expected_max_normal(k, lo=-9.0, hi=9.0, n=20001):
    """E[max of k iid N(0,1)] by trapezoid integration of x * k * phi * Phi^(k-1)."""
    x = np.linspace(lo, hi, n)
    phi = np.exp(-x * x / 2) / math.sqrt(2 * math.pi)
    Phi = 0.5 * (1 + np.vectorize(math.erf)(x / math.sqrt(2)))
    f = x * k * phi * Phi ** (k - 1)
    return float(np.sum((f[1:] + f[:-1]) * np.diff(x)) / 2)


def make_field(seed, n_teams=18, sigma=1.5):
    """True quality mu, submission counts k (1..60, skewed), all submission scores."""
    rng = np.random.default_rng(seed)
    mu = rng.normal(70, 1.5, n_teams)
    k = np.clip(np.round(np.exp(rng.uniform(0, math.log(60), n_teams))), 1, 60).astype(int)
    subs = [np.round(m + rng.normal(0, sigma, kk), 4) for m, kk in zip(mu, k)]
    return [WORDS[i] for i in range(n_teams)], mu, k, subs


def pooled_sd(subs):
    """Pooled within-team sd over teams with >= 2 submissions."""
    num = sum(np.sum((s - s.mean()) ** 2) for s in subs if len(s) > 1)
    den = sum(len(s) - 1 for s in subs if len(s) > 1)
    return float(math.sqrt(num / den))


def tau_a(x, y):
    i, j = np.triu_indices(len(x), 1)
    return float(np.mean(np.sign(x[i] - x[j]) * np.sign(y[i] - y[j])))


def run(seed=7, sigma=1.5):
    names, mu, k, subs = make_field(seed, sigma=sigma)
    best = np.array([s.max() for s in subs])
    sd = pooled_sd(subs)
    ek = {int(v): expected_max_normal(int(v)) for v in np.unique(k)}
    adj = best - sd * np.array([ek[int(v)] for v in k])
    order = np.argsort(-best)
    return {"seed": seed, "sigma_true": sigma, "sigma_pooled_estimate": round(sd, 3),
            "e_k_examples": {str(v): round(expected_max_normal(v), 4) for v in (1, 2, 5, 10, 30, 60)},
            "table": [{"team": names[i], "k": int(k[i]), "best": round(float(best[i]), 4),
                       "adjusted": round(float(adj[i]), 4), "true_mu": round(float(mu[i]), 4)}
                      for i in order],
            "kendall_tau_vs_truth": {"raw_best": round(tau_a(best, mu), 3),
                                     "adjusted": round(tau_a(adj, mu), 3)},
            "mean_abs_error_vs_truth": {"raw_best": round(float(np.mean(np.abs(best - mu))), 3),
                                        "adjusted": round(float(np.mean(np.abs(adj - mu))), 3)},
            "corr_k_with_best_minus_truth": round(float(np.corrcoef(k, best - mu)[0, 1]), 3)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--sigma", type=float, default=1.5)
    a = ap.parse_args()
    print(json.dumps(run(a.seed, a.sigma), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
