#!/usr/bin/env python3
"""Methods Kit 142: partial correlations with Ledoit-Wolf shrinkage.

Partial correlation removes the part of a gene-gene correlation that is explained by all other
genes, so it points at direct links. It needs the inverse of the covariance matrix, which does not
exist when there are more genes than cells and is very noisy when there are only a few more cells
than genes. Shrinking the sample covariance toward a scaled identity, with an analytically chosen
amount, gives a well-conditioned estimate.

This item implements the Ledoit-Wolf shrinkage intensity for the identity target, partial
correlations from the shrunk precision matrix, and a planted-network comparison against the
pseudo-inverse of the raw sample covariance.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def ledoit_wolf(X):
    """Ledoit-Wolf covariance shrinkage toward mu * I. X: (n_cells, n_genes).

    Returns (shrunk covariance, delta) with shrunk = (1 - delta) S + delta mu I, S the 1/n sample
    covariance, mu = trace(S)/p, delta = b2 / d2 where d2 = ||S - mu I||^2 / p is the spread of S
    around the target and b2 = (1/n^2) sum_k ||x_k x_k' - S||^2 / p estimates the part of d2
    that is pure sampling noise (capped at d2).
    """
    X = np.asarray(X, float)
    n, p = X.shape
    Xc = X - X.mean(0)
    S = Xc.T @ Xc / n
    mu = np.trace(S) / p
    d2 = ((S - mu * np.eye(p)) ** 2).sum() / p
    sq = (Xc ** 2).sum(1)                       # |x_k|^2
    b2 = (np.sum(sq ** 2) - n * (S ** 2).sum()) / (n ** 2 * p)
    b2 = min(b2, d2)
    delta = 0.0 if d2 == 0 else b2 / d2
    return (1 - delta) * S + delta * mu * np.eye(p), float(delta)


def partial_correlation(P):
    """Partial correlations from a precision matrix: -P_ij / sqrt(P_ii P_jj), diagonal set to 1."""
    d = np.sqrt(np.diag(P))
    R = -P / np.outer(d, d)
    np.fill_diagonal(R, 1.0)
    return R


def pcor_ledoit_wolf(X):
    cov, delta = ledoit_wolf(X)
    return partial_correlation(np.linalg.inv(cov)), delta


def pcor_pinv(X):
    """Baseline: pseudo-inverse of the raw sample covariance."""
    Xc = X - X.mean(0)
    return partial_correlation(np.linalg.pinv(Xc.T @ Xc / len(X)))


def random_precision(rng, p, density=0.05, w=0.3):
    """Sparse symmetric positive-definite precision matrix with random-sign off-diagonals."""
    A = np.zeros((p, p))
    iu = np.triu_indices(p, 1)
    m = rng.random(len(iu[0])) < density
    A[iu[0][m], iu[1][m]] = rng.choice([-1.0, 1.0], m.sum()) * rng.uniform(0.5, 1.0, m.sum()) * w
    A = A + A.T
    lam = np.linalg.eigvalsh(A)[0]
    P = A + (0.2 - min(lam, 0.0)) * np.eye(p)
    return P, A != 0


def sample_gaussian(rng, P, n):
    L = np.linalg.cholesky(np.linalg.inv(P))
    return rng.normal(size=(n, len(P))) @ L.T


def _rankdata(a):
    _, inv, cnt = np.unique(np.asarray(a, float), return_inverse=True, return_counts=True)
    return (np.cumsum(cnt) - (cnt - 1) / 2.0)[inv]


def edge_auc(M, truth):
    iu = np.triu_indices(len(truth), 1)
    t = truth[iu]
    s = np.abs(M[iu])
    r = _rankdata(s)
    npos, nneg = t.sum(), (~t).sum()
    return (r[t].sum() - npos * (npos + 1) / 2.0) / (npos * nneg)


def run_demo(seed=7, p=50):
    rng = np.random.default_rng(seed)
    P, truth = random_precision(rng, p)
    true_pc = partial_correlation(P)
    rows = {}
    for n in (30, 45, 100, 400):
        X = sample_gaussian(rng, P, n)
        pc_lw, delta = pcor_ledoit_wolf(X)
        pc_pi = pcor_pinv(X)
        iu = np.triu_indices(p, 1)
        rows["n=%d" % n] = {
            "shrinkage_delta": _r(delta, 3),
            "auc_edges_ledoit_wolf": _r(edge_auc(pc_lw, truth)),
            "auc_edges_pinv_sample_cov": _r(edge_auc(pc_pi, truth)),
            "rmse_partial_corr_ledoit_wolf": _r(np.sqrt(np.mean((pc_lw[iu] - true_pc[iu]) ** 2))),
            "rmse_partial_corr_pinv": _r(np.sqrt(np.mean((pc_pi[iu] - true_pc[iu]) ** 2))),
        }
    return {"item": "142-partial-correlation-ledoit-wolf", "seed": seed, "n_genes": p,
            "true_edges": int(truth[np.triu_indices(p, 1)].sum()), "by_sample_size": rows}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
