#!/usr/bin/env python3
"""Methods Kit 044: spectral clustering with eigengap selection of k.

Spectral clustering (Ng, Jordan & Weiss 2001) embeds cells with the lowest eigenvectors
of a graph Laplacian and runs k-means there. It follows connectivity rather than compact
blobs, so it separates shapes that k-means cannot. The Laplacian also tells you k: a graph
with c connected components has exactly c zero eigenvalues, and a graph with c nearly
separate groups has c eigenvalues near zero followed by a gap (von Luxburg 2007). This
item implements the normalised-Laplacian version on a kNN graph with the eigengap rule.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def contingency(a, b):
    """Contingency table of two label vectors (rows: labels of a, columns: labels of b)."""
    ia = np.unique(a, return_inverse=True)[1]
    ib = np.unique(b, return_inverse=True)[1]
    T = np.zeros((ia.max() + 1, ib.max() + 1), np.int64)
    np.add.at(T, (ia, ib), 1)
    return T


def ari(a, b):
    """Adjusted Rand index (Hubert & Arabie 1985); 1 = identical partitions, ~0 = chance."""
    T = contingency(a, b)
    n = T.sum()
    c2 = lambda x: x * (x - 1) / 2.0
    s, sa, sb = c2(T).sum(), c2(T.sum(1)).sum(), c2(T.sum(0)).sum()
    e = sa * sb / c2(n)
    m = (sa + sb) / 2.0
    return 1.0 if m == e else float((s - e) / (m - e))

def sqdist(A, B):
    """Squared Euclidean distances between the rows of A and the rows of B."""
    d = (A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2.0 * A @ B.T
    return np.maximum(d, 0.0)

def kmeans(X, k, rng, n_init=5, n_iter=100):
    """Lloyd's algorithm with k-means++ seeding. Returns (labels, centres, inertia)."""
    best = None
    for _ in range(n_init):
        C = [X[rng.integers(len(X))]]
        for _ in range(1, k):
            d2 = sqdist(X, np.array(C)).min(1)
            if d2.sum() <= 0:
                C.append(X[rng.integers(len(X))])
            else:
                C.append(X[rng.choice(len(X), p=d2 / d2.sum())])
        C = np.array(C, float)
        for _ in range(n_iter):
            lab = sqdist(X, C).argmin(1)
            newC = np.array([X[lab == j].mean(0) if np.any(lab == j) else C[j] for j in range(k)])
            if np.allclose(newC, C):
                break
            C = newC
        d = sqdist(X, C)
        lab = d.argmin(1)
        inertia = float(d[np.arange(len(X)), lab].sum())
        if best is None or inertia < best[2]:
            best = (lab, C, inertia)
    return best

def make_blobs(rng, k, n_per, dim, sep, sd=1.0):
    """k Gaussian clusters with random centres (scale `sep`) and isotropic noise `sd`."""
    centres = rng.normal(0, sep, (k, dim))
    lab = np.repeat(np.arange(k), n_per)
    return centres[lab] + rng.normal(0, sd, (k * n_per, dim)), lab

def knn_indices(X, k):
    """Indices and distances of the k nearest neighbours (self excluded), nearest first."""
    d = sqdist(X, X)
    np.fill_diagonal(d, np.inf)
    idx = np.argsort(d, axis=1, kind="stable")[:, :k]
    return idx, np.sqrt(np.take_along_axis(d, idx, 1))


def knn_graph(X, k):
    """Symmetric 0/1 adjacency of the k-nearest-neighbour graph (edge if either cell lists the other)."""
    idx, _ = knn_indices(X, k)
    A = np.zeros((len(X), len(X)))
    A[np.repeat(np.arange(len(X)), k), idx.ravel()] = 1.0
    return np.maximum(A, A.T)


def laplacian_spectrum(A, n_vals=None):
    """Eigen-decomposition of L_sym = I - D^-1/2 A D^-1/2 (ascending). Eigenvalues lie in [0, 2]."""
    d = A.sum(1)
    inv = np.where(d > 0, 1.0 / np.sqrt(np.maximum(d, 1e-300)), 0.0)
    L = np.eye(len(A)) - inv[:, None] * A * inv[None, :]
    vals, vecs = np.linalg.eigh((L + L.T) / 2)
    vals = np.maximum(vals, 0.0)
    if n_vals is not None:
        vals, vecs = vals[:n_vals], vecs[:, :n_vals]
    return vals, vecs


def eigengap_k(vals, k_max=10):
    """k = position of the largest gap among the first k_max+1 eigenvalues (1-indexed)."""
    gaps = np.diff(vals[:k_max + 1])
    return int(np.argmax(gaps) + 1)


def spectral_cluster(A, k, rng):
    """Ng-Jordan-Weiss: first k eigenvectors, rows scaled to unit length, then k-means."""
    _, V = laplacian_spectrum(A, k)
    V = V / np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-12)
    return kmeans(V, k, rng, n_init=10)[0]


def make_rings(rng, n_per=150, radii=(1.0, 3.0), noise=0.1):
    pts, lab = [], []
    for j, r in enumerate(radii):
        t = rng.uniform(0, 2 * np.pi, n_per)
        pts.append(np.c_[r * np.cos(t), r * np.sin(t)] + rng.normal(0, noise, (n_per, 2)))
        lab += [j] * n_per
    return np.vstack(pts), np.array(lab)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, truth = make_blobs(rng, 5, 50, 10, 2.0)
    A = knn_graph(X, 10)
    vals, _ = laplacian_spectrum(A)
    k = eigengap_k(vals)
    lab = spectral_cluster(A, k, np.random.default_rng(seed))
    blobs = {"planted_k": 5, "first_8_eigenvalues": [_r(v, 5) for v in vals[:8]],
             "k_from_eigengap": k, "ARI_spectral": _r(ari(lab, truth)),
             "ARI_kmeans_same_k": _r(ari(kmeans(X, k, np.random.default_rng(seed))[0], truth))}
    R, rt = make_rings(rng)
    AR = knn_graph(R, 10)
    rv, _ = laplacian_spectrum(AR)
    rk = eigengap_k(rv)
    rings = {"planted_k": 2, "k_from_eigengap": rk,
             "ARI_spectral": _r(ari(spectral_cluster(AR, 2, np.random.default_rng(seed)), rt)),
             "ARI_kmeans": _r(ari(kmeans(R, 2, np.random.default_rng(seed))[0], rt))}
    comp = np.zeros((9, 9))
    comp[:3, :3] = comp[3:7, 3:7] = comp[7:, 7:] = 1.0
    np.fill_diagonal(comp, 0)
    cv, _ = laplacian_spectrum(comp)
    return {"item": "044-spectral-eigengap", "seed": seed, "blobs": blobs, "two_rings": rings,
            "zero_eigenvalues_of_3_component_graph": int(np.sum(cv < 1e-9))}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
