#!/usr/bin/env python3
"""Methods Kit 013: location/scale batch correction with empirical-Bayes shrinkage (ComBat).

Each gene g in batch b is modelled as

    y = alpha_g + X beta_g + sigma_g * (gamma_bg + delta_bg * eps)

with an additive batch effect gamma and a multiplicative one delta. Estimating gamma and
delta gene by gene is noisy when a batch is small. ComBat pools information across genes:
the per-gene estimates in one batch are treated as draws from a normal prior (for gamma)
and an inverse-gamma prior (for delta^2), whose parameters are fitted by the method of
moments, and each gene's estimates are replaced by posterior values. Biological
covariates in X are kept in the model so the correction does not remove them.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def inverse_gamma_moments(d2):
    """Method-of-moments (a, b) of an inverse-gamma fitted to values d2 (Johnson et al. 2007)."""
    m, s2 = d2.mean(), d2.var(ddof=1)
    return (2 * s2 + m * m) / s2, (m * s2 + m ** 3) / s2


def eb_posterior(z, g_hat, d_hat, g_bar, t2, a, b, tol=1e-6, max_iter=500):
    """Posterior batch parameters for one batch.

    z: (n, genes) standardised data of that batch; g_hat, d_hat: per-gene mean and variance.
    Iterates gamma* = (n t2 g_hat + delta* g_bar) / (n t2 + delta*) and
    delta* = (b + sum_i (z_i - gamma*)^2 / 2) / (n / 2 + a - 1) to a fixed point.
    """
    n = len(z)
    g_old, d_old = g_hat.copy(), d_hat.copy()
    for _ in range(max_iter):
        g_new = (n * t2 * g_hat + d_old * g_bar) / (n * t2 + d_old)
        d_new = (b + 0.5 * ((z - g_new) ** 2).sum(0)) / (n / 2 + a - 1)
        change = max(np.max(np.abs(g_new - g_old) / np.maximum(np.abs(g_old), 1e-8)),
                     np.max(np.abs(d_new - d_old) / d_old))
        g_old, d_old = g_new, d_new
        if change < tol:
            break
    return g_old, d_old


def combat(Y, batch, covariates=None, empirical_bayes=True):
    """Batch-correct Y (samples, genes) with ComBat's location/scale model.

    batch: length-n integer labels. covariates: optional (n, p) biological covariates (no
    intercept column) to protect. With empirical_bayes=False the raw per-gene estimates are
    used (plain location/scale adjustment). Returns (adjusted Y, info dict).
    """
    Y = np.asarray(Y, float)
    batch = np.asarray(batch)
    levels = np.unique(batch)
    n, G = Y.shape
    B = (batch[:, None] == levels[None, :]).astype(float)
    C = np.zeros((n, 0)) if covariates is None else np.asarray(covariates, float).reshape(n, -1)
    D = np.hstack([B, C])
    coef = np.linalg.lstsq(D, Y, rcond=None)[0]
    nb = B.sum(0)
    grand = (nb / n) @ coef[:len(levels)]
    sigma2 = ((Y - D @ coef) ** 2).mean(0)
    stand_mean = grand[None, :] + C @ coef[len(levels):]
    Z = (Y - stand_mean) / np.sqrt(sigma2)
    g_hat = np.array([Z[batch == lv].mean(0) for lv in levels])
    d_hat = np.array([Z[batch == lv].var(0, ddof=1) for lv in levels])
    g_star, d_star = g_hat.copy(), d_hat.copy()
    priors = []
    if empirical_bayes:
        for k, lv in enumerate(levels):
            g_bar, t2 = g_hat[k].mean(), g_hat[k].var(ddof=1)
            a, b = inverse_gamma_moments(d_hat[k])
            g_star[k], d_star[k] = eb_posterior(Z[batch == lv], g_hat[k], d_hat[k], g_bar, t2, a, b)
            priors.append({"gamma_bar": g_bar, "tau2": t2, "a": a, "b": b})
    adj = np.empty_like(Y)
    for k, lv in enumerate(levels):
        m = batch == lv
        adj[m] = (Z[m] - g_star[k]) / np.sqrt(d_star[k])
    adj = adj * np.sqrt(sigma2) + stand_mean
    return adj, {"gamma_hat": g_hat, "delta_hat": d_hat, "gamma_star": g_star, "delta_star": d_star,
                 "priors": priors, "levels": levels}


def batch_r2(Y, batch):
    """Mean over genes of the fraction of variance explained by batch means."""
    fitted = np.empty_like(Y)
    for lv in np.unique(batch):
        fitted[batch == lv] = Y[batch == lv].mean(0)
    return float(np.mean(((fitted - Y.mean(0)) ** 2).sum(0) / ((Y - Y.mean(0)) ** 2).sum(0)))


def simulate(seed, sizes=(30, 20, 5), frac_type1=(0.8, 0.2, 0.5), n_genes=1000, frac_de=0.1):
    """Samples in batches of unequal size with a biological type that is unbalanced across batches.

    gamma_bg ~ N(mu_b, 0.4^2) and delta_bg^2 ~ InvGamma(8, (a - 1) * v_b), so each batch has
    its own typical shift and variance inflation. Returns Y, batch, type, de mask, the
    oracle data without batch effects and the planted type effect.
    """
    rng = np.random.default_rng(seed)
    batch = np.repeat(np.arange(len(sizes)), sizes)
    typ = np.concatenate([rng.random(s) < f for s, f in zip(sizes, frac_type1)]).astype(float)
    alpha = rng.normal(5, 1, n_genes)
    sigma = rng.uniform(0.3, 1.0, n_genes)
    de = rng.random(n_genes) < frac_de
    beta = np.where(de, 1.5 * sigma, 0.0)
    mu_b, var_b, a = np.array([0.0, 0.6, -0.5]), np.array([1.0, 1.6, 0.6]), 8.0
    gamma = rng.normal(mu_b[:, None], 0.4, (len(sizes), n_genes))
    delta2 = 1.0 / rng.gamma(a, 1.0 / ((a - 1) * var_b[:, None]), (len(sizes), n_genes))
    eps = rng.normal(size=(len(batch), n_genes))
    oracle = alpha + np.outer(typ, beta) + sigma * eps
    Y = alpha + np.outer(typ, beta) + sigma * (gamma[batch] + np.sqrt(delta2[batch]) * eps)
    return Y, batch, typ, de, oracle, beta


def oracle_error(adj, oracle, batch, sigma_like):
    """Per-batch RMS difference to the batch-free data, after removing each gene's overall mean."""
    diff = (adj - adj.mean(0)) - (oracle - oracle.mean(0))
    diff = diff / sigma_like
    return [float(np.sqrt(np.mean(diff[batch == b] ** 2))) for b in np.unique(batch)]


