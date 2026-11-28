#!/usr/bin/env python3
"""Methods Kit 028: exact t-SNE in NumPy and the effect of perplexity.

t-SNE places cells in 2D so that the neighbourhood distribution of each cell in
the data (a Gaussian whose width is tuned to a target perplexity) matches the
neighbourhood distribution in the map (a heavy-tailed Student-t kernel), by
minimising the KL divergence between the two. This item implements the exact
O(n^2) algorithm: perplexity calibration by bisection, symmetrised affinities,
the analytic gradient, momentum with adaptive gains and early exaggeration.
It checks the gradient against finite differences and shows what perplexity
does to local detail, fragmentation and global arrangement.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def sq_dists(X):
    s = (X * X).sum(1)
    return np.maximum(s[:, None] + s[None, :] - 2 * X @ X.T, 0.0)


def conditional_p(D2, perplexity, n_steps=80):
    """Row-conditional affinities p_{j|i} with a Gaussian of precision beta_i chosen by bisection
    on log-precision so that exp(H(P_i)) = perplexity. Returns (P (n, n), beta (n,))."""
    n = len(D2)
    target = np.log(perplexity)
    lo = np.full(n, -30.0)
    hi = np.full(n, 30.0)
    D = D2 + np.where(np.eye(n, dtype=bool), np.inf, 0.0)         # self excluded
    # shift each row by its nearest squared distance for numerical stability
    shift = np.min(np.where(np.isinf(D), np.inf, D), axis=1, keepdims=True)
    for _ in range(n_steps):
        mid = 0.5 * (lo + hi)
        beta = np.exp(mid)[:, None]
        E = np.exp(-(D - shift) * beta)
        S = E.sum(1, keepdims=True)
        P = E / S
        with np.errstate(divide="ignore", invalid="ignore"):
            H = np.log(S[:, 0]) + beta[:, 0] * np.sum(np.where(P > 0, P * (D - shift), 0.0), axis=1)
        too_wide = H > target                                      # entropy too high: increase precision
        lo = np.where(too_wide, mid, lo)
        hi = np.where(too_wide, hi, mid)
    return P, np.exp(0.5 * (lo + hi))


def joint_p(X, perplexity):
    P, _ = conditional_p(sq_dists(X), perplexity)
    n = len(X)
    P = (P + P.T) / (2.0 * n)
    return np.maximum(P, 1e-12)


def q_matrix(Y):
    num = 1.0 / (1.0 + sq_dists(Y))
    np.fill_diagonal(num, 0.0)
    return num / num.sum(), num


def kl_divergence(P, Y):
    Q, _ = q_matrix(Y)
    m = ~np.eye(len(P), dtype=bool)
    return float(np.sum(P[m] * np.log(P[m] / np.maximum(Q[m], 1e-300))))


def gradient(P, Y):
    """dKL/dy_i = 4 sum_j (p_ij - q_ij)(y_i - y_j) / (1 + |y_i - y_j|^2)."""
    Q, num = q_matrix(Y)
    M = (P - Q) * num
    return 4.0 * (M.sum(1)[:, None] * Y - M @ Y)


def tsne(X, perplexity=30.0, n_iter=500, seed=0, lr=None, exaggeration=12.0, exaggeration_iters=100,
         return_history=False):
    """Exact t-SNE. lr=None uses max(n / exaggeration, 50). PCA initialisation (scaled to sd 1e-2), momentum 0.5 then 0.8, Jacobs gains."""
    n = len(X)
    lr = max(n / exaggeration, 50.0) if lr is None else lr      # n / alpha rule of thumb (Belkina et al. 2019)
    P = joint_p(X, perplexity)
    Xc = X - X.mean(0)
    U, s, _ = np.linalg.svd(Xc, full_matrices=False)
    Y = U[:, :2] * s[:2]
    Y = 1e-2 * Y / Y[:, 0].std()
    Y = Y + 1e-4 * np.random.default_rng(seed).standard_normal(Y.shape)
    vel = np.zeros_like(Y)
    gains = np.ones_like(Y)
    hist = []
    for it in range(n_iter):
        Pe = P * (exaggeration if it < exaggeration_iters else 1.0)
        g = gradient(Pe, Y)
        mom = 0.5 if it < exaggeration_iters else 0.8
        gains = np.where(np.sign(g) != np.sign(vel), gains + 0.2, gains * 0.8)
        gains = np.maximum(gains, 0.01)
        vel = mom * vel - lr * gains * g
        Y = Y + vel
        Y = Y - Y.mean(0)
        if return_history and (it % 50 == 49):
            hist.append((it + 1, kl_divergence(P, Y)))
    return (Y, P, hist) if return_history else (Y, P)


def knn_overlap(Xhigh, Y, k=10):
    """Mean fraction of each cell's k nearest neighbours in the data that are also its k nearest in the map."""
    def knn(Z):
        D = sq_dists(Z)
        np.fill_diagonal(D, np.inf)
        return np.argsort(D, axis=1)[:, :k]
    a, b = knn(Xhigh), knn(Y)
    return float(np.mean([len(set(a[i]) & set(b[i])) / k for i in range(len(a))]))


