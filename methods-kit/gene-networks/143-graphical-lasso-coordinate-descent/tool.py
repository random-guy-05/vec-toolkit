#!/usr/bin/env python3
"""Methods Kit 143: graphical lasso from scratch by coordinate descent.

The graphical lasso estimates a sparse inverse covariance (precision) matrix by maximising
    log det(Theta) - trace(S Theta) - lambda * ||Theta||_1 .
Zeros in Theta are conditional independences, so the non-zero pattern is a gene network of
direct links. The block coordinate descent of Friedman, Hastie and Tibshirani solves one lasso
regression per gene against the current covariance estimate W, cycling until W stops changing.

This item implements that algorithm with a plain lasso coordinate-descent inner loop, checks
the optimality (KKT) conditions, and recovers a planted sparse network over a lambda path.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def soft(x, t):
    return np.sign(x) * np.maximum(np.abs(x) - t, 0.0)


def lasso_cov(W11, s12, lam, beta, max_iter=500, tol=1e-10):
    """Minimise 0.5 b'W11 b - s12'b + lam |b|_1 by cyclic coordinate descent (warm-started)."""
    beta = beta.copy()
    d = np.diag(W11)
    for _ in range(max_iter):
        change = 0.0
        for k in range(len(beta)):
            r = s12[k] - W11[k] @ beta + d[k] * beta[k]
            new = soft(r, lam) / d[k]
            change = max(change, abs(new - beta[k]))
            beta[k] = new
        if change < tol:
            break
    return beta


def graphical_lasso(S, lam, max_iter=200, tol=1e-8):
    """Graphical lasso (diagonal penalised too). S: (p, p) sample covariance or correlation.

    Returns (Theta, W, n_sweeps): the sparse precision matrix, its inverse estimate W and the
    number of outer sweeps used. Stops when the largest change of W in a sweep is below tol.
    """
    S = np.asarray(S, float)
    p = len(S)
    W = S + lam * np.eye(p)
    B = np.zeros((p, p))
    sweeps = 0
    for sweeps in range(1, max_iter + 1):
        W_prev = W.copy()
        for j in range(p):
            idx = np.arange(p) != j
            beta = lasso_cov(W[np.ix_(idx, idx)], S[idx, j], lam, B[idx, j])
            B[idx, j] = beta
            w12 = W[np.ix_(idx, idx)] @ beta
            W[idx, j] = w12
            W[j, idx] = w12
        if np.abs(W - W_prev).max() < tol:
            break
    Theta = np.zeros((p, p))
    for j in range(p):
        idx = np.arange(p) != j
        t22 = 1.0 / (W[j, j] - W[idx, j] @ B[idx, j])
        Theta[j, j] = t22
        Theta[idx, j] = -B[idx, j] * t22
    Theta = 0.5 * (Theta + Theta.T)
    return Theta, W, sweeps


def objective(S, Theta, lam):
    """Penalised negative log-likelihood (smaller is better)."""
    sign, logdet = np.linalg.slogdet(Theta)
    if sign <= 0:
        return np.inf
    return -logdet + np.trace(S @ Theta) + lam * np.abs(Theta).sum()


def kkt_violation(S, Theta, W, lam, zero_tol=1e-10):
    """Largest violation of the optimality conditions.

    W must equal inv(Theta); diag(W) = diag(S) + lam; where Theta_ij != 0 we need
    W_ij - S_ij = lam sign(Theta_ij); where Theta_ij = 0 we need |W_ij - S_ij| <= lam.
    """
    p = len(S)
    off = ~np.eye(p, dtype=bool)
    nz = (np.abs(Theta) > zero_tol) & off
    v = [np.abs(W @ Theta - np.eye(p)).max(), np.abs(np.diag(W) - np.diag(S) - lam).max()]
    if nz.any():
        v.append(np.abs((W - S)[nz] - lam * np.sign(Theta[nz])).max())
    z = (~nz) & off
    if z.any():
        v.append(max(0.0, np.abs((W - S)[z]).max() - lam))
    return float(max(v))


def random_precision(rng, p, density=0.06, w=0.35):
    A = np.zeros((p, p))
    iu = np.triu_indices(p, 1)
    m = rng.random(len(iu[0])) < density
    A[iu[0][m], iu[1][m]] = rng.choice([-1.0, 1.0], m.sum()) * rng.uniform(0.6, 1.0, m.sum()) * w
    A = A + A.T
    P = A + (0.25 - min(np.linalg.eigvalsh(A)[0], 0.0)) * np.eye(p)
    return P, A != 0


def sample(rng, P, n):
    L = np.linalg.cholesky(np.linalg.inv(P))
    X = rng.normal(size=(n, len(P))) @ L.T
    return (X - X.mean(0)) / X.std(0)


def path_edge_scores(S, lams):
    """Edge score = largest lambda on the grid at which the edge is still present (0 if never)."""
    score = np.zeros_like(S)
    for lam in sorted(lams, reverse=True):
        Theta, _, _ = graphical_lasso(S, lam)
        nz = np.abs(Theta) > 1e-8
        score = np.where((score == 0) & nz, lam, score)
    np.fill_diagonal(score, 0.0)
    return score


def _rankdata(a):
    _, inv, cnt = np.unique(np.asarray(a, float), return_inverse=True, return_counts=True)
    return (np.cumsum(cnt) - (cnt - 1) / 2.0)[inv]


def edge_auc(score, truth):
    iu = np.triu_indices(len(truth), 1)
    t = truth[iu]
    r = _rankdata(score[iu])
    npos, nneg = t.sum(), (~t).sum()
    return (r[t].sum() - npos * (npos + 1) / 2.0) / (npos * nneg)


def run_demo(seed=7, p=24, n=50):
    rng = np.random.default_rng(seed)
    P, truth = random_precision(rng, p)
    X = sample(rng, P, n)
    S = np.corrcoef(X.T)
    iu = np.triu_indices(p, 1)
    rows = {}
    for lam in (0.05, 0.1, 0.2, 0.3, 0.5):
        Th, W, sw = graphical_lasso(S, lam)
        nz = (np.abs(Th) > 1e-8)[iu]
        rows["lambda=%.2f" % lam] = {
            "edges_found": int(nz.sum()), "true_positives": int((nz & truth[iu]).sum()),
            "false_positives": int((nz & ~truth[iu]).sum()),
            "outer_sweeps": int(sw), "kkt_violation": _r(kkt_violation(S, Th, W, lam), 9),
        }
    Th0, W0, _ = graphical_lasso(S, 1e-9)
    grid = [0.02, 0.05, 0.08, 0.12, 0.17, 0.23, 0.3, 0.4]
    return {"item": "143-graphical-lasso-coordinate-descent", "seed": seed, "n_genes": p, "n_cells": n,
            "true_edges": int(truth[iu].sum()),
            "max_abs_diff_from_plain_inverse_at_lambda_0": _r(np.abs(Th0 - np.linalg.inv(S)).max(), 6),
            "by_lambda": rows,
            "path_auc_edge_recovery": _r(edge_auc(path_edge_scores(S, grid), truth)),
            "plain_inverse_auc": _r(edge_auc(np.abs(np.linalg.inv(S)), truth))}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
