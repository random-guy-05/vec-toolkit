#!/usr/bin/env python3
"""Methods Kit 043: choosing a clustering resolution by subsample stability.

Graph clustering has a resolution knob and no built-in way to set it. A practical check
is stability: re-cluster random subsets of the cells, compare the labels on the cells two
runs share (adjusted Rand index), and trust a resolution only if its partitions reproduce.
Coarse resolutions are always stable, so the rule is "the finest resolution that is still
stable". This item implements that loop on a kNN graph with Louvain (Methods Kit 041) and
shows it on cells with four planted states and on a single homogeneous population.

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

def make_blobs(rng, k, n_per, dim, sep, sd=1.0):
    """k Gaussian clusters with random centres (scale `sep`) and isotropic noise `sd`."""
    centres = rng.normal(0, sep, (k, dim))
    lab = np.repeat(np.arange(k), n_per)
    return centres[lab] + rng.normal(0, sd, (k * n_per, dim)), lab

def sqdist(A, B):
    """Squared Euclidean distances between the rows of A and the rows of B."""
    d = (A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2.0 * A @ B.T
    return np.maximum(d, 0.0)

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

def modularity(A, labels, gamma=1.0):
    """Q = (1/2m) sum_ij (A_ij - gamma k_i k_j / 2m) [c_i = c_j] for a symmetric weighted adjacency."""
    two_m = A.sum()
    if two_m == 0:
        return 0.0
    lab = np.unique(labels, return_inverse=True)[1]
    P = np.zeros((len(A), lab.max() + 1))
    P[np.arange(len(A)), lab] = 1.0
    inside = np.trace(P.T @ A @ P)
    tot = P.T @ A.sum(1)
    return float(inside / two_m - gamma * (tot ** 2).sum() / two_m ** 2)


def local_moving(A, lab, gamma, rng):
    """Phase 1: move single nodes to the neighbouring community with the best modularity gain.
    `lab` (ints in 0..n-1) is updated in place. Returns the number of moves made."""
    n = len(A)
    k = A.sum(1)
    two_m = A.sum()
    tot = np.bincount(lab, weights=k, minlength=n).astype(float)
    moves, moved = 0, True
    while moved:
        moved = False
        for i in rng.permutation(n):
            ci = lab[i]
            w = A[i].copy()
            w[i] = 0.0
            kin = np.bincount(lab, weights=w, minlength=n)
            tot[ci] -= k[i]
            gain = kin - gamma * k[i] * tot / two_m
            best = ci
            cand = np.nonzero(kin > 0)[0]
            if len(cand):
                c = cand[np.argmax(gain[cand])]
                if gain[c] > gain[ci] + 1e-12:
                    best = c
            tot[best] += k[i]
            if best != ci:
                lab[i] = best
                moved = True
                moves += 1
    return moves


def aggregate_graph(A, lab):
    """Phase 2: collapse each community into one node (weights summed, internal weight on the diagonal)."""
    P = np.zeros((len(A), lab.max() + 1))
    P[np.arange(len(A)), lab] = 1.0
    return P.T @ A @ P


def louvain(A, gamma=1.0, rng=None):
    """Louvain: alternate local moving and aggregation until nothing merges.
    Returns (final labels per original node, list of memberships after each level)."""
    rng = np.random.default_rng(0) if rng is None else rng
    A = np.asarray(A, float)
    member = np.arange(len(A))
    G, levels = A.copy(), []
    while True:
        lab = np.arange(len(G))
        local_moving(G, lab, gamma, rng)
        lab = np.unique(lab, return_inverse=True)[1]
        if lab.max() + 1 == len(G):
            break
        member = lab[member]
        levels.append(member.copy())
        G = aggregate_graph(G, lab)
    return member, levels


def cluster_cells(X, k_nn, gamma, rng):
    """kNN graph + Louvain at resolution gamma. Returns labels."""
    return louvain(knn_graph(X, k_nn), gamma, rng)[0]


def subsample_stability(X, gamma, k_nn=12, n_runs=6, frac=0.8, seed=0):
    """Mean pairwise ARI, on shared cells, between clusterings of independent subsamples.
    Returns (mean ARI, mean number of clusters)."""
    rng = np.random.default_rng(seed)
    n = len(X)
    runs, ncl = [], []
    for _ in range(n_runs):
        idx = np.sort(rng.choice(n, int(frac * n), replace=False))
        lab = cluster_cells(X[idx], k_nn, gamma, rng)
        full = -np.ones(n, int)
        full[idx] = lab
        runs.append(full)
        ncl.append(lab.max() + 1)
    aris = []
    for a in range(n_runs):
        for b in range(a + 1, n_runs):
            both = (runs[a] >= 0) & (runs[b] >= 0)
            aris.append(ari(runs[a][both], runs[b][both]))
    return float(np.mean(aris)), float(np.mean(ncl))


def pick_resolution(gammas, stab, threshold=0.85):
    """Finest (largest) resolution whose stability is >= threshold; None if none qualifies."""
    ok = [g for g, s in zip(gammas, stab) if s >= threshold]
    return max(ok) if ok else None


def stability_curve(X, gammas, seed=0, **kw):
    out = [subsample_stability(X, g, seed=seed + i, **kw) for i, g in enumerate(gammas)]
    return [s for s, _ in out], [c for _, c in out]


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    gammas = [0.05, 0.2, 0.5, 1.0, 2.0, 4.0, 8.0]
    X4, lab4 = make_blobs(rng, 4, 60, 10, 2.0, 1.0)
    s4, c4 = stability_curve(X4, gammas)
    X1 = rng.normal(0, 1, (240, 10))
    s1, c1 = stability_curve(X1, gammas)
    pick4 = pick_resolution(gammas, s4)
    pick1 = pick_resolution(gammas, [s if c > 1.5 else 0.0 for s, c in zip(s1, c1)])
    table = lambda s, c: {"%g" % g: {"stability_ARI": _r(a, 3), "mean_n_clusters": _r(b, 2)}
                          for g, a, b in zip(gammas, s, c)}
    return {"item": "043-resolution-by-subsample-stability", "seed": seed,
            "four_planted_states": {"by_resolution": table(s4, c4), "chosen_resolution": pick4,
                                    "clusters_at_choice": _r(c4[gammas.index(pick4)], 2) if pick4 else None},
            "single_population_no_structure": {"by_resolution": table(s1, c1),
                                               "chosen_resolution_with_2plus_clusters": pick1}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
