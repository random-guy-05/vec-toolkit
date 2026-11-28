#!/usr/bin/env python3
"""Methods Kit 114: held-out likelihood for comparing count models.

A richer model always fits its training cells at least as well, so training log-likelihood
cannot choose between models. The log-likelihood of cells the model never saw can: it rewards
a model for putting probability where new data actually fall, and it penalises both a wrong
noise model and too many parameters. This item fits Poisson and negative-binomial mixture
models with K = 1..6 components to counts by EM and compares them by mean held-out
log-likelihood per cell,

    held-out LL = (1/m) sum_test log sum_k pi_k prod_g p(y_ig | component k),

with a paired standard error from the per-cell differences between two models.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json
import math

import numpy as np

_LANCZOS = [0.99999999999980993, 676.5203681218851, -1259.1392167224028, 771.32342877765313,
            -176.61502916214059, 12.507343278686905, -0.13857109526572012, 9.9843695780195716e-6,
            1.5056327351493116e-7]


def lgamma(x):
    """Vectorised log Gamma(x) for x > 0 (Lanczos approximation, g = 7)."""
    x = np.asarray(x, dtype=float) - 1.0
    a = np.full(x.shape, _LANCZOS[0])
    for i in range(1, 9):
        a = a + _LANCZOS[i] / (x + i)
    t = x + 7.5
    return 0.5 * math.log(2 * math.pi) + (x + 0.5) * np.log(t) - t + np.log(a)


def poisson_logpmf(y, lam):
    return y * np.log(lam) - lam - lgamma(y + 1.0)


def nb_logpmf(y, mu, size):
    """NB with mean mu and size (inverse dispersion); variance mu + mu^2 / size."""
    return (lgamma(y + size) - lgamma(size) - lgamma(y + 1.0)
            + size * np.log(size / (size + mu)) + y * np.log(mu / (size + mu)))


def _logsumexp(a, axis):
    mx = a.max(axis, keepdims=True)
    return np.squeeze(mx, axis) + np.log(np.exp(a - mx).sum(axis))


def component_loglik(Y, params, family):
    """(cells, K) matrix of log p(y_i | component k), genes independent within a component."""
    mu = params["mu"]                                          # (K, G)
    if family == "poisson":
        lp = poisson_logpmf(Y[:, None, :], mu[None])
    else:
        lp = nb_logpmf(Y[:, None, :], mu[None], params["size"][None, None, :])
    return lp.sum(2)


def mixture_loglik_per_cell(Y, params, family):
    return _logsumexp(component_loglik(Y, params, family) + np.log(params["pi"])[None], 1)


def _init_means(Y, K, rng):
    """k-means++ seeding on log1p counts; returns (K, G) starting means."""
    L = np.log1p(Y)
    idx = [int(rng.integers(len(Y)))]
    for _ in range(1, K):
        d2 = np.min(((L[:, None, :] - L[idx][None]) ** 2).sum(2), 1)
        idx.append(int(rng.choice(len(Y), p=d2 / d2.sum())))
    return Y[idx].astype(float) + 0.1


def fit_mixture(Y, K, family, rng, iters=150, restarts=3, tol=1e-7):
    """EM for a K-component Poisson or NB mixture. NB sizes are one per gene, shared by components.

    The NB M-step is not exact maximum likelihood for the size: it matches the pooled
    within-component variance by moments, var_g = sum_k pi_k (mu_kg + mu_kg^2 / size_g).
    Returns (params, per-iteration training log-likelihood) of the best restart.
    """
    best = None
    n, G = Y.shape
    for _ in range(restarts):
        p = {"pi": np.full(K, 1.0 / K), "mu": _init_means(Y, K, rng), "size": np.full(G, 10.0)}
        hist = []
        for _ in range(iters):
            lp = component_loglik(Y, p, family) + np.log(p["pi"])[None]
            ll = _logsumexp(lp, 1)
            hist.append(float(ll.sum()))
            R = np.exp(lp - ll[:, None])                        # E-step: responsibilities
            Nk = R.sum(0) + 1e-10
            p["pi"] = Nk / n                                    # M-step
            p["mu"] = np.maximum((R.T @ Y) / Nk[:, None], 1e-3)
            if family == "nb":
                pooled_var = (R[:, :, None] * (Y[:, None, :] - p["mu"][None]) ** 2).sum((0, 1)) / n
                m1 = p["pi"] @ p["mu"]
                m2 = p["pi"] @ p["mu"] ** 2
                p["size"] = np.clip(m2 / np.maximum(pooled_var - m1, 1e-8), 0.05, 1e4)
            if len(hist) > 1 and abs(hist[-1] - hist[-2]) < tol * abs(hist[-1]):
                break
        if best is None or hist[-1] > best[1][-1]:
            best = ({k: v.copy() for k, v in p.items()}, hist)
    return best


def simulate_groups(rng, n, G=30, K=3, size=3.0, poisson=False):
    """Counts from K equal-ish groups with distinct mean profiles; NB (or Poisson) noise."""
    base = np.exp(rng.uniform(np.log(1.0), np.log(15.0), G))
    lfc = np.zeros((K, G))
    for k in range(K):
        genes = rng.choice(G, 8, replace=False)
        lfc[k, genes] = rng.choice([-1.2, 1.2], 8)
    z = rng.choice(K, n, p=np.full(K, 1.0 / K))
    mu = base * np.exp(lfc[z])
    if poisson:
        return rng.poisson(mu), z
    return rng.poisson(rng.gamma(size, mu / size)), z


def compare(Ytr, Yte, Ks, rng):
    """Train and held-out mean log-likelihood per cell for every family and K, plus per-cell test LLs."""
    out, per_cell = {}, {}
    for fam in ("poisson", "nb"):
        for K in Ks:
            p, hist = fit_mixture(Ytr, K, fam, rng)
            te = mixture_loglik_per_cell(Yte, p, fam)
            out[(fam, K)] = (hist[-1] / len(Ytr), float(te.mean()))
            per_cell[(fam, K)] = te
    return out, per_cell


def paired_difference(a, b):
    """Mean per-cell difference a - b and its standard error."""
    d = a - b
    return float(d.mean()), float(d.std(ddof=1) / math.sqrt(len(d)))


def run_demo(seed):
    rng = np.random.default_rng(seed)
    Y, _ = simulate_groups(rng, 1200)
    Ytr, Yte = Y[:600], Y[600:]
    Ks = range(1, 7)
    res, cells = compare(Ytr, Yte, Ks, rng)
    table = {fam: {"K=%d" % K: {"train": round(res[(fam, K)][0], 3), "held_out": round(res[(fam, K)][1], 3)}
                   for K in Ks} for fam in ("poisson", "nb")}
    best = {fam: max(Ks, key=lambda K: res[(fam, K)][1]) for fam in ("poisson", "nb")}
    d1, s1 = paired_difference(cells[("nb", best["nb"])], cells[("poisson", best["poisson"])])
    d2, s2 = paired_difference(cells[("nb", 3)], cells[("nb", 6)])
    return {"item": "114-held-out-likelihood-count-models", "seed": seed, "train_cells": len(Ytr),
            "held_out_cells": len(Yte), "genes": Y.shape[1], "planted_groups": 3, "true_noise": "negative binomial",
            "mean_loglik_per_cell": table,
            "best_K_by_held_out": best,
            "best_K_by_train": {fam: max(Ks, key=lambda K: res[(fam, K)][0]) for fam in ("poisson", "nb")},
            "paired_held_out_difference": {
                "best_nb_minus_best_poisson": {"mean": round(d1, 3), "se": round(s1, 3)},
                "nb_K3_minus_nb_K6": {"mean": round(d2, 3), "se": round(s2, 3)}}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
