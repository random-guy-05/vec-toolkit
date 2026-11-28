#!/usr/bin/env python3
"""Methods Kit 036: canonical correlation analysis to integrate two datasets.

Canonical correlation analysis (CCA) finds pairs of directions, one per
dataset, whose projections are as correlated as possible. It keeps what two
datasets share and ignores variation that only one of them has, which is why
it is used to integrate single-cell datasets from two batches, technologies
or labs.

This item has two parts.
1. Classical CCA for paired views (two measurements of the same cells): a
   whitening + SVD solver with optional ridge, checked against the
   generalised eigenproblem and against the population answer of a planted
   latent-factor model.
2. The "diagonal CCA" used for scRNA-seq integration, where the two datasets
   share genes but not cells: genes play the role of observations, and the
   cell loadings of the SVD of Z1 Z2^T give a shared embedding. It is compared
   with PCA of the pooled data on two batches where one batch carries a strong
   programme of its own.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def inv_sqrt(S):
    """Inverse symmetric square root of a positive-definite matrix."""
    w, V = np.linalg.eigh(S)
    return (V / np.sqrt(w)) @ V.T


def cca(X, Y, k, reg=0.0):
    """Classical CCA of paired views X (n, p) and Y (n, q).

    Whitens each view, Sxx^{-1/2} Sxy Syy^{-1/2} = U S V^T, and returns
    (A (p, k), B (q, k), rho (k,)). The canonical variates (X - mean) @ A and
    (Y - mean) @ B have unit variance and pairwise correlations rho.
    `reg` adds reg * I to Sxx and Syy (ridge CCA), needed when p or q is near n.
    """
    n = len(X)
    Xc = X - X.mean(0)
    Yc = Y - Y.mean(0)
    Sxx = Xc.T @ Xc / (n - 1) + reg * np.eye(X.shape[1])
    Syy = Yc.T @ Yc / (n - 1) + reg * np.eye(Y.shape[1])
    Sxy = Xc.T @ Yc / (n - 1)
    Wx, Wy = inv_sqrt(Sxx), inv_sqrt(Syy)
    U, s, Vt = np.linalg.svd(Wx @ Sxy @ Wy)
    return Wx @ U[:, :k], Wy @ Vt.T[:, :k], s[:k]


def cca_eig_reference(X, Y):
    """Brute-force reference: squared canonical correlations are the eigenvalues of Sxx^-1 Sxy Syy^-1 Syx."""
    n = len(X)
    Xc = X - X.mean(0)
    Yc = Y - Y.mean(0)
    Sxx, Syy, Sxy = Xc.T @ Xc / (n - 1), Yc.T @ Yc / (n - 1), Xc.T @ Yc / (n - 1)
    M = np.linalg.solve(Sxx, Sxy) @ np.linalg.solve(Syy, Sxy.T)
    ev = np.sort(np.clip(np.linalg.eigvals(M).real, 0, None))[::-1]
    return np.sqrt(ev[:min(X.shape[1], Y.shape[1])])


def population_canonical_correlations(Ax, Ay, sx, sy):
    """Exact canonical correlations of x = Ax z + sx e, y = Ay z + sy f with z, e, f standard normal
    (z shared, e and f independent). Sxx = Ax Ax^T + sx^2 I, Sxy = Ax Ay^T."""
    Sxx = Ax @ Ax.T + sx ** 2 * np.eye(len(Ax))
    Syy = Ay @ Ay.T + sy ** 2 * np.eye(len(Ay))
    return np.linalg.svd(inv_sqrt(Sxx) @ Ax @ Ay.T @ inv_sqrt(Syy), compute_uv=False)


def make_paired_views(rng, n=2000, p=10, q=8, shared_sd=(1.0, 0.6), private_sd=4.0, noise=1.0):
    """Two views of the same cells. A 2D shared latent drives both; each view also has a strong private
    latent (larger variance than the shared one) that PCA of the pooled features would pick first."""
    Ax = rng.standard_normal((p, 2)) * np.array(shared_sd)
    Ay = rng.standard_normal((q, 2)) * np.array(shared_sd)
    Px = rng.standard_normal((p, 1)) * private_sd
    Py = rng.standard_normal((q, 1)) * private_sd
    z = rng.standard_normal((n, 2))
    X = z @ Ax.T + rng.standard_normal((n, 1)) @ Px.T + noise * rng.standard_normal((n, p))
    Y = z @ Ay.T + rng.standard_normal((n, 1)) @ Py.T + noise * rng.standard_normal((n, q))
    # population model: private latents are part of each view's own noise covariance
    Sxx = Ax @ Ax.T + Px @ Px.T + noise ** 2 * np.eye(p)
    Syy = Ay @ Ay.T + Py @ Py.T + noise ** 2 * np.eye(q)
    rho_pop = np.linalg.svd(inv_sqrt(Sxx) @ Ax @ Ay.T @ inv_sqrt(Syy), compute_uv=False)
    return X, Y, z, rho_pop


def standardise_genes(X):
    """Centre and scale each gene (column) within one dataset."""
    sd = X.std(0)
    return (X - X.mean(0)) / np.where(sd > 0, sd, 1.0)


def diagonal_cca(X1, X2, k, keep=None):
    """Shared embedding of two datasets with the same genes (X1 (n1, g), X2 (n2, g)) but different cells.

    Genes are standardised within each dataset; the SVD of Z1 Z2^T (n1, n2) = U S V^T gives cell
    loadings U[:, :k] for dataset 1 and V[:, :k] for dataset 2, which are then L2-normalised per cell.
    This is CCA with genes as observations and the within-dataset covariances replaced by identity.
    `keep` optionally restricts the embedding to a subset of the first k components.
    Returns (E1 (n1, k'), E2 (n2, k'), singular values (k,), V^T rows (k, n2))."""
    Z1, Z2 = standardise_genes(X1), standardise_genes(X2)
    U, s, Vt = np.linalg.svd(Z1 @ Z2.T, full_matrices=False)
    cols = np.arange(k) if keep is None else np.asarray(keep)
    E1, E2 = U[:, cols], Vt[cols].T
    E1 = E1 / np.linalg.norm(E1, axis=1, keepdims=True)
    E2 = E2 / np.linalg.norm(E2, axis=1, keepdims=True)
    return E1, E2, s[:k], Vt[:k]


def component_support(X1, X2, k):
    """For each of the first k diagonal-CCA components, the variance of each dataset along the shared gene
    loading w_j (proportional to Z1^T u_j + Z2^T v_j, unit norm), in units of the average per-gene variance
    (1 after standardising). A component both datasets really share has variance well above 1 in both;
    a component carried by one dataset's own programme sits near the noise level (about 1) in the other."""
    Z1, Z2 = standardise_genes(X1), standardise_genes(X2)
    U, _, Vt = np.linalg.svd(Z1 @ Z2.T, full_matrices=False)
    W = Z1.T @ U[:, :k] + Z2.T @ Vt[:k].T
    W = W / np.linalg.norm(W, axis=0)
    return (Z1 @ W).var(0), (Z2 @ W).var(0)


