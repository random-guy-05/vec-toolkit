#!/usr/bin/env python3
"""Methods Kit 061: diffusion pseudotime from a root cell.

Diffusion pseudotime (DPT) orders cells by a random-walk distance to a chosen
root cell. Unlike a straight-line distance it follows the curved manifold the
cells lie on, and it sums over all walk lengths, so it is less sensitive to
noise in single steps. This item builds the adaptive Gaussian kernel, the
diffusion eigendecomposition, the DPT distance in closed spectral form, and
checks it against the explicit sum of random-walk powers.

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


def adaptive_kernel(X, k=10, density_norm=True):
    """Gaussian kernel with a local width sigma_i = distance to the k-th neighbour
    (Haghverdi et al. 2015 form): K_ij = sqrt(2 s_i s_j / (s_i^2 + s_j^2)) exp(-d_ij^2 / (s_i^2 + s_j^2)).
    With density_norm the kernel is divided by q_i q_j (q = row sums), which
    removes the pull of dense regions (diffusion-map alpha = 1)."""
    D2 = sq_dists(X)
    sig = np.sqrt(np.sort(D2, axis=1)[:, k])
    s2 = sig[:, None] ** 2 + sig[None, :] ** 2
    K = np.sqrt(2 * sig[:, None] * sig[None, :] / s2) * np.exp(-D2 / s2)
    np.fill_diagonal(K, 0.0)
    if density_norm:
        q = K.sum(1)
        K = K / np.outer(q, q)
    return K


def diffusion_eigs(K):
    """Eigen-decomposition of the random walk P = D^-1 K. Returns eigenvalues
    (descending, first = 1) and right eigenvectors psi (columns) normalised so
    that sum_i pi_i psi_k(i)^2 = 1 with pi = degree / total degree."""
    d = K.sum(1)
    S = K / np.sqrt(np.outer(d, d))
    w, V = np.linalg.eigh((S + S.T) / 2)
    o = np.argsort(-w)
    w, V = w[o], V[:, o]
    psi = V / np.sqrt(d)[:, None] * np.sqrt(d.sum())
    return w, psi


def dpt_from_root(K, root, eps=1e-9):
    """DPT distance of every cell to `root`:
    dpt(x, y)^2 = sum_{k>=1} (lam_k / (1 - lam_k))^2 (psi_k(x) - psi_k(y))^2."""
    w, psi = diffusion_eigs(K)
    w, psi = w[1:], psi[:, 1:]
    f = w / np.maximum(1.0 - w, eps)
    diff = psi - psi[root]
    return np.sqrt(((diff * f) ** 2).sum(1))


def dpt_reference(K, root):
    """Same quantity from the definition: M = sum_{t>=1} (P^t - 1 pi^T) = (I - P + 1 pi^T)^-1 - I,
    and dpt^2(x, y) = sum_z (M[x, z] - M[y, z])^2 / pi_z."""
    n = len(K)
    d = K.sum(1)
    P = K / d[:, None]
    pi = d / d.sum()
    M = np.linalg.inv(np.eye(n) - P + np.outer(np.ones(n), pi)) - np.eye(n)
    return np.sqrt((((M - M[root]) ** 2) / pi[None, :]).sum(1))


def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    return float(np.corrcoef(ra, rb)[0, 1])


def horseshoe(n, rng, noise=0.04, extra_dims=8, sweep=1.5 * np.pi):
    """Cells on an arc of a circle (angle 0..sweep) with noise and noisy extra dimensions.
    Returns X (n, 2 + extra_dims) and the true arc position t in [0, 1]."""
    t = np.sort(rng.random(n))
    th = t * sweep
    X = np.c_[np.cos(th), np.sin(th)] + rng.normal(0, noise, (n, 2))
    X = np.c_[X, rng.normal(0, noise, (n, extra_dims))]
    return X, t


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, t = horseshoe(400, rng)
    K = adaptive_kernel(X, k=10)
    root = 0
    dpt = dpt_from_root(K, root)
    eu = np.linalg.norm(X - X[root], axis=1)
    mid = int(np.argmin(np.abs(t - 0.5)))
    dpt_mid = dpt_from_root(K, mid)
    ref = dpt_reference(K, root)
    w, _ = diffusion_eigs(K)
    return {
        "item": "061-diffusion-pseudotime", "seed": seed, "n_cells": len(X),
        "spearman_with_true_arc_position": {
            "dpt_from_end_root": _r(spearman(dpt, t)),
            "euclidean_distance_from_end_root": _r(spearman(eu, t)),
        },
        "root_in_the_middle": {
            "spearman_dpt_vs_abs_offset_from_root": _r(spearman(dpt_mid, np.abs(t - t[mid]))),
        },
        "spectral_vs_matrix_definition_max_rel_diff": _r(np.max(np.abs(dpt - ref)) / ref.max(), 10),
        "top_eigenvalues": [_r(v, 4) for v in w[:5]],
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
