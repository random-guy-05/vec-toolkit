#!/usr/bin/env python3
"""Methods Kit 045: Gaussian mixture models with BIC for cell states.

A Gaussian mixture gives every cell a probability of belonging to each state, not just a
hard label, and a likelihood, so the number of states can be chosen by a penalised score.
The Bayesian information criterion (Schwarz 1978), BIC = -2 log L + p ln n, charges each
extra parameter, and (unlike AIC) its penalty grows with the number of cells. This item
implements EM for spherical, diagonal and full covariances, counts the parameters of each,
and runs the BIC scan over k on cells with planted Gaussian states and on a non-Gaussian
case where BIC overcounts states.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def sqdist(A, B):
    """Squared Euclidean distances between the rows of A and the rows of B."""
    d = (A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2.0 * A @ B.T
    return np.maximum(d, 0.0)

def kmeans(X, k, rng, n_init=5, n_iter=100):
    """Lloyd's algorithm with k-means++ seeding. Returns (labels, centres, inertia)."""
    best = None
    for _ in range(n_init):
        C = [X[rng.integers(len(X))]]
        for _ in range(1, k):
            d2 = sqdist(X, np.array(C)).min(1)
            if d2.sum() <= 0:
                C.append(X[rng.integers(len(X))])
            else:
                C.append(X[rng.choice(len(X), p=d2 / d2.sum())])
        C = np.array(C, float)
        for _ in range(n_iter):
            lab = sqdist(X, C).argmin(1)
            newC = np.array([X[lab == j].mean(0) if np.any(lab == j) else C[j] for j in range(k)])
            if np.allclose(newC, C):
                break
            C = newC
        d = sqdist(X, C)
        lab = d.argmin(1)
        inertia = float(d[np.arange(len(X)), lab].sum())
        if best is None or inertia < best[2]:
            best = (lab, C, inertia)
    return best

def contingency(a, b):
    """Contingency table of two label vectors (rows: labels of a, columns: labels of b)."""
    ia = np.unique(a, return_inverse=True)[1]
    ib = np.unique(b, return_inverse=True)[1]
    T = np.zeros((ia.max() + 1, ib.max() + 1), np.int64)
    np.add.at(T, (ia, ib), 1)
    return T


def ari(a, b):
    """Adjusted Rand index (Hubert & Arabie 1985); 1 = identical partitions, ~0 = chance."""
    T = contingency(a, b)
    n = T.sum()
    c2 = lambda x: x * (x - 1) / 2.0
    s, sa, sb = c2(T).sum(), c2(T.sum(1)).sum(), c2(T.sum(0)).sum()
    e = sa * sb / c2(n)
    m = (sa + sb) / 2.0
    return 1.0 if m == e else float((s - e) / (m - e))