def select_shared_components(X1, X2, k, min_var=3.0):
    """Indices among the first k components whose variance is at least min_var in both datasets."""
    v1, v2 = component_support(X1, X2, k)
    return np.flatnonzero((v1 >= min_var) & (v2 >= min_var))


def pooled_pca(X1, X2, k):
    """Baseline: standardise genes within each dataset, pool the cells, take the top k PCs, L2-normalise."""
    Z = np.vstack([standardise_genes(X1), standardise_genes(X2)])
    Z = Z - Z.mean(0)
    U, s, _ = np.linalg.svd(Z, full_matrices=False)
    E = U[:, :k] * s[:k]
    E = E / np.linalg.norm(E, axis=1, keepdims=True)
    return E[:len(X1)], E[len(X1):]


def make_two_batches(rng, n1=240, n2=240, g=150, n_types=3, program_genes=50, program_sd=3.0):
    """Two batches with the same cell types (shared genes 0..59 carry type identity) in different
    proportions. Batch 2 also has gene-wise scale and offset differences and a strong programme of its
    own (e.g. a dissociation-stress response) that varies between its cells on `program_genes` genes."""
    mu = np.zeros((n_types, g))
    mu[:, :60] = rng.standard_normal((n_types, 60)) * 1.5
    p1 = np.array([0.5, 0.3, 0.2])
    p2 = np.array([0.2, 0.3, 0.5])
    l1 = rng.choice(n_types, n1, p=p1)
    l2 = rng.choice(n_types, n2, p=p2)
    X1 = mu[l1] + rng.standard_normal((n1, g))
    prog = np.zeros(g)
    prog[g - program_genes:] = rng.choice([-1.0, 1.0], program_genes)
    score = rng.standard_normal(n2) * program_sd
    X2 = mu[l2] + rng.standard_normal((n2, g)) + score[:, None] * prog[None, :]
    X2 = X2 * rng.uniform(0.5, 2.0, g) + rng.normal(0, 3, g)        # technology: gene scale and offset
    return X1, X2, l1, l2, score


