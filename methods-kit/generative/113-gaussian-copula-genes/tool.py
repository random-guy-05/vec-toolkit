#!/usr/bin/env python3
"""Methods Kit 113: Gaussian-copula simulation of gene-gene dependence.

Simulating each gene independently from its own count distribution reproduces every
per-gene statistic and destroys every gene-gene correlation. A Gaussian copula keeps both:

1. fit a marginal per gene (here negative binomial by moments);
2. map each observed count to a normal score with the randomised probability integral
   transform u = F(y-1) + V (F(y) - F(y-1)), V ~ U(0,1), z = Phi^-1(u);
3. estimate the gene-gene correlation R of the normal scores;
4. simulate z ~ N(0, R), set u = Phi(z) and return the NB quantile F^-1(u) for each gene.

By Sklar's theorem any joint distribution splits into marginals plus a copula; this item uses
the Gaussian copula as the dependence model.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json
import math

import numpy as np

_ERFC = np.frompyfunc(math.erfc, 1, 1)
SIZE_MAX = 1e6                    # NB size used when a gene shows no overdispersion (Poisson limit)


def norm_cdf(x):
    x = np.asarray(x, dtype=float)
    return 0.5 * _ERFC(-x / math.sqrt(2.0)).astype(float)      # erfc keeps precision in the lower tail


def norm_ppf(u):
    """Inverse standard normal CDF: Acklam's rational approximation plus one Newton step."""
    u = np.asarray(u, dtype=float)
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02,
         -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01,
         -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00,
         4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    lo = 0.02425
    x = np.empty_like(u)
    q = np.sqrt(-2 * np.log(np.where(u < lo, u, lo)))
    tail_lo = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
              ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    q = np.sqrt(-2 * np.log(np.where(u > 1 - lo, 1 - u, lo)))
    tail_hi = -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
               ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    q = u - 0.5
    r = q * q
    mid = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
          (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)
    x = np.where(u < lo, tail_lo, np.where(u > 1 - lo, tail_hi, mid))
    x = x - (norm_cdf(x) - u) * math.sqrt(2 * math.pi) * np.exp(0.5 * x * x)   # Newton refinement
    return x


def nb_fit_moments(Y):
    """Per-gene NB (mean, size) by the method of moments: var = mu + mu^2 / size."""
    mu = Y.mean(0)
    var = Y.var(0, ddof=1)
    excess = var - mu
    size = np.where(excess > 1e-8 * np.maximum(mu, 1e-12), mu ** 2 / np.maximum(excess, 1e-300), SIZE_MAX)
    return mu, np.minimum(size, SIZE_MAX)


def nb_cdf_table(mu, size, kmax):
    """CDF F(0..kmax) of NB(mean mu, size) by the pmf recurrence."""
    p = mu / (mu + size)
    pmf = np.empty(kmax + 1)
    pmf[0] = math.exp(size * math.log1p(-p)) if p < 1 else 0.0
    k = np.arange(kmax)
    pmf[1:] = pmf[0] * np.cumprod((k + size) / (k + 1) * p)
    return np.minimum(np.cumsum(pmf), 1.0)


def _kmax(mu, size, ymax=0):
    sd = math.sqrt(mu + mu * mu / size)
    return int(max(ymax, mu + 12 * sd + 20))


def counts_to_normal_scores(Y, mu, size, rng):
    """Randomised PIT of counts (cells, genes) to standard-normal scores."""
    Z = np.empty(Y.shape)
    for g in range(Y.shape[1]):
        F = nb_cdf_table(mu[g], size[g], _kmax(mu[g], size[g], int(Y[:, g].max())))
        y = Y[:, g].astype(int)
        hi = F[y]
        lo = np.where(y > 0, F[np.maximum(y - 1, 0)], 0.0)
        u = lo + rng.random(len(y)) * (hi - lo)
        Z[:, g] = norm_ppf(np.clip(u, 1e-12, 1 - 1e-12))
    return Z


def nearest_correlation(C, floor=1e-6):
    """Clip eigenvalues and rescale to unit diagonal, so the matrix can be used for sampling."""
    w, V = np.linalg.eigh((C + C.T) / 2)
    C = (V * np.maximum(w, floor)) @ V.T
    s = np.sqrt(np.diag(C))
    return C / np.outer(s, s)


def fit_copula(Y, rng):
    mu, size = nb_fit_moments(Y)
    Z = counts_to_normal_scores(Y, mu, size, rng)
    return mu, size, nearest_correlation(np.corrcoef(Z.T))


def simulate(n, mu, size, R, rng):
    """n cells from NB marginals (mu, size) joined by a Gaussian copula with correlation R."""
    G = len(mu)
    Z = rng.normal(size=(n, G)) @ np.linalg.cholesky(R).T
    U = norm_cdf(Z)
    Y = np.empty((n, G), dtype=np.int64)
    for g in range(G):
        F = nb_cdf_table(mu[g], size[g], _kmax(mu[g], size[g]))
        Y[:, g] = np.minimum(np.searchsorted(F, U[:, g]), len(F) - 1)
    return Y


def planted_population(rng, n=2000, genes=20, module=6, rho=0.7):
    """Counts with a co-expression module: genes 0..module-1 share latent correlation rho."""
    R = np.eye(genes)
    R[:module, :module] = rho
    np.fill_diagonal(R, 1.0)
    mu = np.exp(rng.uniform(np.log(1.0), np.log(30.0), genes))
    size = rng.uniform(1.0, 8.0, genes)
    return simulate(n, mu, size, R, rng), R, mu, size


def _offdiag(C, idx):
    sub = C[np.ix_(idx, idx)]
    return sub[~np.eye(len(idx), dtype=bool)]


def run_demo(seed):
    rng = np.random.default_rng(seed)
    G, mod = 20, 6
    Y, R_true, mu_true, size_true = planted_population(rng, genes=G, module=mod)
    mu, size, R_hat = fit_copula(Y, rng)
    Yc = simulate(len(Y), mu, size, R_hat, rng)
    Yi = simulate(len(Y), mu, size, np.eye(G), rng)
    inm, out = np.arange(mod), np.arange(mod, G)

    def summary(X, marginals=True):
        C = np.corrcoef(X.T)
        cross = C[np.ix_(inm, out)].ravel()
        row = {"mean_count_corr_within_module": round(float(_offdiag(C, inm).mean()), 3),
               "mean_abs_count_corr_other_pairs": round(float(np.mean(np.abs(np.r_[_offdiag(C, out), cross]))), 3)}
        if not marginals:
            return row
        return {**row, "max_rel_error_gene_means": round(float(np.max(np.abs(X.mean(0) / Y.mean(0) - 1))), 3),
                "max_rel_error_gene_variances": round(float(np.max(np.abs(X.var(0) / Y.var(0) - 1))), 3),
                "max_abs_error_zero_fraction": round(float(np.max(np.abs((X == 0).mean(0) - (Y == 0).mean(0)))), 3)}

    return {"item": "113-gaussian-copula-genes", "seed": seed, "cells": len(Y), "genes": G,
            "planted_module_genes": mod, "planted_latent_correlation": 0.7,
            "estimated_latent_correlation_within_module": round(float(_offdiag(R_hat, inm).mean()), 3),
            "max_abs_error_latent_R_off_module": round(float(np.max(np.abs(R_hat - R_true)[mod:, :].ravel())), 3),
            "observed": summary(Y, marginals=False), "copula_simulation": summary(Yc), "independent_simulation": summary(Yi)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