def type_effect(Y, typ, de, beta):
    """Fitted type effect (difference of means) over planted genes, as a fraction of planted."""
    diff = Y[typ == 1].mean(0) - Y[typ == 0].mean(0)
    return float(diff[de].mean() / beta[de].mean())


def run_demo(seed=7):
    Y, batch, typ, de, oracle, beta = simulate(seed)
    sd = oracle.std(0)
    eb, info = combat(Y, batch, covariates=typ)
    ls, _ = combat(Y, batch, covariates=typ, empirical_bayes=False)
    nocov, _ = combat(Y, batch, covariates=None)
    sizes = [int((batch == b).sum()) for b in np.unique(batch)]
    resid = lambda Z: Z - np.outer(typ, beta)
    return {"item": "013-empirical-bayes-location-scale-batch", "seed": seed,
            "batch_sizes": sizes, "genes": Y.shape[1], "planted_type_genes": int(de.sum()),
            "fitted_priors": [{k: _r(v, 3) for k, v in p.items()} for p in info["priors"]],
            "rms_error_vs_batch_free_data_by_batch": {
                "uncorrected": [_r(e, 3) for e in oracle_error(Y, oracle, batch, sd)],
                "location_scale_no_shrinkage": [_r(e, 3) for e in oracle_error(ls, oracle, batch, sd)],
                "empirical_bayes": [_r(e, 3) for e in oracle_error(eb, oracle, batch, sd)]},
            "batch_r2_after_removing_type": {"uncorrected": _r(batch_r2(resid(Y), batch), 3),
                                             "empirical_bayes": _r(batch_r2(resid(eb), batch), 3)},
            "type_effect_kept_fraction": {"uncorrected": _r(type_effect(Y, typ, de, beta), 3),
                                          "type_in_model": _r(type_effect(eb, typ, de, beta), 3),
                                          "type_left_out": _r(type_effect(nocov, typ, de, beta), 3)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
