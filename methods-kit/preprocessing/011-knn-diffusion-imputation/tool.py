#!/usr/bin/env python3
"""Methods Kit 011: kNN diffusion imputation and the false gene-gene correlations it creates.

Diffusion imputation (MAGIC) replaces each cell's expression by an average over its
graph neighbourhood: build a kNN affinity from PCA coordinates, turn it into a Markov
matrix M, and return M^t X. Averaging removes sampling noise, so genes that follow the
cell state are recovered better. The cost is that every imputed gene is now a smooth
function on the same graph, and smooth functions correlate with each other by chance.
For two independent noise genes the expected squared correlation after smoothing is

    E[r^2] ~= tr(A^2) / tr(A)^2,   A = S' H S,  S = M^t,  H = centring matrix

which is 1/(n-1) without smoothing and grows quickly with t (the ratio form is a
first-order approximation that slightly overstates E[r^2] once it gets large). This item implements the
imputation, checks that formula, and measures recovery and false correlation together.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def log_normalise(X, scale=1e4):
    """log1p of counts scaled to `scale` per cell (library-size normalisation)."""
    lib = X.sum(1, keepdims=True)
    return np.log1p(X / np.maximum(lib, 1) * scale)


def pca(Y, n_comp):
    """Top `n_comp` principal-component scores of Y (cells, genes) via SVD of the centred matrix."""
    Z = Y - Y.mean(0)
    U, s, _ = np.linalg.svd(Z, full_matrices=False)
    return U[:, :n_comp] * s[:n_comp]


def diffusion_operator(P, knn=5, decay=10.0):
    """Row-stochastic Markov matrix from coordinates P (cells, dims).

    Adaptive alpha-decay kernel as in MAGIC: sigma_i is the distance from cell i to its
    `knn`-th neighbour, K_ij = exp(-(d_ij / sigma_i)^decay), symmetrised as (K + K') / 2
    and divided by row sums.
    """
    sq = (P * P).sum(1)
    D = np.sqrt(np.maximum(sq[:, None] + sq[None, :] - 2 * P @ P.T, 0))
    sigma = np.sort(D, axis=1)[:, knn]                        # column 0 is the cell itself
    K = np.exp(-(D / sigma[:, None]) ** decay)
    K = (K + K.T) / 2
    return K / K.sum(1, keepdims=True)


def diffuse(M, X, t):
    """M^t X by repeated multiplication (t = 0 returns X)."""
    out = np.array(X, float)
    for _ in range(t):
        out = M @ out
    return out


def expected_null_r2(M, t):
    """Expected squared correlation of two independent iid genes after t diffusion steps."""
    S = np.linalg.matrix_power(M, t)
    HS = S - S.mean(0)
    A = HS.T @ HS
    return float(np.trace(A @ A) / np.trace(A) ** 2)


def corr_columns(A, B):
    """Pearson correlation between every column of A and every column of B."""
    A = (A - A.mean(0)) / A.std(0)
    B = (B - B.mean(0)) / B.std(0)
    return A.T @ B / len(A)


def simulate(seed, n_cells=600, n_signal=60, n_null=60, depth=800):
    """Cells along a 1D trajectory (latent time in [0, 1]) sampled with Poisson counts.

    Signal genes follow sigmoids of latent time with random centres, slopes and directions;
    null genes have the same mean in every cell and are independent of everything.
    Returns counts, latent time and the true expected expression per cell (for depth 1e4).
    """
    rng = np.random.default_rng(seed)
    tau = np.sort(rng.random(n_cells))
    centre = rng.uniform(0.15, 0.85, n_signal)
    slope = rng.uniform(8, 25, n_signal) * rng.choice([-1, 1], n_signal)
    base = rng.uniform(0.5, 3.0, n_signal + n_null)
    rel = np.empty((n_cells, n_signal + n_null))
    rel[:, :n_signal] = base[:n_signal] * (0.2 + 4.0 / (1 + np.exp(-slope * (tau[:, None] - centre))))
    rel[:, n_signal:] = base[n_signal:]
    lib = depth * np.exp(rng.normal(0, 0.3, n_cells))
    mean = rel / rel.sum(1, keepdims=True) * lib[:, None]
    X = rng.poisson(mean).astype(float)
    truth = np.log1p(rel / rel.sum(1, keepdims=True) * 1e4)
    return X, tau, truth, n_signal


def analyse(seed, ts=(0, 1, 3, 9, 27), n_pcs=10, knn=5):
    X, tau, truth, ns = simulate(seed)
    Y = log_normalise(X)
    M = diffusion_operator(pca(Y, n_pcs), knn=knn)
    noise = np.random.default_rng(seed + 1000).normal(size=(len(Y), 200))   # iid genes, independent of the graph
    iu_n = np.triu_indices(200, 1)
    rows = []
    for t in ts:
        Yi = diffuse(M, Y, t)
        rec = np.mean([np.corrcoef(Yi[:, g], truth[:, g])[0, 1] for g in range(ns)])
        C = corr_columns(Yi[:, ns:], Yi[:, ns:])
        iu = np.triu_indices(C.shape[0], 1)
        null_r = C[iu]
        cross = corr_columns(Yi[:, :ns], Yi[:, ns:]).ravel()
        Zn = diffuse(M, noise, t)
        rows.append({"t": t,
                     "signal_gene_corr_with_truth": _r(rec, 3),
                     "expected_r2_formula": _r(expected_null_r2(M, t), 4),
                     "iid_noise_pairs_mean_r2": _r(np.mean(corr_columns(Zn, Zn)[iu_n] ** 2), 4),
                     "null_gene_pairs_mean_r2": _r(np.mean(null_r ** 2), 4),
                     "null_pairs_frac_abs_r_gt_0.3": _r(np.mean(np.abs(null_r) > 0.3), 3),
                     "signal_null_pairs_frac_abs_r_gt_0.3": _r(np.mean(np.abs(cross) > 0.3), 3)})
    return rows, len(Y)


def run_demo(seed=7):
    rows, n = analyse(seed)
    return {"item": "011-knn-diffusion-imputation", "seed": seed, "n_cells": n,
            "genes": {"signal_along_trajectory": 60, "null_constant_mean": 60, "iid_gaussian_noise": 200},
            "by_diffusion_time": rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
