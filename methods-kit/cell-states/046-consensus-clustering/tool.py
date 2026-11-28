#!/usr/bin/env python3
"""Methods Kit 046: consensus clustering with a co-association matrix.

One k-means run depends on its seed and on which cells happen to be present. Consensus
clustering (Monti et al. 2003) repeats the clustering on many random subsamples and
records, for every pair of cells, the fraction of runs in which they were together
among the runs that contained both. A cluster that is real gives pairs at 0 or 1; a
split forced onto a continuum gives pairs in between. The proportion of such ambiguous
pairs (PAC, Senbabaoglu et al. 2014) selects k, and cutting an average-linkage tree on
1 - consensus gives the final labels.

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


def consensus_matrix(X, k, rng, n_rep=60, frac=0.8):
    """M[i, j] = (#runs where i and j were co-clustered) / (#runs that sampled both)."""
    n = len(X)
    together = np.zeros((n, n))
    sampled = np.zeros((n, n))
    for _ in range(n_rep):
        idx = np.sort(rng.choice(n, int(frac * n), replace=False))
        lab = kmeans(X[idx], k, rng, n_init=5)[0]
        same = (lab[:, None] == lab[None, :]).astype(float)
        together[np.ix_(idx, idx)] += same
        sampled[np.ix_(idx, idx)] += 1.0
    M = np.where(sampled > 0, together / np.maximum(sampled, 1), 0.0)
    np.fill_diagonal(M, 1.0)
    return M


def pac(M, lo=0.1, hi=0.9):
    """Proportion of ambiguous clustering: share of off-diagonal pairs with consensus in (lo, hi)."""
    v = M[np.triu_indices(len(M), 1)]
    return float(np.mean((v > lo) & (v < hi)))


def average_linkage_labels(D, k):
    """Cut an average-linkage (UPGMA) tree at k clusters. D: symmetric distance matrix."""
    n = len(D)
    D = D.astype(float).copy()
    np.fill_diagonal(D, np.inf)
    size = np.ones(n)
    active = np.ones(n, bool)
    members = {i: [i] for i in range(n)}
    for _ in range(n - k):
        sub = np.where(active[:, None] & active[None, :], D, np.inf)
        a, b = np.unravel_index(np.argmin(sub), sub.shape)
        new = (size[a] * D[a] + size[b] * D[b]) / (size[a] + size[b])
        D[a, :], D[:, a] = new, new
        D[a, a] = np.inf
        active[b] = False
        D[b, :] = D[:, b] = np.inf
        size[a] += size[b]
        members[a] += members.pop(b)
    lab = np.zeros(n, int)
    for c, (_, m) in enumerate(members.items()):
        lab[m] = c
    return lab


def choose_k(pacs, threshold=0.10):
    """Largest k whose PAC is at most `threshold`; otherwise the k with the smallest PAC."""
    ok = [k for k, v in pacs.items() if v <= threshold]
    return max(ok) if ok else min(pacs, key=pacs.get)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, truth = make_blobs(rng, 4, 40, 8, 2.5)
    ks = [2, 3, 4, 5, 6, 7]
    Ms = {k: consensus_matrix(X, k, np.random.default_rng(seed + k)) for k in ks}
    pacs = {k: pac(M) for k, M in Ms.items()}
    k = choose_k(pacs)
    lab = average_linkage_labels(1.0 - Ms[k], k)
    single = kmeans(X, k, np.random.default_rng(seed + 100), n_init=1)[0]
    U = rng.uniform(-1, 1, (160, 8))
    pac_u = {kk: pac(consensus_matrix(U, kk, np.random.default_rng(kk))) for kk in (2, 3, 4)}
    return {"item": "046-consensus-clustering", "seed": seed, "planted_k": 4,
            "PAC_by_k": {str(kk): _r(v) for kk, v in pacs.items()}, "chosen_k": int(k),
            "ARI_consensus_labels": _r(ari(lab, truth)),
            "ARI_single_kmeans_run_one_init": _r(ari(single, truth)),
            "structureless_uniform_cloud_PAC": {str(kk): _r(v) for kk, v in pac_u.items()}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
