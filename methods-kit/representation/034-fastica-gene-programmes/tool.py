#!/usr/bin/env python3
"""Methods Kit 034: FastICA for gene programmes.

Independent component analysis treats a genes x cells matrix as a linear mix
of a few independent, non-Gaussian gene programmes: each programme is a gene
weight vector in which a small set of genes has large weights, and each cell
has some activity of every programme. After whitening, any rotation of the
data is still uncorrelated, so PCA cannot tell the programmes apart; ICA picks
the rotation whose components are as non-Gaussian as possible. This item
implements whitening and the symmetric FastICA fixed-point iteration (log-cosh
contrast), and compares the recovered programmes with PCA components.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import itertools
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def whiten(X, k):
    """Centre each column over rows (genes are the samples), project on the top-k principal axes
    and rescale them to unit variance. Returns (Z (rows, k) with Z^T Z / rows = I, K (cols, k)) where
    Z = (X - mean) @ K."""
    Xc = X - X.mean(0)
    C = Xc.T @ Xc / len(Xc)
    evals, evecs = np.linalg.eigh(C)
    order = np.argsort(evals)[::-1][:k]
    K = evecs[:, order] / np.sqrt(evals[order])
    return Xc @ K, K


def _sym_decorrelate(W):
    """W <- (W W^T)^{-1/2} W, so that the rows of W are orthonormal."""
    s, u = np.linalg.eigh(W @ W.T)
    return (u / np.sqrt(s)) @ u.T @ W


def fastica(Z, seed=0, max_iter=500, tol=1e-8, a=1.0):
    """Symmetric FastICA on whitened data Z (n, k) with g(u) = tanh(a u) (log-cosh contrast).

    Fixed point for every row w of W at once:  w <- E[z g(w^T z)] - E[g'(w^T z)] w,
    then symmetric decorrelation. Returns (W (k, k) orthogonal, n_iter); sources are Z @ W.T."""
    n, k = Z.shape
    W = _sym_decorrelate(np.random.default_rng(seed).standard_normal((k, k)))
    for it in range(1, max_iter + 1):
        U = Z @ W.T
        G = np.tanh(a * U)
        Gp = a * (1.0 - G ** 2)
        W_new = _sym_decorrelate(G.T @ Z / n - Gp.mean(0)[:, None] * W)
        change = np.max(np.abs(np.abs(np.sum(W_new * W, axis=1)) - 1.0))
        W = W_new
        if change < tol:
            break
    return W, it


def ica_programmes(X, k, seed=0):
    """Gene programmes from a (genes, cells) matrix: returns (S (genes, k) unit-variance programmes, each
    signed so its long tail is positive, A (k, cells) cell activities with X - mean ~ S A)."""
    Z, K = whiten(X, k)
    W, _ = fastica(Z, seed=seed)
    S = Z @ W.T
    S *= np.sign(np.sum(S ** 3, axis=0))                       # orient: the heavy tail points up
    Xc = X - X.mean(0)
    A = np.linalg.lstsq(S, Xc, rcond=None)[0]
    return S, A


def pca_programmes(X, k):
    """The top-k whitened principal components over genes, for comparison."""
    return whiten(X, k)[0]


def abs_corr(A, B):
    """|correlation| between the columns of A (n, a) and B (n, b)."""
    A = (A - A.mean(0)) / A.std(0)
    B = (B - B.mean(0)) / B.std(0)
    return np.abs(A.T @ B / len(A))


def matched_corr(S_hat, S_true):
    """Best one-to-one matching (brute force over permutations) of estimated to planted columns; returns
    the matched |correlation| for each planted programme."""
    C = abs_corr(S_hat, S_true)
    k = C.shape[1]
    best = max(itertools.permutations(range(k)), key=lambda p: C[list(p), np.arange(k)].sum())
    return C[list(best), np.arange(k)]


def amari_index(C):
    """Amari-type error of a k x k |correlation| (or |W A|) matrix: 0 when it is a scaled permutation."""
    C = np.abs(C)
    k = len(C)
    rows = np.sum(C.sum(1) / C.max(1) - 1.0)
    cols = np.sum(C.sum(0) / C.max(0) - 1.0)
    return float((rows + cols) / (2 * k * (k - 1)))


def excess_kurtosis(S):
    S = (S - S.mean(0)) / S.std(0)
    return np.mean(S ** 4, axis=0) - 3.0


def make_programmes(rng, n_genes=2000, n_cells=60, k=4, frac_on=0.05, noise=0.3, gaussian=False):
    """Planted programmes over genes: weak Gaussian background plus a sparse set (frac_on of genes) with
    large positive gamma weights. Cells mix them with random non-negative activities. Returns
    (X (genes, cells), S (genes, k), A (k, cells), on (genes, k) membership)."""
    if gaussian:
        S = rng.standard_normal((n_genes, k))
        on = np.zeros((n_genes, k), bool)
    else:
        on = rng.uniform(size=(n_genes, k)) < frac_on
        S = 0.3 * rng.standard_normal((n_genes, k)) + on * rng.gamma(2.0, 1.5, (n_genes, k))
    A = rng.gamma(1.0, 1.0, (k, n_cells))
    X = S @ A + noise * rng.standard_normal((n_genes, n_cells))
    return X, S, A, on


def top_gene_precision(S_hat, on, S_true):
    """For each planted programme, the fraction of the matched estimated programme's top-m genes that are
    planted members (m = number of members)."""
    C = abs_corr(S_hat, S_true)
    k = S_true.shape[1]
    best = max(itertools.permutations(range(k)), key=lambda p: C[list(p), np.arange(k)].sum())
    out = []
    for j in range(k):
        s = S_hat[:, best[j]] * np.sign(np.corrcoef(S_hat[:, best[j]], S_true[:, j])[0, 1])
        m = int(on[:, j].sum())
        out.append(float(on[np.argsort(s)[::-1][:m], j].mean()))
    return out


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, S, A, on = make_programmes(rng)
    out = {"item": "034-fastica-gene-programmes", "seed": seed,
           "data": "2000 genes x 60 cells; 4 sparse, heavy-tailed gene programmes (5% member genes each) mixed by random cell activities, noise sd 0.3"}
    Z, _ = whiten(X, 4)
    W, n_it = fastica(Z, seed=seed)
    S_ica = Z @ W.T
    S_pca = Z
    out["whitening_max_abs_deviation_from_identity_covariance"] = float("%.3g" % np.abs(Z.T @ Z / len(Z) - np.eye(4)).max())
    out["fastica_iterations_to_converge"] = n_it
    out["planted_programme_excess_kurtosis"] = [_r(v, 2) for v in excess_kurtosis(S)]
    out["ica"] = {"matched_abs_correlation": [_r(v, 3) for v in matched_corr(S_ica, S)],
                  "amari_index": _r(amari_index(abs_corr(S_ica, S)), 3),
                  "top_gene_precision": [_r(v, 3) for v in top_gene_precision(S_ica, on, S)],
                  "component_excess_kurtosis": [_r(v, 2) for v in np.sort(excess_kurtosis(S_ica))[::-1]]}
    out["pca"] = {"matched_abs_correlation": [_r(v, 3) for v in matched_corr(S_pca, S)],
                  "amari_index": _r(amari_index(abs_corr(S_pca, S)), 3),
                  "top_gene_precision": [_r(v, 3) for v in top_gene_precision(S_pca, on, S)],
                  "component_excess_kurtosis": [_r(v, 2) for v in np.sort(excess_kurtosis(S_pca))[::-1]]}
    S_hat, A_hat = ica_programmes(X, 4, seed=seed)
    out["cell_activity_matched_abs_correlation"] = [_r(v, 3) for v in matched_corr(A_hat.T, A.T)]

    # Gaussian programmes are not identifiable: any rotation is equally independent
    Xg, Sg, _, _ = make_programmes(np.random.default_rng(seed + 1), gaussian=True)
    Zg, _ = whiten(Xg, 4)
    am = [amari_index(abs_corr(Zg @ fastica(Zg, seed=s)[0].T, Sg)) for s in range(5)]
    out["gaussian_programmes_amari_index_over_5_starts"] = {"min": _r(min(am), 3), "max": _r(max(am), 3)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