def n_components(Y, k=5):
    """Connected components of the symmetrised kNN graph of the map (a fragmentation count)."""
    D = sq_dists(Y)
    np.fill_diagonal(D, np.inf)
    idx = np.argsort(D, axis=1)[:, :k]
    n = len(Y)
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for i in range(n):
        for j in idx[i]:
            parent[find(i)] = find(int(j))
    return len({find(i) for i in range(n)})


def pair_distance_correlation(X, Y):
    iu = np.triu_indices(len(X), 1)
    return float(np.corrcoef(np.sqrt(sq_dists(X))[iu], np.sqrt(sq_dists(Y))[iu])[0, 1])


def make_hierarchical_clusters(rng, per=60, d=15):
    """Four clusters: two close pairs far from each other (a two-level hierarchy)."""
    c = np.zeros((4, d))
    c[1, 0] = 5.0
    c[2, 1] = 25.0
    c[3, 1] = 25.0
    c[3, 0] = 5.0
    X = np.vstack([c[i] + rng.standard_normal((per, d)) for i in range(4)])
    return X, np.repeat(np.arange(4), per)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, lab = make_hierarchical_clusters(rng)
    out = {"item": "028-exact-tsne-perplexity", "seed": seed, "n_cells": len(X),
           "layout": "four clusters of 60 cells: two close pairs (centres 5 apart) 25 apart from each other"}

    # perplexity calibration check
    P, beta = conditional_p(sq_dists(X), 30.0)
    H = -np.sum(np.where(P > 0, P * np.log(np.where(P > 0, P, 1)), 0.0), axis=1)
    out["perplexity_calibration_target_30"] = {"min": _r(np.exp(H).min(), 5), "max": _r(np.exp(H).max(), 5)}

    # gradient check
    Pj = joint_p(X[:40], 10.0)
    Y0 = np.random.default_rng(seed).standard_normal((40, 2))
    g = gradient(Pj, Y0)
    num = np.zeros_like(Y0)
    for i in range(3):
        for c in range(2):
            Yp, Ym = Y0.copy(), Y0.copy()
            Yp[i, c] += 1e-5
            Ym[i, c] -= 1e-5
            num[i, c] = (kl_divergence(Pj, Yp) - kl_divergence(Pj, Ym)) / 2e-5
    out["gradient_max_abs_error_vs_finite_differences"] = float("%.3g" % np.abs(g[:3] - num[:3]).max())

    res = {}
    for perp in (2, 10, 30, 80):
        Y, P, hist = tsne(X, perp, n_iter=500, seed=seed, return_history=True)
        res["perplexity_%d" % perp] = {
            "final_kl": _r(kl_divergence(P, Y), 4),
            "kl_every_50_iterations_200_to_500": [_r(h[1], 3) for h in hist[3:]],
            "knn10_overlap_with_data": _r(knn_overlap(X, Y, 10), 3),
            "map_components_of_5nn_graph": n_components(Y, 5),
            "pairwise_distance_correlation_global": _r(pair_distance_correlation(X, Y), 3)}
    out["by_perplexity"] = res
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
