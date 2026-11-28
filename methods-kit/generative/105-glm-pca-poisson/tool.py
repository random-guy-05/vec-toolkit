#!/usr/bin/env python3
"""Methods Kit 105: Poisson PCA (GLM-PCA) for count data.

PCA of log-transformed counts treats a count of 0 as an ordinary small number, so with sparse
data the leading axes track library size and detection rather than biology. GLM-PCA models the
counts themselves,

    x_ij ~ Poisson(mu_ij),   log mu_ij = log s_i + a_j + sum_k U_ik V_jk,

and fits U (cells x K), V (genes x K) and gene intercepts a by maximum likelihood. This item
implements that with alternating damped Newton steps: with V fixed every cell is an independent
Poisson regression for its K scores, and with U fixed every gene is one for (a_j, V_j).

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np


def simulate(rng, n=300, g=80, k=2, depth_sd=0.8, load_sd=0.7, mean_level=-0.5):
    """Counts from a rank-k log-linear Poisson model with widely varying library sizes."""
    f = rng.normal(size=(n, k))
    load = rng.normal(0.0, load_sd, (g, k))
    a = rng.normal(mean_level, 0.5, g)
    size = np.exp(rng.normal(0.0, depth_sd, n))
    mu = size[:, None] * np.exp(a[None, :] + f @ load.T)
    return rng.poisson(mu).astype(float), f, size


def loglik(x, offset, a, U, V):
    """Poisson log-likelihood without the constant -sum log x!."""
    eta = offset[:, None] + a[None, :] + U @ V.T
    return float(np.sum(x * eta - np.exp(eta)))


def objective(x, offset, a, U, V, lam):
    return loglik(x, offset, a, U, V) - 0.5 * lam * (np.sum(U ** 2) + np.sum(V ** 2))


def _cell_step(x, offset, a, U, V, lam):
    """Newton direction for all U_i at once (batched K x K solves)."""
    eta = np.clip(offset[:, None] + a[None, :] + U @ V.T, -30, 30)
    mu = np.exp(eta)
    grad = (x - mu) @ V - lam * U                                    # (n, K)
    H = np.einsum("jk,ij,jl->ikl", V, mu, V) + lam * np.eye(V.shape[1])
    return np.linalg.solve(H, grad[:, :, None])[:, :, 0], grad


def _gene_step(x, offset, a, U, V, lam):
    """Newton direction for all (a_j, V_j) at once."""
    eta = np.clip(offset[:, None] + a[None, :] + U @ V.T, -30, 30)
    mu = np.exp(eta)
    D = np.hstack([np.ones((U.shape[0], 1)), U])                      # (n, 1 + K)
    P = np.hstack([a[:, None], V])                                    # (g, 1 + K)
    grad = (x - mu).T @ D
    grad[:, 1:] -= lam * V
    pen = lam * np.eye(D.shape[1])
    pen[0, 0] = 0.0
    H = np.einsum("ik,ij,il->jkl", D, mu, D) + pen + 1e-8 * np.eye(D.shape[1])
    step = np.linalg.solve(H, grad[:, :, None])[:, :, 0]
    return step, P


def glmpca_fit(x, k=2, size=None, lam=0.01, iters=100, tol=1e-6, seed=0):
    """Fit GLM-PCA. Returns dict with U, V, a, loglik trace; U V^T is centred and orthogonalised.

    The ridge `lam` fixes the scale ambiguity between U and V and keeps steps finite. Each block
    update is halved until the penalised objective does not decrease.
    """
    x = np.asarray(x, float)
    n, g = x.shape
    size = np.ones(n) if size is None else np.asarray(size, float)
    offset = np.log(size)
    a = np.log(np.maximum(x.sum(0) / size.sum(), 1e-3))
    y = np.log1p(x / size[:, None])
    u, sv, vt = np.linalg.svd(y - y.mean(0), full_matrices=False)
    U = 0.1 * np.sqrt(n) * u[:, :k]
    V = 0.1 * vt[:k].T
    trace = [objective(x, offset, a, U, V, lam)]
    for _ in range(iters):
        before = trace[-1]
        d, _ = _cell_step(x, offset, a, U, V, lam)
        t = 1.0
        for _ in range(12):
            if objective(x, offset, a, U + t * d, V, lam) >= trace[-1]:
                U = U + t * d
                break
            t *= 0.5
        d, P = _gene_step(x, offset, a, U, V, lam)
        t = 1.0
        for _ in range(12):
            a2, V2 = a + t * d[:, 0], V + t * d[:, 1:]
            if objective(x, offset, a2, U, V2, lam) >= objective(x, offset, a, U, V, lam):
                a, V = a2, V2
                break
            t *= 0.5
        trace.append(objective(x, offset, a, U, V, lam))
        if abs(trace[-1] - before) < tol * (1 + abs(before)):
            break
    # orthogonalise the product: U V^T = F L^T with F columns uncorrelated and ordered by size
    Uc = U - U.mean(0)
    uu, ss, vv = np.linalg.svd(Uc @ V.T, full_matrices=False)
    return {"factors": uu[:, :k] * ss[:k], "loadings": vv[:k].T, "a": a, "U": U, "V": V,
            "loglik": loglik(x, offset, a, U, V), "trace": trace}


def pca_log1p(x, size, k=2):
    y = np.log1p(x / size[:, None])
    u, sv, vt = np.linalg.svd(y - y.mean(0), full_matrices=False)
    return u[:, :k] * sv[:k]


def subspace_r2(true_f, est_f):
    """Mean over true factors of the R^2 of a linear regression on the estimated factors."""
    A = np.hstack([np.ones((len(est_f), 1)), est_f])
    out = []
    for j in range(true_f.shape[1]):
        beta, *_ = np.linalg.lstsq(A, true_f[:, j], rcond=None)
        r = true_f[:, j] - A @ beta
        out.append(1.0 - r.var() / true_f[:, j].var())
    return float(np.mean(out))


def run_demo(seed):
    rng = np.random.default_rng(seed)
    x, f, size = simulate(rng)
    fit = glmpca_fit(x, k=2, size=size)
    pc = pca_log1p(x, size, 2)
    pc_raw = np.linalg.svd(x - x.mean(0), full_matrices=False)
    pc_raw = pc_raw[0][:, :2] * pc_raw[1][:2]
    return {"item": "105-glm-pca-poisson", "seed": seed, "cells": int(x.shape[0]), "genes": int(x.shape[1]),
            "zero_fraction": round(float((x == 0).mean()), 3),
            "library_size_range": [int(x.sum(1).min()), int(x.sum(1).max())],
            "newton_iterations": len(fit["trace"]) - 1,
            "penalised_loglik_first_last": [round(fit["trace"][0], 1), round(fit["trace"][-1], 1)],
            "monotone_objective": bool(np.all(np.diff(fit["trace"]) > -1e-6)),
            "planted_factor_r2": {"glm_pca": round(subspace_r2(f, fit["factors"]), 3),
                                  "pca_of_log1p_normalised": round(subspace_r2(f, pc), 3),
                                  "pca_of_raw_counts": round(subspace_r2(f, pc_raw), 3)},
            "corr_of_pc1_with_library_size": {"glm_pca": round(float(abs(np.corrcoef(fit["factors"][:, 0], np.log(size))[0, 1])), 3),
                                              "pca_of_raw_counts": round(float(abs(np.corrcoef(pc_raw[:, 0], np.log(size))[0, 1])), 3)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
