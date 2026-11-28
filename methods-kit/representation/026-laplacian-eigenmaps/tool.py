#!/usr/bin/env python3
"""Methods Kit 026: Laplacian eigenmaps (spectral embedding) of a cell graph.

Given a weighted graph on cells, Laplacian eigenmaps places each cell at the
values of the smallest nontrivial eigenvectors of the graph Laplacian. Cells
that are strongly connected get similar coordinates: the embedding minimises
sum_ij W_ij |y_i - y_j|^2 subject to a degree-weighted orthonormality
constraint. The same eigenvectors split a graph into communities (the Fiedler
vector) and count its connected components (the number of zero eigenvalues).
This item implements the embedding and checks it against closed-form spectra
of cycle and path graphs.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def knn_graph(X, k, sigma=None):
    """Symmetric kNN graph. sigma=None: binary weights; otherwise heat-kernel weights exp(-d^2/sigma^2)."""
    n = len(X)
    d2 = ((X[:, None, :] - X[None, :, :]) ** 2).sum(2)
    np.fill_diagonal(d2, np.inf)
    idx = np.argsort(d2, axis=1, kind="stable")[:, :k]
    W = np.zeros((n, n))
    rows = np.repeat(np.arange(n), k)
    W[rows, idx.ravel()] = 1.0 if sigma is None else np.exp(-d2[rows, idx.ravel()] / sigma ** 2)
    return np.maximum(W, W.T)


def laplacian_eigenmaps(W, n_comp=2, normalised=True):
    """Embedding from the generalised problem L y = lambda D y (normalised=True) or L y = lambda y.

    L = D - W. For the generalised problem, solve the symmetric
    L_sym = I - D^-1/2 W D^-1/2 and set y = D^-1/2 v. Returns
    (Y (n, n_comp), eigenvalues (n_comp + 1,), n_zero) where the eigenvalues start
    with the trivial 0 and n_zero is the number of zero eigenvalues among all
    (the number of connected components).
    """
    W = np.asarray(W, float)
    deg = W.sum(1)
    if np.any(deg <= 0):
        raise ValueError("every cell needs at least one edge")
    if normalised:
        Dm = 1.0 / np.sqrt(deg)
        L = np.eye(len(W)) - Dm[:, None] * W * Dm[None, :]
    else:
        L = np.diag(deg) - W
    w, V = np.linalg.eigh((L + L.T) / 2)
    n_zero = int(np.sum(w < 1e-9))
    Y = V[:, 1:n_comp + 1]
    if normalised:
        Y = Y * Dm[:, None]
    return Y, w[:n_comp + 1], n_zero


def cycle_adjacency(n):
    W = np.zeros((n, n))
    i = np.arange(n)
    W[i, (i + 1) % n] = W[(i + 1) % n, i] = 1.0
    return W


def path_adjacency(n):
    W = np.zeros((n, n))
    i = np.arange(n - 1)
    W[i, i + 1] = W[i + 1, i] = 1.0
    return W


def cycle_normalised_eigenvalues(n):
    """Closed form: 1 - cos(2 pi j / n), j = 0..n-1 (sorted)."""
    return np.sort(1 - np.cos(2 * np.pi * np.arange(n) / n))


def path_normalised_eigenvalues(n):
    """Closed form: 1 - cos(pi j / (n - 1)), j = 0..n-1."""
    return 1 - np.cos(np.pi * np.arange(n) / (n - 1))


def dirichlet_energy(W, y):
    """sum_{i<j} W_ij (y_i - y_j)^2 = y^T (D - W) y."""
    return float(0.5 * np.sum(W * (y[:, None] - y[None, :]) ** 2))


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    out = {"item": "026-laplacian-eigenmaps", "seed": seed}

    n = 40
    _, w, _ = laplacian_eigenmaps(cycle_adjacency(n), 5)
    out["cycle_graph_40_nodes"] = {"computed": [_r(v, 6) for v in w],
                                   "closed_form": [_r(v, 6) for v in cycle_normalised_eigenvalues(n)[:6]]}
    _, w, _ = laplacian_eigenmaps(path_adjacency(n), 5)
    out["path_graph_40_nodes"] = {"computed": [_r(v, 6) for v in w],
                                  "closed_form": [_r(v, 6) for v in path_normalised_eigenvalues(n)[:6]]}

    # a closed trajectory (cell cycle) embedded in 8 dimensions with noise
    m = 300
    theta = np.sort(rng.uniform(0, 2 * np.pi, m))
    B, _ = np.linalg.qr(rng.standard_normal((8, 2)))
    X = np.c_[np.cos(theta), np.sin(theta)] @ B.T * 5 + 0.25 * rng.standard_normal((m, 8))
    Y, w, nz = laplacian_eigenmaps(knn_graph(X, 10), 2)
    ang = np.arctan2(Y[:, 1], Y[:, 0])
    rad = np.hypot(Y[:, 0], Y[:, 1])
    z = np.exp(1j * (ang - theta))
    out["noisy_cycle_300_cells_knn_10"] = {
        "eigenvalues_1_and_2": [_r(v, 5) for v in w[1:]],
        "radius_coefficient_of_variation": _r(rad.std() / rad.mean(), 3),
        "angle_agreement_up_to_rotation_and_reflection": _r(max(abs(z.mean()), abs(np.exp(1j * (ang + theta)).mean())), 4)}

    # two communities joined by few edges, and a disconnected graph
    a = rng.standard_normal((100, 6))
    b = rng.standard_normal((100, 6)) + 4.0 * np.eye(6)[0]
    X2 = np.vstack([a, b])
    lab = np.r_[np.zeros(100), np.ones(100)]
    W2 = knn_graph(X2, 8)
    Y2, w2, nz2 = laplacian_eigenmaps(W2, 2)
    fiedler = Y2[:, 0]
    acc = max(np.mean((fiedler > 0) == (lab == 1)), np.mean((fiedler > 0) == (lab == 0)))
    cross = int(W2[:100, 100:].sum())
    far = np.vstack([a, b + 100.0])
    _, _, nz3 = laplacian_eigenmaps(knn_graph(far, 8), 2)
    out["two_communities"] = {"cross_population_edges": cross,
                              "eigenvalue_1": _r(w2[1], 5), "eigenvalue_2": _r(w2[2], 5),
                              "fiedler_sign_accuracy": _r(acc, 3),
                              "zero_eigenvalues_when_the_populations_are_far_apart": nz3}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
