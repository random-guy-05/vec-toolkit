#!/usr/bin/env python3
"""Methods Kit 033: non-negative matrix factorisation for gene programmes, with k chosen by stability.

NMF writes a non-negative cells x genes count matrix as X ~ W H, where each
row of H is a gene programme (a non-negative weighting of genes) and W says
how much of each programme every cell uses. This item implements the
Lee-Seung multiplicative updates for the Poisson (KL) objective, checks that
the objective never increases, and chooses the number of programmes k by
re-running from many random starts: at the right k the programmes come back
the same every time, at a wrong k they do not.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import itertools
import json

import numpy as np

EPS = 1e-10


def _r(x, d=4):
    return float(round(float(x), d))


def kl_divergence(X, WH):
    """Generalised KL divergence D(X || WH) = sum X log(X / WH) - X + WH (the Poisson deviance / 2)."""
    WH = np.maximum(WH, EPS)
    term = np.where(X > 0, X * np.log(np.maximum(X, EPS) / WH), 0.0)
    return float(np.sum(term - X + WH))


def nmf_kl(X, k, n_iter=300, seed=0, return_history=False):
    """NMF by the Lee-Seung multiplicative updates for the KL objective.

    H <- H * (W^T (X / WH)) / (W^T 1);  W <- W * ((X / WH) H^T) / (1 H^T).
    Each update keeps W, H non-negative and does not increase D(X || WH).
    Returns (W (n, k), H (k, g)) with every row of H rescaled to sum to 1
    (so a programme is a distribution over genes and W carries the counts)."""
    rng = np.random.default_rng(seed)
    n, g = X.shape
    scale = np.sqrt(X.mean() / k)
    W = rng.uniform(0.5, 1.5, (n, k)) * scale
    H = rng.uniform(0.5, 1.5, (k, g)) * scale
    hist = []
    for it in range(n_iter):
        R = X / np.maximum(W @ H, EPS)
        H *= (W.T @ R) / np.maximum(W.sum(0)[:, None], EPS)
        R = X / np.maximum(W @ H, EPS)
        W *= (R @ H.T) / np.maximum(H.sum(1)[None, :], EPS)
        if return_history:
            hist.append(kl_divergence(X, W @ H))
    s = np.maximum(H.sum(1), EPS)
    W, H = W * s[None, :], H / s[:, None]
    return (W, H, hist) if return_history else (W, H)


def cosine_matrix(A, B):
    """Cosine similarity between the rows of A (a, g) and the rows of B (b, g)."""
    An = A / np.maximum(np.linalg.norm(A, axis=1, keepdims=True), EPS)
    Bn = B / np.maximum(np.linalg.norm(B, axis=1, keepdims=True), EPS)
    return An @ Bn.T


def best_match(C):
    """Best one-to-one matching of rows to columns of a square similarity matrix, by brute force
    over permutations (fine for k <= 7). Returns (permutation, similarities of the matched pairs)."""
    k = len(C)
    best, best_p = -np.inf, None
    for p in itertools.permutations(range(k)):
        s = C[np.arange(k), p].sum()
        if s > best:
            best, best_p = s, p
    best_p = np.array(best_p)
    return best_p, C[np.arange(k), best_p]


def programme_stability(X, k, n_restarts=8, n_iter=300, seed=0):
    """Fit NMF from n_restarts random starts. For every pair of runs, match their programmes
    one-to-one and record the worst matched cosine similarity (a split or merged programme
    shows up as a low worst match). Returns (median over pairs of the worst match, list of fits)."""
    fits = [nmf_kl(X, k, n_iter, seed=seed * 1000 + r) for r in range(n_restarts)]
    worst = []
    for a, b in itertools.combinations(range(n_restarts), 2):
        _, sims = best_match(cosine_matrix(fits[a][1], fits[b][1]))
        worst.append(sims.min())
    return float(np.median(worst)), fits


def consensus_dispersion(fits):
    """Brunet-style consensus: assign each cell to its dominant programme in each run, average the
    same-cluster indicator matrices into C, and summarise with the dispersion coefficient
    mean(4 (C - 1/2)^2) of Kim & Park (1 = every run agrees on every pair, 0 = coin flips)."""
    n = len(fits[0][0])
    C = np.zeros((n, n))
    for W, _ in fits:
        lab = np.argmax(W, axis=1)
        C += lab[:, None] == lab[None, :]
    C /= len(fits)
    return float(np.mean(4.0 * (C - 0.5) ** 2))


def make_programme_counts(rng, n_cells=200, n_genes=60, k=4, depth=400.0):
    """Planted programmes: each owns a block of 15 genes (plus a little background on all genes);
    each cell uses mainly one programme (Dirichlet mixing). Counts are Poisson(depth * W H)."""
    block = n_genes // k
    H = np.full((k, n_genes), 0.02)
    for j in range(k):
        H[j, j * block:(j + 1) * block] += rng.uniform(0.5, 1.5, block)
    H /= H.sum(1, keepdims=True)
    dom = rng.integers(0, k, n_cells)
    alpha = np.full((n_cells, k), 0.3)
    alpha[np.arange(n_cells), dom] = 3.0
    U = np.vstack([rng.dirichlet(a) for a in alpha])
    lib = depth * rng.lognormal(0.0, 0.3, n_cells)
    X = rng.poisson(lib[:, None] * (U @ H)).astype(float)
    return X, U, H, dom


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, U, H_true, dom = make_programme_counts(rng)
    out = {"item": "033-nmf-programmes-stability", "seed": seed,
           "data": "200 cells x 60 genes, Poisson counts from 4 planted programmes of 15 genes each"}

    W, H, hist = nmf_kl(X, 4, n_iter=300, seed=seed, return_history=True)
    out["kl_objective"] = {"iteration_1": _r(hist[0], 1), "iteration_10": _r(hist[9], 1),
                           "iteration_100": _r(hist[99], 1), "iteration_300": _r(hist[-1], 1),
                           "largest_increase_between_iterations": _r(max(0.0, np.max(np.diff(hist))), 6)}
    _, sims = best_match(cosine_matrix(H, H_true))
    out["k4_recovery"] = {"matched_cosine_to_planted_programmes": [_r(s, 3) for s in sims],
                          "cells_whose_dominant_programme_is_recovered":
                              _r(np.mean(np.argmax(W / W.sum(1, keepdims=True), 1)
                                                         == best_match(cosine_matrix(H_true, H))[0][np.argmax(U, 1)]), 3)}

    table = {}
    for k in (2, 3, 4, 5, 6):
        stab, fits = programme_stability(X, k, n_restarts=8, n_iter=300, seed=seed)
        table["k_%d" % k] = {"median_worst_matched_cosine": _r(stab, 3),
                             "consensus_dispersion": _r(consensus_dispersion(fits), 3),
                             "mean_kl_over_restarts": _r(np.mean([kl_divergence(X, w @ h) for w, h in fits]), 1)}
    out["choosing_k_8_restarts"] = table
    out["k_with_highest_stability"] = int(max((2, 3, 4, 5, 6), key=lambda k: table["k_%d" % k]["median_worst_matched_cosine"]))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
