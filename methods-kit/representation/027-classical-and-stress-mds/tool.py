#!/usr/bin/env python3
"""Methods Kit 027: classical and stress-majorisation MDS.

Multidimensional scaling places points in a low-dimensional space so that their
Euclidean distances match a given dissimilarity matrix. Classical (Torgerson)
MDS double-centres the squared dissimilarities and takes an eigendecomposition;
it is exact when the dissimilarities are Euclidean and cheap, but it minimises
a loss on squared inner products, not on distances. Stress majorisation
(SMACOF) minimises the raw stress sum_ij (d_ij - delta_ij)^2 directly with a
monotonically decreasing iteration. This item implements both, checks the
classical solution on exactly Euclidean input, checks that SMACOF never
increases stress, and compares them on dissimilarities that are not Euclidean.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def pairwise(X):
    return np.sqrt(np.maximum(((X[:, None, :] - X[None, :, :]) ** 2).sum(2), 0.0))


def classical_mds(D, n_comp=2):
    """Torgerson MDS. Returns (Y, eigenvalues of the double-centred matrix, descending)."""
    n = len(D)
    J = np.eye(n) - np.ones((n, n)) / n
    B = -0.5 * J @ (D ** 2) @ J
    w, V = np.linalg.eigh((B + B.T) / 2)
    order = np.argsort(w)[::-1]
    w, V = w[order], V[:, order]
    Y = V[:, :n_comp] * np.sqrt(np.maximum(w[:n_comp], 0.0))
    return Y, w


def raw_stress(D, Y):
    """sum over pairs i<j of (d_ij - delta_ij)^2."""
    d = pairwise(Y)
    return float(0.5 * np.sum((d - D) ** 2))


def normalised_stress(D, Y):
    """Kruskal stress-1 without monotone regression: sqrt(raw stress / sum delta^2)."""
    return float(np.sqrt(2 * raw_stress(D, Y) / np.sum(D ** 2)))


def smacof(D, n_comp=2, init=None, max_iter=300, tol=1e-9, seed=0):
    """Stress majorisation with unit weights (Guttman transform).

    Y_new = (1/n) B(Y) Y with B_ij = -delta_ij / d_ij (i != j), B_ii = -sum_{j != i} B_ij.
    Returns (Y, stress history).
    """
    n = len(D)
    if init is None:
        init = classical_mds(D, n_comp)[0]
        if not np.any(init):
            init = np.random.default_rng(seed).standard_normal((n, n_comp))
    Y = np.array(init, float)
    hist = [raw_stress(D, Y)]
    for _ in range(max_iter):
        d = pairwise(Y)
        with np.errstate(divide="ignore", invalid="ignore"):
            B = np.where(d > 1e-12, -D / d, 0.0)
        np.fill_diagonal(B, 0.0)
        np.fill_diagonal(B, -B.sum(1))
        Y = B @ Y / n
        hist.append(raw_stress(D, Y))
        if hist[-2] - hist[-1] < tol * max(hist[-2], 1e-30):
            break
    return Y, np.array(hist)


def procrustes_error(A, B):
    """Relative residual after the best rotation/reflection and translation of B onto A (no scaling)."""
    A = A - A.mean(0)
    B = B - B.mean(0)
    U, _, Vt = np.linalg.svd(B.T @ A)
    return float(np.linalg.norm(A - B @ (U @ Vt)) / np.linalg.norm(A))


def geodesic_like_dissimilarity(X, k=8):
    """Shortest-path distances on a kNN graph: Euclidean-like locally, but not embeddable exactly."""
    n = len(X)
    D = pairwise(X)
    G = np.full((n, n), np.inf)
    idx = np.argsort(D, axis=1)[:, 1:k + 1]
    for i in range(n):
        G[i, idx[i]] = D[i, idx[i]]
    G = np.minimum(G, G.T)
    np.fill_diagonal(G, 0.0)
    for m in range(n):
        G = np.minimum(G, G[:, m:m + 1] + G[m:m + 1, :])
    return G


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    out = {"item": "027-classical-and-stress-mds", "seed": seed}

    X = rng.standard_normal((150, 2)) * [3.0, 1.0]
    D = pairwise(X)
    Yc, w = classical_mds(D, 2)
    out["exactly_euclidean_input"] = {
        "classical_procrustes_error": _r(procrustes_error(X, Yc), 10),
        "classical_stress": _r(raw_stress(D, Yc), 10),
        "negative_eigenvalues": int(np.sum(w < -1e-9))}

    # a 3D structure squeezed into 2D: both methods have residual stress
    X3 = rng.standard_normal((150, 6)) * [3, 2, 1.5, 1, 0.8, 0.5]
    D3 = pairwise(X3)
    Yc3, w3 = classical_mds(D3, 2)
    Ys3, h3 = smacof(D3, 2)
    out["euclidean_6d_squeezed_into_2d"] = {
        "classical_normalised_stress": _r(normalised_stress(D3, Yc3), 4),
        "smacof_normalised_stress": _r(normalised_stress(D3, Ys3), 4),
        "smacof_iterations": int(len(h3) - 1),
        "smacof_never_increased_stress": bool(np.all(np.diff(h3) <= 1e-9))}

    # non-Euclidean dissimilarities: graph geodesics of a curved sheet (a rolled-up band)
    t = np.sort(rng.uniform(1.5, 4.2 * np.pi, 200))
    h = rng.uniform(0, 8, 200)
    roll = np.c_[t * np.cos(t), h, t * np.sin(t)]
    G = geodesic_like_dissimilarity(roll, 8)
    Yc2, w2 = classical_mds(G, 2)
    Ys2, h2 = smacof(G, 2)
    Y0, _ = classical_mds(G, 2)
    out["rolled_sheet_geodesic_dissimilarities"] = {
        "negative_eigenvalue_share_of_total_absolute_eigenvalue_mass": _r(-w2[w2 < 0].sum() / np.abs(w2).sum(), 4),
        "variance_share_of_first_two_coordinates": _r(w2[:2].sum() / w2[w2 > 0].sum(), 4),
        "classical_normalised_stress": _r(normalised_stress(G, Yc2), 4),
        "smacof_normalised_stress": _r(normalised_stress(G, Ys2), 4),
        "smacof_iterations": int(len(h2) - 1),
        "smacof_start_stress_equals_classical": bool(abs(h2[0] - raw_stress(G, Y0)) < 1e-9)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
