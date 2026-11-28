#!/usr/bin/env python3
"""Methods Kit 031: what a 2D embedding distorts, global distances and cluster sizes.

Neighbour-based embeddings such as t-SNE are built to keep each cell's nearest
neighbours together. Nothing in their objective asks them to keep the size of
a cluster or the distance between two clusters, and in practice they do not.
This teaching item builds three planted configurations with a known answer:
clusters that differ only in spread, clusters at very different distances, and
clusters that differ only in cell number. It embeds each with PCA (a linear
projection, which keeps these quantities when the structure lies near a plane)
and with a small exact t-SNE, and measures the ratios in the data and in each
map side by side.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=3):
    return float(round(float(x), d))


# ---------------------------------------------------------------- embeddings

def sq_dists(X):
    s = (X * X).sum(1)
    return np.maximum(s[:, None] + s[None, :] - 2 * X @ X.T, 0.0)


def pca(X, n_components=2):
    """Projection onto the top principal components (scores, not whitened)."""
    Xc = X - X.mean(0)
    U, s, _ = np.linalg.svd(Xc, full_matrices=False)
    return U[:, :n_components] * s[:n_components]


def _joint_p(X, perplexity, n_steps=60):
    n = len(X)
    D = sq_dists(X)
    np.fill_diagonal(D, np.inf)
    D = D - D.min(1, keepdims=True)
    lo, hi = np.full(n, -30.0), np.full(n, 30.0)
    target = np.log(perplexity)
    for _ in range(n_steps):
        beta = np.exp(0.5 * (lo + hi))[:, None]
        E = np.exp(-D * beta)
        S = E.sum(1, keepdims=True)
        P = E / S
        H = np.log(S[:, 0]) + beta[:, 0] * np.sum(np.where(P > 0, P * np.where(np.isinf(D), 0, D), 0.0), 1)
        wide = H > target
        mid = 0.5 * (lo + hi)
        lo, hi = np.where(wide, mid, lo), np.where(wide, hi, mid)
    return np.maximum((P + P.T) / (2 * n), 1e-12)


def tsne(X, perplexity=30.0, n_iter=400, seed=0):
    """Compact exact t-SNE (see item 028 for the commented version): PCA start, early exaggeration 12 for
    100 iterations, momentum 0.5 then 0.8, adaptive gains, learning rate max(n/12, 50)."""
    n = len(X)
    P = _joint_p(X, perplexity)
    Y = pca(X)
    Y = 1e-2 * Y / Y[:, 0].std() + 1e-4 * np.random.default_rng(seed).standard_normal((n, 2))
    vel, gains, lr = np.zeros_like(Y), np.ones_like(Y), max(n / 12.0, 50.0)
    for it in range(n_iter):
        num = 1.0 / (1.0 + sq_dists(Y))
        np.fill_diagonal(num, 0.0)
        Q = num / num.sum()
        M = ((12.0 if it < 100 else 1.0) * P - Q) * num
        g = 4.0 * (M.sum(1)[:, None] * Y - M @ Y)
        gains = np.maximum(np.where(np.sign(g) != np.sign(vel), gains + 0.2, gains * 0.8), 0.01)
        vel = (0.5 if it < 100 else 0.8) * vel - lr * gains * g
        Y = Y + vel
        Y -= Y.mean(0)
    return Y


# ---------------------------------------------------------------- measures

def rms_radius(Z, lab):
    """Root-mean-square distance of each cluster's cells from the cluster centroid, per label (sorted)."""
    return np.array([np.sqrt(((Z[lab == c] - Z[lab == c].mean(0)) ** 2).sum(1).mean()) for c in np.unique(lab)])


def centroid_distances(Z, lab):
    C = np.array([Z[lab == c].mean(0) for c in np.unique(lab)])
    return np.sqrt(sq_dists(C))


def shepard_correlation(X, Y):
    """Pearson correlation of all pairwise distances, data versus map."""
    iu = np.triu_indices(len(X), 1)
    return float(np.corrcoef(np.sqrt(sq_dists(X))[iu], np.sqrt(sq_dists(Y))[iu])[0, 1])


# ---------------------------------------------------------------- planted configurations

def spread_config(rng, per=60, d=10, sds=(0.5, 1.5, 4.5), sep=60.0):
    """Three equally sized clusters that differ only in spread, far apart from each other."""
    C = np.zeros((3, d))
    C[1, 0], C[2, 1] = sep, sep
    lab = np.repeat(np.arange(3), per)
    X = C[lab] + rng.standard_normal((3 * per, d)) * np.asarray(sds)[lab][:, None]
    return X, lab


def distance_config(rng, per=60, d=10, near=10.0, far=60.0):
    """Clusters A, B, C (sd 1): A-B centres `near` apart, A-C `far` apart, at right angles."""
    C = np.zeros((3, d))
    C[1, 0], C[2, 1] = near, far
    lab = np.repeat(np.arange(3), per)
    return C[lab] + rng.standard_normal((3 * per, d)), lab


def count_config(rng, counts=(30, 150), d=10, sep=30.0):
    """Two clusters with the same spread (sd 1) and very different numbers of cells."""
    C = np.zeros((2, d))
    C[1, 0] = sep
    lab = np.repeat(np.arange(2), counts)
    return C[lab] + rng.standard_normal((len(lab), d)), lab


PERPLEXITIES = (5, 30, 55)


def compare(X, seed, perplexities=PERPLEXITIES):
    """The data themselves, their PCA map and a t-SNE map at each perplexity."""
    maps = {"data": X, "pca_2d": pca(X)}
    for p in perplexities:
        maps["tsne_2d_perplexity_%d" % p] = tsne(X, float(p), seed=seed)
    return maps


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    out = {"item": "031-embedding-distortions", "seed": seed, "n_dimensions": 10}

    # 1. cluster spread
    X, lab = spread_config(rng)
    res = {}
    for name, Z in compare(X, seed).items():
        r = rms_radius(Z, lab)
        res[name] = {"rms_radius_by_cluster": [_r(v, 2) for v in r], "largest_over_smallest": _r(r[2] / r[0], 2)}
    out["1_spread_sd_0.5_1.5_4.5"] = res

    # 2. distances between clusters
    X, lab = distance_config(rng)
    res = {}
    for name, Z in compare(X, seed).items():
        D = centroid_distances(Z, lab)
        res[name] = {"A_to_B": _r(D[0, 1], 2), "A_to_C": _r(D[0, 2], 2), "far_over_near": _r(D[0, 2] / D[0, 1], 2)}
        if name != "data":
            res[name]["shepard_correlation_all_pairs"] = _r(shepard_correlation(X, Z), 3)
    out["2_distances_A_B_10_A_C_60"] = res

    # 3. cell number
    X, lab = count_config(rng)
    res = {}
    for name, Z in compare(X, seed).items():
        r = rms_radius(Z, lab)
        res[name] = {"rms_radius_30_cells": _r(r[0], 2), "rms_radius_150_cells": _r(r[1], 2),
                     "large_over_small": _r(r[1] / r[0], 2)}
    out["3_counts_30_vs_150_same_spread"] = res
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