def knn_idx(A, B, k):
    """Indices of the k nearest rows of B for each row of A (Euclidean)."""
    d2 = (A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2 * A @ B.T
    return np.argsort(d2, axis=1, kind="stable")[:, :k]


def label_transfer_accuracy(E1, E2, l1, l2, k=10):
    """Majority vote of the k nearest dataset-1 cells for every dataset-2 cell."""
    idx = knn_idx(E2, E1, k)
    votes = l1[idx]
    pred = np.array([np.bincount(v, minlength=l1.max() + 1).argmax() for v in votes])
    return float(np.mean(pred == l2))


def batch_mixing(E1, E2, k=20):
    """Mean fraction of each cell's k nearest neighbours (pooled, self excluded) from the other dataset,
    divided by the fraction expected under perfect mixing. 1 = mixed, 0 = fully separated."""
    E = np.vstack([E1, E2])
    b = np.r_[np.zeros(len(E1), int), np.ones(len(E2), int)]
    idx = knn_idx(E, E, k + 1)[:, 1:]
    other = (b[idx] != b[:, None]).mean(1)
    n = len(E)
    expected = np.where(b == 0, len(E2) / (n - 1), len(E1) / (n - 1))
    return float(np.mean(other / expected))


def max_abs_corr_with(E, v):
    return float(np.max(np.abs([np.corrcoef(E[:, j], v)[0, 1] for j in range(E.shape[1])])))


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    out = {"item": "036-cca-integration", "seed": seed}

    # Part 1: paired views
    X, Y, z, rho_pop = make_paired_views(rng)
    A, B, rho = cca(X, Y, 3)
    U = (X - X.mean(0)) @ A
    V = (Y - Y.mean(0)) @ B
    ref = cca_eig_reference(X, Y)
    # how much of the shared latent the first two canonical variates capture (R^2 of z on U[:, :2])
    coef, *_ = np.linalg.lstsq(np.c_[U[:, :2], np.ones(len(U))], z, rcond=None)
    resid = z - np.c_[U[:, :2], np.ones(len(U))] @ coef
    r2 = 1 - resid.var(0) / z.var(0)
    Zp = np.c_[X, Y] - np.c_[X, Y].mean(0)
    _, _, Vt = np.linalg.svd(Zp, full_matrices=False)
    P = Zp @ Vt[:2].T
    coefp, *_ = np.linalg.lstsq(np.c_[P, np.ones(len(P))], z, rcond=None)
    r2p = 1 - (z - np.c_[P, np.ones(len(P))] @ coefp).var(0) / z.var(0)
    out["paired_views"] = {
        "n_cells": len(X), "dims_x_y": [X.shape[1], Y.shape[1]],
        "canonical_correlations_sample": [_r(v, 3) for v in rho],
        "canonical_correlations_population": [_r(v, 3) for v in rho_pop[:3]],
        "max_abs_diff_svd_vs_eigen_reference": float("%.2g" % np.abs(rho - ref[:3]).max()),
        "variates_unit_variance_max_error": float("%.2g" % max(np.abs(U.var(0, ddof=1) - 1).max(),
                                                              np.abs(V.var(0, ddof=1) - 1).max())),
        "shared_latent_r2_from_first_2_canonical_variates": [_r(v, 3) for v in r2],
        "shared_latent_r2_from_top_2_pcs_of_pooled_features": [_r(v, 3) for v in r2p]}

    # Part 2: two batches with shared genes, different cells
    X1, X2, l1, l2, score = make_two_batches(rng)
    k = 5
    E1, E2, sv, Vt = diagonal_cca(X1, X2, k)
    v1, v2 = component_support(X1, X2, k)
    keep = select_shared_components(X1, X2, k)
    comps = [{"singular_value": _r(sv[j], 0), "variance_along_component_batch1": _r(v1[j], 2),
              "variance_along_component_batch2": _r(v2[j], 2),
              "abs_corr_with_batch_only_programme": _r(abs(np.corrcoef(Vt[j], score)[0, 1]), 3)}
             for j in range(k)]
    embeddings = {"pooled_pca_2": pooled_pca(X1, X2, 2), "pooled_pca_5": pooled_pca(X1, X2, 5),
                  "diagonal_cca_5": (E1, E2), "diagonal_cca_selected": diagonal_cca(X1, X2, k, keep)[:2]}
    res = {}
    for name, (E1, E2) in embeddings.items():
        res[name] = {"label_transfer_accuracy_10nn": _r(label_transfer_accuracy(E1, E2, l1, l2), 3),
                     "batch_mixing_20nn": _r(batch_mixing(E1, E2), 3),
                     "max_abs_corr_batch2_axes_with_batch_only_programme": _r(max_abs_corr_with(E2, score), 3)}
    out["two_batches"] = {"n_cells": [len(X1), len(X2)], "genes": X1.shape[1],
                          "type_fractions": {"batch1": [0.5, 0.3, 0.2], "batch2": [0.2, 0.3, 0.5]},
                          "diagonal_cca_components": comps,
                          "components_kept_variance_at_least_3_in_both": [int(j) for j in keep],
                          "methods": res}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
