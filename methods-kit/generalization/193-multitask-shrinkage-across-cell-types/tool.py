#!/usr/bin/env python3
"""Methods Kit 193: multi-task shrinkage across cell types.

You want one regression per cell type (say, expression of a gene from a set
of covariates), but some types have only a handful of cells. Fitting each
type alone is noisy for the rare ones; pooling all types into one model
ignores real differences. Hierarchical shrinkage writes each type's weights
as w_k = w0 + d_k with a ridge penalty lam on the deviations d_k. lam = 0
gives separate fits, lam -> infinity gives the pooled fit, and a value in
between lets rare types borrow strength from the shared w0. lam is chosen by
leave-one-out error, which has a closed form because the model is linear.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def _aug(X):
    return np.c_[np.ones(len(X)), X]


def stacked_design(Xs):
    """Design for theta = [w0, d_1, ..., d_K] (each block has d+1 entries)."""
    As = [_aug(X) for X in Xs]
    p, K = As[0].shape[1], len(As)
    D = np.zeros((sum(len(A) for A in As), p * (K + 1)))
    r = 0
    for k, A in enumerate(As):
        D[r:r + len(A), :p] = A
        D[r:r + len(A), p * (k + 1):p * (k + 2)] = A
        r += len(A)
    return D, p


def fit_multitask(Xs, ys, lam):
    """Shrinkage fit. Returns (w0, W) with W[k] the weights (intercept first)
    of task k. w0 is (almost) unpenalised."""
    D, p = stacked_design(Xs)
    y = np.concatenate(ys)
    pen = np.r_[np.full(p, 1e-8), np.full(D.shape[1] - p, lam)]
    theta = np.linalg.solve(D.T @ D + np.diag(pen), D.T @ y)
    w0 = theta[:p]
    return w0, np.array([w0 + theta[p * (k + 1):p * (k + 2)] for k in range(len(Xs))])


def loo_mse(Xs, ys, lam):
    """Exact leave-one-cell-out MSE of the shrinkage fit (hat-matrix shortcut)."""
    D, p = stacked_design(Xs)
    y = np.concatenate(ys)
    pen = np.r_[np.full(p, 1e-8), np.full(D.shape[1] - p, lam)]
    M = np.linalg.solve(D.T @ D + np.diag(pen), D.T)
    h = np.einsum("ij,ji->i", D, M)
    res = y - D @ (M @ y)
    return float(np.mean((res / (1 - h)) ** 2))


def choose_lambda(Xs, ys, grid=None):
    grid = np.logspace(-2, 5, 29) if grid is None else grid
    errs = [loo_mse(Xs, ys, g) for g in grid]
    return float(grid[int(np.argmin(errs))])


def separate_ridge(Xs, ys):
    """Baseline: per-task ridge toward zero with its own leave-one-out lambda."""
    W = []
    for X, y in zip(Xs, ys):
        A = _aug(X)
        best = None
        for lam in np.logspace(-2, 3, 21):
            P = lam * np.eye(A.shape[1])
            P[0, 0] = 0
            M = np.linalg.solve(A.T @ A + P, A.T)
            h = np.einsum("ij,ji->i", A, M)
            e = np.mean(((y - A @ (M @ y)) / (1 - h)) ** 2)
            if best is None or e < best[0]:
                best = (e, M @ y)
        W.append(best[1])
    return np.array(W)


def pooled_ols(Xs, ys):
    A = np.vstack([_aug(X) for X in Xs])
    return np.linalg.lstsq(A, np.concatenate(ys), rcond=None)[0]


def make_tasks(rng, n_k, d, delta_sd, noise=0.5, n_test=2000):
    w0 = rng.normal(0, 1, d + 1)
    Wt = w0 + rng.normal(0, delta_sd, (len(n_k), d + 1))
    Xs = [rng.normal(size=(n, d)) for n in n_k]
    ys = [_aug(X) @ Wt[k] + rng.normal(0, noise, len(X)) for k, X in enumerate(Xs)]
    Xt = [rng.normal(size=(n_test, d)) for _ in n_k]
    yt = [_aug(X) @ Wt[k] + rng.normal(0, noise, n_test) for k, X in enumerate(Xt)]
    return Xs, ys, Xt, yt


N_K = [6, 8, 12, 20, 30, 50, 80, 120]


def evaluate(seed, delta_sd, d=10, n_k=N_K):
    rng = np.random.default_rng(seed)
    Xs, ys, Xt, yt = make_tasks(rng, n_k, d, delta_sd)
    lam = choose_lambda(Xs, ys)
    _, Wsh = fit_multitask(Xs, ys, lam)
    Wsep = separate_ridge(Xs, ys)
    wp = pooled_ols(Xs, ys)
    err = lambda W: np.array([np.mean((_aug(Xt[k]) @ (W[k] if W.ndim == 2 else W) - yt[k]) ** 2) for k in range(len(n_k))])
    return {"lam": lam, "shrunk": err(Wsh), "separate": err(Wsep), "pooled": err(wp)}


def run_demo(seed=7):
    out = {"item": "193-multitask-shrinkage-across-cell-types", "seed": seed, "cells_per_type": N_K, "n_features": 10,
           "note": "mean test MSE over 20 repeats; noise variance is 0.25; rare = the 4 types with <= 20 cells"}
    for delta_sd in (0.0, 0.3, 1.5):
        rs = [evaluate(seed * 100 + r, delta_sd) for r in range(20)]
        row = {"median_lambda": float("%.3g" % np.median([r["lam"] for r in rs]))}
        for m in ("separate", "pooled", "shrunk"):
            e = np.mean([r[m] for r in rs], 0)
            row[m + "_rare_types"] = _r(e[:4].mean())
            row[m + "_common_types"] = _r(e[4:].mean())
        out["deviation_sd_%.1f" % delta_sd] = row
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