def n_params(k, d, cov):
    per = {"spherical": 1, "diag": d, "full": d * (d + 1) // 2}[cov]
    return k * d + k * per + (k - 1)


def _log_gauss(X, mu, cov_k, cov):
    """log N(x | mu, Sigma) for every row of X; Sigma is stored per covariance type."""
    n, d = X.shape
    D = X - mu
    if cov == "spherical":
        return -0.5 * (D ** 2).sum(1) / cov_k - 0.5 * d * np.log(2 * np.pi * cov_k)
    if cov == "diag":
        return -0.5 * (D ** 2 / cov_k).sum(1) - 0.5 * np.log(2 * np.pi * cov_k).sum()
    Lc = np.linalg.cholesky(cov_k)
    z = np.linalg.solve(Lc, D.T)
    return -0.5 * (z ** 2).sum(0) - np.log(np.diag(Lc)).sum() - 0.5 * d * np.log(2 * np.pi)


def _logsumexp(a, axis=1):
    m = a.max(axis, keepdims=True)
    return (m + np.log(np.exp(a - m).sum(axis, keepdims=True))).squeeze(axis)


def _estep(X, w, mu, cv, cov):
    lp = np.stack([np.log(w[j]) + _log_gauss(X, mu[j], cv[j], cov) for j in range(len(w))], 1)
    ll = _logsumexp(lp)
    return np.exp(lp - ll[:, None]), float(ll.sum())


def _mstep(X, R, cov, reg):
    n, d = X.shape
    Nk = R.sum(0) + 1e-12
    w = Nk / n
    mu = (R.T @ X) / Nk[:, None]
    cv = []
    for j in range(R.shape[1]):
        D = X - mu[j]
        if cov == "full":
            cv.append((R[:, j, None] * D).T @ D / Nk[j] + reg * np.eye(d))
        elif cov == "diag":
            cv.append((R[:, j, None] * D ** 2).sum(0) / Nk[j] + reg)
        else:
            cv.append((R[:, j] * (D ** 2).sum(1)).sum() / (Nk[j] * d) + reg)
    return w, mu, cv


def fit_gmm(X, k, cov="full", rng=None, n_iter=300, tol=1e-8, reg=1e-6):
    """EM for a k-component Gaussian mixture. Returns a dict with weights, means,
    covariances, responsibilities, the log-likelihood trace and BIC / AIC."""
    rng = np.random.default_rng(0) if rng is None else rng
    n, d = X.shape
    lab = kmeans(X, k, rng, n_init=3)[0] if k > 1 else np.zeros(n, int)
    R = np.eye(k)[lab]
    w, mu, cv = _mstep(X, R, cov, reg)
    trace = []
    for _ in range(n_iter):
        R, ll = _estep(X, w, mu, cv, cov)
        trace.append(ll)
        w, mu, cv = _mstep(X, R, cov, reg)
        if len(trace) > 1 and abs(trace[-1] - trace[-2]) < tol * abs(trace[-1]):
            break
    R, ll = _estep(X, w, mu, cv, cov)
    trace.append(ll)
    p = n_params(k, d, cov)
    return {"weights": w, "means": mu, "covs": cv, "resp": R, "loglik_trace": trace,
            "loglik": ll, "n_params": p, "bic": -2 * ll + p * np.log(n), "aic": -2 * ll + 2 * p}


def scan_k(X, ks, cov="full", seed=0, n_restarts=3):
    """Best-of-restarts fit for each k. Returns {k: fit}."""
    out = {}
    for k in ks:
        fits = [fit_gmm(X, k, cov, np.random.default_rng(seed * 100 + r)) for r in range(n_restarts)]
        out[k] = max(fits, key=lambda f: f["loglik"])
    return out


def anisotropic_states(rng, k, n_per, d, sep=5.0):
    """k Gaussian states with their own random full covariance."""
    X, lab = [], []
    for j in range(k):
        A = rng.normal(0, 0.7, (d, d)) + np.eye(d)
        X.append(rng.normal(0, sep, d) + rng.normal(size=(n_per, d)) @ A.T)
        lab += [j] * n_per
    return np.vstack(X), np.array(lab)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, truth = anisotropic_states(rng, 3, 100, 5)
    ks = list(range(1, 7))
    table = {}
    for cov in ("spherical", "diag", "full"):
        fits = scan_k(X, ks, cov, seed)
        bic = {k: f["bic"] for k, f in fits.items()}
        table[cov] = {"BIC_by_k": {str(k): _r(v, 1) for k, v in bic.items()},
                      "best_k_by_BIC": int(min(bic, key=bic.get)),
                      "best_k_by_AIC": int(min(fits, key=lambda k: fits[k]["aic"]))}
    f3 = scan_k(X, [3], "full", seed)[3]
    hard = f3["resp"].argmax(1)
    # non-Gaussian states: one log-normal (skewed) population is read as several Gaussians
    Y = np.exp(rng.normal(0, 0.9, (400, 3)))
    fy = scan_k(Y, list(range(1, 7)), "full", seed)
    skew = {"true_states": 1, "best_k_by_BIC": int(min(fy, key=lambda k: fy[k]["bic"]))}
    return {"item": "045-gmm-bic", "seed": seed, "planted_k": 3, "n_cells": int(len(X)),
            "gaussian_states": table,
            "full_cov_k3": {"ARI_vs_planted": _r(ari(hard, truth)),
                            "mean_max_posterior": _r(f3["resp"].max(1).mean()),
                            "EM_loglik_monotone": bool(np.all(np.diff(f3["loglik_trace"]) > -1e-6))},
            "lognormal_single_population": skew}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
