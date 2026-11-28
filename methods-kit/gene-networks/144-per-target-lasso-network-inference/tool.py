#!/usr/bin/env python3
"""Methods Kit 144: per-target lasso regression for network inference.

Regulatory network inference can be split into one regression per target gene: predict the
target's expression from the expression of candidate regulators (transcription factors), with an
L1 penalty so that only a few regulators get a non-zero coefficient. Selected regulators become
edges regulator -> target. Because a single lasso fit is unstable when regulators are correlated,
edge confidence here is the frequency of selection across random half-samples of the cells
(stability selection).

This item implements the lasso by coordinate descent, the per-target loop, and stability
selection, and compares them with ranking regulators by marginal correlation on synthetic data.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def soft(x, t):
    return np.sign(x) * np.maximum(np.abs(x) - t, 0.0)


def lasso(X, y, lam, max_iter=1000, tol=1e-9):
    """Minimise (1/2n) |y - X b|^2 + lam |b|_1 by cyclic coordinate descent on the Gram matrix.

    X columns and y should be centred (use standardise()). Returns b of length p.
    """
    n, p = X.shape
    G = X.T @ X / n
    c = X.T @ y / n
    b = np.zeros(p)
    for _ in range(max_iter):
        change = 0.0
        for k in range(p):
            r = c[k] - G[k] @ b + G[k, k] * b[k]
            new = soft(r, lam) / G[k, k] if G[k, k] > 0 else 0.0
            change = max(change, abs(new - b[k]))
            b[k] = new
        if change < tol:
            break
    return b


def lambda_max(X, y):
    """Smallest penalty at which every coefficient is zero."""
    return float(np.abs(X.T @ y).max() / len(y))


def standardise(A):
    A = A - A.mean(0)
    s = A.std(0)
    s[s == 0] = 1.0
    return A / s


def stability_selection(X, y, lam_frac=0.3, n_sub=40, rng=None):
    """Selection frequency of each regulator over half-samples, lambda = lam_frac * lambda_max."""
    n = len(y)
    freq = np.zeros(X.shape[1])
    for _ in range(n_sub):
        idx = rng.choice(n, n // 2, replace=False)
        Xs, ys = standardise(X[idx]), y[idx] - y[idx].mean()
        freq += lasso(Xs, ys, lam_frac * lambda_max(Xs, ys)) != 0
    return freq / n_sub


def infer_network(X_tf, Y, lam_frac=0.3, n_sub=40, seed=0):
    """Edge confidence matrix (n_tf, n_targets): one stability-selection lasso per target."""
    rng = np.random.default_rng(seed)
    return np.stack([stability_selection(X_tf, Y[:, g], lam_frac, n_sub, rng) for g in range(Y.shape[1])], axis=1)


def simulate(rng, n=80, n_tf=20, n_target=30, k=3, n_latent=3):
    """Correlated regulators (shared latent programs) and targets driven by k regulators each."""
    L = rng.normal(size=(n_latent, n_tf))
    X = rng.normal(size=(n, n_latent)) @ L * 0.9 + rng.normal(size=(n, n_tf))
    X = standardise(X)
    W = np.zeros((n_tf, n_target))
    for g in range(n_target):
        r = rng.choice(n_tf, k, replace=False)
        W[r, g] = rng.choice([-1.0, 1.0], k) * rng.uniform(0.7, 1.2, k)
    Y = X @ W + rng.normal(0, 1.5, (n, n_target))
    return X, Y, W != 0


def _rankdata(a):
    _, inv, cnt = np.unique(np.asarray(a, float), return_inverse=True, return_counts=True)
    return (np.cumsum(cnt) - (cnt - 1) / 2.0)[inv]


def auc(score, truth):
    t = truth.ravel()
    r = _rankdata(score.ravel())
    npos, nneg = t.sum(), (~t).sum()
    return (r[t].sum() - npos * (npos + 1) / 2.0) / (npos * nneg)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, Y, truth = simulate(rng)
    conf = infer_network(X, standardise(Y), seed=seed)
    marg = np.abs(X.T @ standardise(Y) / len(X))
    single = np.zeros_like(marg)
    for g in range(Y.shape[1]):
        yy = standardise(Y[:, [g]])[:, 0]
        single[:, g] = np.abs(lasso(X, yy, 0.3 * lambda_max(X, yy)))
    called = conf >= 0.8
    return {"item": "144-per-target-lasso-network-inference", "seed": seed,
            "n_cells": int(X.shape[0]), "n_regulators": int(X.shape[1]), "n_targets": int(Y.shape[1]),
            "true_edges": int(truth.sum()),
            "auc_marginal_correlation": _r(auc(marg, truth)),
            "auc_single_lasso_fit": _r(auc(single, truth)),
            "auc_stability_selection": _r(auc(conf, truth)),
            "edges_with_frequency_at_least_0.8": int(called.sum()),
            "of_which_true": int((called & truth).sum()),
            "mean_frequency_true_edges": _r(conf[truth].mean(), 3),
            "mean_frequency_false_edges": _r(conf[~truth].mean(), 3)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
