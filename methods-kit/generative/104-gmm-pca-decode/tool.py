#!/usr/bin/env python3
"""Methods Kit 104: a Gaussian mixture in PCA space, decoded back to genes.

A cheap and surprisingly strong generative model of a cell population: reduce log-normalised
expression to a few principal components, fit a full-covariance Gaussian mixture there by EM,
draw new points from the mixture, map them back through the PCA loadings to expected
expression, and draw counts. The mixture captures clusters and their within-cluster
covariance; the decoder spreads it to all genes.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np


def make_data(rng, n=600, g=60, k=3, n_factors=2):
    """Counts with k clusters and shared low-rank within-cluster covariance between genes."""
    cl = rng.integers(0, k, n)
    base = rng.normal(0.3, 0.6, g)
    cmean = rng.normal(0.0, 0.9, (k, g))
    load = rng.normal(0.0, 0.5, (n_factors, g))
    f = rng.normal(size=(n, n_factors))
    size = np.exp(rng.normal(0.0, 0.25, n))
    mu = size[:, None] * np.exp(base + cmean[cl] + f @ load)
    theta = 8.0
    x = rng.poisson(rng.gamma(theta, mu / theta)).astype(float)
    return x, cl, size


def normalise(x, size):
    return np.log1p(x / size[:, None])


def pca_fit(y, k):
    mean = y.mean(0)
    u, sv, vt = np.linalg.svd(y - mean, full_matrices=False)
    return {"mean": mean, "components": vt[:k], "sv": sv, "k": k}


def pca_encode(p, y):
    return (y - p["mean"]) @ p["components"].T


def pca_decode(p, z):
    return z @ p["components"] + p["mean"]


def _logsumexp(a, axis=1):
    m = a.max(axis, keepdims=True)
    return (m + np.log(np.exp(a - m).sum(axis, keepdims=True))).squeeze(axis)


def _log_gauss(z, mean, cov):
    d = z.shape[1]
    L = np.linalg.cholesky(cov)
    sol = np.linalg.solve(L, (z - mean).T)
    return -0.5 * np.sum(sol ** 2, 0) - np.log(np.diag(L)).sum() - 0.5 * d * np.log(2 * np.pi)


def _kmeans_pp(z, k, rng, iters=15):
    c = [z[rng.integers(len(z))]]
    for _ in range(k - 1):
        d2 = np.min([np.sum((z - ci) ** 2, 1) for ci in c], axis=0)
        c.append(z[rng.choice(len(z), p=d2 / d2.sum())])
    c = np.array(c)
    for _ in range(iters):
        lab = np.argmin(((z[:, None, :] - c[None]) ** 2).sum(2), 1)
        for j in range(k):
            if np.any(lab == j):
                c[j] = z[lab == j].mean(0)
    return c


def gmm_fit(z, k, rng, iters=200, reg=1e-4, tol=1e-8):
    """EM for a full-covariance Gaussian mixture. Returns params and the log-likelihood trace."""
    n, d = z.shape
    mean = _kmeans_pp(z, k, rng)
    cov = np.array([np.cov(z.T) + reg * np.eye(d) for _ in range(k)]).reshape(k, d, d)
    w = np.full(k, 1.0 / k)
    trace = []
    for _ in range(iters):
        lp = np.stack([np.log(w[j]) + _log_gauss(z, mean[j], cov[j]) for j in range(k)], 1)
        ll = _logsumexp(lp)
        trace.append(float(ll.sum()))
        r = np.exp(lp - ll[:, None])
        nk = r.sum(0) + 1e-10
        w = nk / n
        mean = (r.T @ z) / nk[:, None]
        for j in range(k):
            dz = z - mean[j]
            cov[j] = (r[:, j, None] * dz).T @ dz / nk[j] + reg * np.eye(d)
        if len(trace) > 1 and abs(trace[-1] - trace[-2]) < tol * abs(trace[-1]):
            break
    return {"w": w, "mean": mean, "cov": cov}, trace


def gmm_loglik(params, z):
    k = len(params["w"])
    lp = np.stack([np.log(params["w"][j]) + _log_gauss(z, params["mean"][j], params["cov"][j]) for j in range(k)], 1)
    return float(_logsumexp(lp).sum())


def gmm_sample(params, n, rng):
    comp = rng.choice(len(params["w"]), size=n, p=params["w"])
    z = np.empty((n, params["mean"].shape[1]))
    for j in range(len(params["w"])):
        m = comp == j
        z[m] = rng.multivariate_normal(params["mean"][j], params["cov"][j], m.sum())
    return z, comp


def fit_generator(x, size, n_pc=6, k=3, rng=None):
    """Fit PCA + GMM + per-gene overdispersion. Returns a dict that `generate` consumes."""
    rng = rng or np.random.default_rng(0)
    y = normalise(x, size)
    p = pca_fit(y, n_pc)
    z = pca_encode(p, y)
    gm, trace = gmm_fit(z, k, rng)
    mu_hat = size[:, None] * np.expm1(np.clip(pca_decode(p, z), 0, None))
    # a low-rank decode is smoother than the data, and expm1 is convex: rescale each gene so that
    # the decoded training means add up to the observed totals
    scale = x.sum(0) / np.maximum(mu_hat.sum(0), 1e-9)
    mu_hat = mu_hat * scale
    phi = np.sum((x - mu_hat) ** 2 - mu_hat, 0) / np.maximum(np.sum(mu_hat ** 2, 0), 1e-9)
    theta = 1.0 / np.clip(phi, 1e-2, None)
    return {"pca": p, "gmm": gm, "theta": theta, "scale": scale, "trace": trace}


def generate(model, n, rng, size=None):
    """Sample n cells: returns counts (n, genes) and the mixture component of each cell."""
    z, comp = gmm_sample(model["gmm"], n, rng)
    size = np.ones(n) if size is None else size
    mu = size[:, None] * np.expm1(np.clip(pca_decode(model["pca"], z), 0, None)) * model["scale"]
    th = model["theta"][None, :]
    return rng.poisson(rng.gamma(th, np.maximum(mu, 1e-9) / th)).astype(float), comp


def corr_of_corr(a, b):
    ca, cb = np.corrcoef(a.T), np.corrcoef(b.T)
    iu = np.triu_indices(ca.shape[0], 1)
    return float(np.corrcoef(ca[iu], cb[iu])[0, 1])


def run_demo(seed):
    rng = np.random.default_rng(seed)
    x, cl, size = make_data(rng)
    model = fit_generator(x, size, n_pc=6, k=3, rng=rng)
    ysim, comp = generate(model, len(x), rng, size=size)

    # BIC over the number of components (same latent space)
    z = pca_encode(model["pca"], normalise(x, size))
    bic = {}
    for k in (1, 2, 3, 4, 5):
        gm, _ = gmm_fit(z, k, np.random.default_rng(seed + k))
        npar = k * (6 + 21) + k - 1
        bic[k] = round(-2 * gmm_loglik(gm, z) + npar * np.log(len(z)), 1)

    # independent per-gene model with the same marginal mean and size: no gene-gene covariance
    m = x.sum(0) / size.sum()
    th = model["theta"][None, :]
    mu_ind = size[:, None] * m[None, :]
    xind = rng.poisson(rng.gamma(th, np.maximum(mu_ind, 1e-9) / th)).astype(float)

    # cluster means: match each mixture component to its closest planted cluster by gene means
    real_means = np.array([np.log1p(x[cl == j] / size[cl == j][:, None]).mean(0) for j in range(3)])
    sim_means = np.array([np.log1p(ysim[comp == j] / size[comp == j][:, None]).mean(0) for j in range(3)])
    match = [int(np.argmax([np.corrcoef(sim_means[j], real_means[i])[0, 1] for i in range(3)])) for j in range(3)]
    best = [round(float(np.corrcoef(sim_means[j], real_means[match[j]])[0, 1]), 3) for j in range(3)]
    return {"item": "104-gmm-pca-decode", "seed": seed, "cells": int(len(x)), "genes": int(x.shape[1]),
            "pca_variance_fraction_in_6_pcs": round(float((model["pca"]["sv"][:6] ** 2).sum() / (model["pca"]["sv"] ** 2).sum()), 3),
            "em_iterations": len(model["trace"]), "em_loglik_first_last": [round(model["trace"][0], 1), round(model["trace"][-1], 1)],
            "bic_by_components": bic,
            "mixture_weights": [round(float(v), 3) for v in model["gmm"]["w"]],
            "component_vs_planted_cluster_mean_correlation": best,
            "mean_normalised_count_ratio_generated_over_real": round(float((ysim / size[:, None]).mean() / (x / size[:, None]).mean()), 3),
            "gene_correlation_structure_match": {"gmm_pca_generator": round(corr_of_corr(np.log1p(x / size[:, None]), np.log1p(ysim / size[:, None])), 3),
                                                 "independent_genes": round(corr_of_corr(np.log1p(x / size[:, None]), np.log1p(xind / size[:, None])), 3)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
