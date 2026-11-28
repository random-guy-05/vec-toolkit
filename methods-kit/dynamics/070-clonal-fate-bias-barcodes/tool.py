#!/usr/bin/env python3
"""Methods Kit 070: clonal fate bias from lineage barcodes shared across time points.

With heritable barcodes (lentiviral libraries such as LARRY), a clone is sampled
both early (progenitor state) and late (mature fates). For each clone the late
cells give a fate count k out of n, and every early cell of that clone inherits
the clone's fate bias. Clones are small, so raw fractions k/n are noisy. This
item estimates clonal fate bias three ways and checks each:
  * raw fraction k/n;
  * empirical-Bayes posterior mean under a beta-binomial model whose prior is
    fitted by maximum likelihood across clones (shrinks small clones towards
    the population);
  * an exact two-sided binomial test per clone against the population fate
    fraction, with Benjamini-Hochberg control, to flag clones that are
    significantly biased.
It then links fate bias back to the early cells' state, which is the usual
scientific question: are fates already predictable before commitment?

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def simulate_clones(n_clones, rng, mean_late=8.0, mean_early=2.0, slope=4.0):
    """Each clone has an early state s in [0, 1] (e.g. position along a progenitor axis) and a true
    probability p = logistic(slope (s - 0.5) + noise) of choosing fate A. Early cells per clone are
    1 + Poisson; late cells per clone are 1 + geometric (many small clones, a few large ones), both with
    the given means. Returns a dict with per-clone state s, p, n_early, n_late, k (late cells in A)."""
    s = rng.random(n_clones)
    p = 1.0 / (1.0 + np.exp(-(slope * (s - 0.5) + rng.normal(0, 0.7, n_clones))))
    n_early = 1 + rng.poisson(mean_early - 1, n_clones)
    n_late = rng.geometric(1.0 / mean_late, n_clones)
    k = rng.binomial(n_late, p)
    return {"s": s, "p": p, "n_early": n_early, "n_late": n_late, "k": k}


def clone_counts(clone_id, fate, n_fates=2):
    """Late-cell table from barcode calls: clone_id (n_cells,) ints, fate (n_cells,) ints in 0..n_fates-1.
    Returns (clones, counts) with counts (n_clones, n_fates)."""
    clones, inv = np.unique(clone_id, return_inverse=True)
    counts = np.zeros((len(clones), n_fates), int)
    np.add.at(counts, (inv, fate), 1)
    return clones, counts


def betabinom_loglik(k, n, a, b):
    """Sum over clones of log P(k | n, a, b) under the beta-binomial, without the binomial coefficient
    (it does not depend on a, b). Uses log B(k+a, n-k+b) - log B(a, b) written as finite sums,
    so no gamma function is needed. a, b may be arrays of equal shape (a grid); returns that shape."""
    a = np.asarray(a, float)[..., None]
    b = np.asarray(b, float)[..., None]
    nmax = int(n.max())
    i = np.arange(nmax)
    # cumulative sums of log(a + i), log(b + i), log(a + b + i) for i < m
    La = np.concatenate([np.zeros(a.shape[:-1] + (1,)), np.cumsum(np.log(a + i), -1)], -1)
    Lb = np.concatenate([np.zeros(b.shape[:-1] + (1,)), np.cumsum(np.log(b + i), -1)], -1)
    Lab = np.concatenate([np.zeros(a.shape[:-1] + (1,)), np.cumsum(np.log(a + b + i), -1)], -1)
    ll = np.take(La, k, -1) + np.take(Lb, n - k, -1) - np.take(Lab, n, -1)
    return ll.sum(-1)


def fit_beta_prior(k, n, n_grid=80):
    """Maximum-likelihood beta prior (a, b) for clone fate fractions, by a grid over the prior mean m and
    concentration c = a + b (log-spaced), refined once around the best cell."""
    m = np.linspace(0.01, 0.99, n_grid)
    c = np.exp(np.linspace(np.log(0.05), np.log(500), n_grid))
    for _ in range(2):
        M, Cc = np.meshgrid(m, c, indexing="ij")
        ll = betabinom_loglik(k, n, M * Cc, (1 - M) * Cc)
        i, j = np.unravel_index(np.argmax(ll), ll.shape)
        dm, dlc = m[1] - m[0], np.log(c[1]) - np.log(c[0])
        m = np.clip(np.linspace(m[i] - dm, m[i] + dm, n_grid), 1e-4, 1 - 1e-4)
        c = np.exp(np.linspace(np.log(c[j]) - dlc, np.log(c[j]) + dlc, n_grid))
        best = (M[i, j] * Cc[i, j], (1 - M[i, j]) * Cc[i, j])
    return best


def posterior_mean(k, n, a, b):
    """Empirical-Bayes clonal fate bias: (k + a) / (n + a + b)."""
    return (k + a) / (n + a + b)


def binom_test_two_sided(k, n, p0):
    """Exact two-sided binomial test (sum of probabilities no larger than that of the observed k)."""
    pmf = np.array([math.comb(n, j) * p0 ** j * (1 - p0) ** (n - j) for j in range(n + 1)])
    return float(min(1.0, pmf[pmf <= pmf[k] * (1 + 1e-9)].sum()))


def bh_reject(pvals, q):
    """Benjamini-Hochberg: boolean mask of rejected hypotheses at level q."""
    p = np.asarray(pvals)
    m = len(p)
    order = np.argsort(p)
    passed = p[order] <= q * np.arange(1, m + 1) / m
    keep = np.zeros(m, bool)
    if passed.any():
        keep[order[: np.flatnonzero(passed).max() + 1]] = True
    return keep


def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    return float(np.corrcoef(ra, rb)[0, 1])


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    sim = simulate_clones(600, rng)
    # write the late cells as a barcode table and count them back, as you would with real data
    clone_id = np.repeat(np.arange(600), sim["n_late"])
    fate = np.concatenate([np.r_[np.zeros(kk, int), np.ones(nn - kk, int)] for kk, nn in zip(sim["k"], sim["n_late"])])
    perm = rng.permutation(len(clone_id))
    _, counts = clone_counts(clone_id[perm], fate[perm])
    k, n = counts[:, 0], counts.sum(1)
    p_true = sim["p"]
    raw = k / n
    a, b = fit_beta_prior(k, n)
    eb = posterior_mean(k, n, a, b)
    p0 = k.sum() / n.sum()
    pv = np.array([binom_test_two_sided(int(kk), int(nn), p0) for kk, nn in zip(k, n)])
    flag = bh_reject(pv, 0.1)
    strong = np.abs(p_true - p0) > 0.35
    # per early cell: every early cell inherits its clone's estimate
    early_state = np.repeat(sim["s"], sim["n_early"])
    early_eb = np.repeat(eb, sim["n_early"])
    small = n <= 2
    out = {"item": "070-clonal-fate-bias-barcodes", "seed": seed, "n_clones": len(k),
           "late_cells": int(n.sum()), "early_cells": int(sim["n_early"].sum()),
           "population_fraction_fate_A": _r(p0),
           "fitted_beta_prior": {"a": _r(a, 3), "b": _r(b, 3), "prior_mean": _r(a / (a + b)), "concentration": _r(a + b, 3)},
           "rmse_vs_true_clone_bias": {"raw_fraction": _r(np.sqrt(np.mean((raw - p_true) ** 2))),
                                       "empirical_bayes": _r(np.sqrt(np.mean((eb - p_true) ** 2)))},
           "rmse_clones_with_at_most_2_late_cells": {"n_clones": int(small.sum()),
                                                     "raw_fraction": _r(np.sqrt(np.mean((raw[small] - p_true[small]) ** 2))),
                                                     "empirical_bayes": _r(np.sqrt(np.mean((eb[small] - p_true[small]) ** 2)))},
           "binomial_test_bh_q0.1": {"clones_flagged": int(flag.sum()),
                                     "flagged_among_strongly_biased": _r(flag[strong].mean()),
                                     "flagged_among_weakly_biased": _r(flag[~strong].mean()),
                                     "flagged_among_strong_clones_with_at_most_4_late_cells": _r(flag[strong & (n <= 4)].mean()),
                                     "flagged_among_strong_clones_with_at_least_12_late_cells": _r(flag[strong & (n >= 12)].mean())},
           "spearman_early_state_vs_fate_bias": {"true_bias_per_clone": _r(spearman(sim["s"], p_true)),
                                                 "eb_bias_per_early_cell": _r(spearman(early_state, early_eb))}}
    # null check: clones with no bias at all; the binomial test should reject about 5% or fewer at 0.05
    kn = rng.binomial(n, p0)
    pn = np.array([binom_test_two_sided(int(kk), int(nn), p0) for kk, nn in zip(kn, n)])
    out["null_clones_fraction_p_below_0.05"] = _r(np.mean(pn < 0.05))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
