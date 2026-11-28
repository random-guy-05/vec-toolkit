#!/usr/bin/env python3
"""Methods Kit 088: spot deconvolution with a Poisson likelihood and platform effects.

Counts at a spot are modelled as y_sg ~ Poisson(N_s * gamma_g * sum_t pi_st mu_gt)
with mu_gt the reference expression of gene g in type t (each column sums to
1), pi_st the mixing proportions, N_s a spot-specific depth, and gamma_g a
per-gene platform effect: the multiplicative difference in how the spatial
assay and the reference assay capture gene g. Ignoring gamma biases the
proportions toward types whose marker genes happen to be over-captured.
Fitting alternates (1) EM steps for pi (a multinomial mixture with known
components), (2) the closed-form depth N_s and (3) the closed-form gamma_g,
after which N_s is profiled again. With ridge = 0 every step is a coordinate
ascent step, so the Poisson log-likelihood never decreases. This is a minimal NumPy
implementation of the model idea behind RCTD (Cable et al., Nature
Biotechnology 2022), which additionally uses a lognormal overdispersion term
and a restricted choice of cell types per spot.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def poisson_loglik(Y, lam):
    """sum y log(lam) - lam (the log y! term does not depend on the parameters)."""
    return float(np.sum(Y * np.log(np.maximum(lam, 1e-300)) - lam))


def fit(Y, Mu, estimate_gamma=True, gamma=None, n_outer=60, n_em=5, ridge=0.5):
    """Fit proportions pi (n_spots, n_types), depths N (n_spots,), platform effects gamma (n_genes,).

    Y: (n_spots, n_genes) counts (non-negative reals are allowed). Mu: (n_genes, n_types),
    columns sum to 1. ridge: pseudo-count added to numerator and denominator
    of the gamma update so genes with almost no counts stay near 1.
    Returns a dict with the fit and the log-likelihood trace (one value per outer iteration).
    """
    n_s, n_g = Y.shape
    n_t = Mu.shape[1]
    g = np.ones(n_g) if gamma is None else np.asarray(gamma, float).copy()
    pi = np.full((n_s, n_t), 1.0 / n_t)
    Ytot = Y.sum(1)
    trace = []
    for _ in range(n_outer):
        c = g @ Mu                                        # c_t = sum_g gamma_g mu_gt
        nu = (g[:, None] * Mu) / c[None, :]               # component distributions over genes
        w = pi * c[None, :]
        w /= w.sum(1, keepdims=True)
        for _ in range(n_em):                             # multiplicative EM for the mixture weights
            mix = np.maximum(w @ nu.T, 1e-300)
            w = w * ((Y / mix) @ nu) / np.maximum(Ytot, 1e-300)[:, None]
        pi = w / c[None, :]
        pi /= pi.sum(1, keepdims=True)
        m = pi @ Mu.T                                     # (n_s, n_g) mixed reference profile
        N = Ytot / np.maximum(m @ g, 1e-300)
        if estimate_gamma:
            g = (Y.sum(0) + ridge) / ((N[:, None] * m).sum(0) + ridge)
            g /= np.exp(np.mean(np.log(g)))               # identifiable up to a global factor, which N absorbs
            N = Ytot / np.maximum(m @ g, 1e-300)          # re-profile the depth after the gamma step
        lam = N[:, None] * g[None, :] * m
        trace.append(poisson_loglik(Y, lam))
    N = Ytot / np.maximum((pi @ Mu.T) @ g, 1e-300)
    return {"pi": pi, "depth": N, "gamma": g, "loglik_trace": np.array(trace)}


def make_reference(n_genes, n_types, rng, markers=10, fold=8.0):
    Mu = np.exp(rng.normal(0, 1.0, (n_genes, n_types)))
    for t in range(n_types):
        Mu[rng.choice(n_genes, markers, replace=False), t] *= fold
    return Mu / Mu.sum(0, keepdims=True)


def simulate(Mu, n_spots, depth, rng, platform_sd=0.7, concentration=0.4):
    """Counts from the model. Returns (counts, true pi, true gamma with geometric mean 1)."""
    n_g, n_t = Mu.shape
    gamma = np.exp(rng.normal(0, platform_sd, n_g))
    gamma /= np.exp(np.mean(np.log(gamma)))
    pi = rng.dirichlet(np.full(n_t, concentration), n_spots)
    N = depth * rng.uniform(0.5, 2.0, n_spots)
    return rng.poisson(N[:, None] * gamma[None, :] * (pi @ Mu.T)), pi, gamma


def rmse(a, b):
    return float(np.sqrt(np.mean((a - b) ** 2)))


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    Mu = make_reference(250, 6, rng)
    out = {"n_genes": 250, "n_types": 6, "n_spots": 500}
    rows = {}
    for sd in (0.0, 0.4, 0.8):
        Y, P, g_true = simulate(Mu, 500, 1500, rng, platform_sd=sd)
        f0 = fit(Y, Mu, estimate_gamma=False)
        f1 = fit(Y, Mu)
        fo = fit(Y, Mu, estimate_gamma=False, gamma=g_true)
        rows["platform_sd=%.1f" % sd] = {
            "rmse_ignoring_gamma": _r(rmse(f0["pi"], P), 4), "rmse_estimated_gamma": _r(rmse(f1["pi"], P), 4),
            "rmse_oracle_gamma": _r(rmse(fo["pi"], P), 4),
            "corr_log_gamma_est_vs_true": _r(np.corrcoef(np.log(f1["gamma"]), np.log(g_true))[0, 1], 3) if sd > 0 else None,
            "loglik_increase_over_run": _r(f1["loglik_trace"][-1] - f1["loglik_trace"][0], 1),
            "loglik_ever_decreased": bool(np.any(np.diff(f1["loglik_trace"]) < -1e-6))}
    out["by_platform_effect_size"] = rows
    div = {}
    for conc in (0.4, 5.0, 200.0):
        Y, P, g_true = simulate(Mu, 500, 1500, rng, platform_sd=0.7, concentration=conc)
        f1 = fit(Y, Mu)
        div["dirichlet_concentration=%g" % conc] = {
            "rmse_estimated_gamma": _r(rmse(f1["pi"], P), 4),
            "rmse_ignoring_gamma": _r(rmse(fit(Y, Mu, estimate_gamma=False)["pi"], P), 4),
            "corr_log_gamma_est_vs_true": _r(np.corrcoef(np.log(f1["gamma"]), np.log(g_true))[0, 1], 3)}
    out["by_composition_diversity"] = div
    return {"item": "088-spot-deconvolution-poisson-platform", "seed": seed, **out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
