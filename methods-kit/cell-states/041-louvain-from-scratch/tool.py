#!/usr/bin/env python3
"""Methods Kit 041: Louvain modularity optimisation from scratch.

Cell-state clustering on a kNN graph usually means "maximise modularity". Louvain
(Blondel et al. 2008) does that greedily: move single nodes to the neighbouring community
with the best modularity gain until no move helps, collapse each community into one node,
and repeat on the smaller graph. This item implements both phases on a dense weighted
adjacency matrix, with a resolution parameter gamma, and checks it on planted communities,
a closed-form modularity, and the ring-of-cliques case where modularity itself prefers to
merge neighbouring cliques (the resolution limit).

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


def planted_graph(rng, sizes, p_in, p_out):
    """Stochastic block model: symmetric 0/1 adjacency and the planted labels."""
    lab = np.repeat(np.arange(len(sizes)), sizes)
    P = np.where(lab[:, None] == lab[None, :], p_in, p_out)
    U = np.triu(rng.random(P.shape) < P, 1)
    return (U | U.T).astype(float), lab


def ring_of_cliques(n_cliques, size):
    """n_cliques complete graphs of `size` nodes joined in a ring by single edges."""
    n = n_cliques * size
    A = np.zeros((n, n))
    for c in range(n_cliques):
        s = c * size
        A[s:s + size, s:s + size] = 1.0
        t = ((c + 1) % n_cliques) * size
        A[s + size - 1, t] = A[t, s + size - 1] = 1.0
    np.fill_diagonal(A, 0.0)
    return A, np.repeat(np.arange(n_cliques), size)


def two_cliques_modularity(size):
    """Closed form for two K_size joined by one edge, split into the two cliques."""
    e = size * (size - 1) / 2.0
    m = 2 * e + 1
    return 2 * (e / m - ((2 * e + 1) / (2 * m)) ** 2)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    A, truth = planted_graph(rng, [60, 60, 60, 60], 0.30, 0.02)
    lab, levels = louvain(A, 1.0, np.random.default_rng(seed))
    planted = {
        "n_nodes": int(len(A)),
        "n_communities_found": int(lab.max() + 1),
        "levels": len(levels),
        "ARI_vs_planted": _r(ari(lab, truth)),
        "Q_found": _r(modularity(A, lab)),
        "Q_planted": _r(modularity(A, truth)),
    }
    closed = {"two_K6_Q_closed_form": _r(two_cliques_modularity(6)),
              "two_K6_Q_code": _r(modularity(_two_k(6), np.repeat([0, 1], 6)))}
    R, cl = ring_of_cliques(30, 5)
    pairs = cl // 2
    sweep = {}
    for g in (0.5, 1.0, 2.0, 4.0):
        l, _ = louvain(R, g, np.random.default_rng(seed))
        sweep["gamma_%.1f" % g] = {"n_communities": int(l.max() + 1), "Q_at_gamma": _r(modularity(R, l, g))}
    ring = {"n_cliques": 30, "Q_cliques": _r(modularity(R, cl)),
            "Q_neighbouring_pairs_merged": _r(modularity(R, pairs)),
            "resolution_sweep": sweep}
    return {"item": "041-louvain-from-scratch", "seed": seed, "planted_partition": planted,
            "closed_form_check": closed, "ring_of_cliques_resolution_limit": ring}


def _two_k(size):
    A = np.zeros((2 * size, 2 * size))
    A[:size, :size] = 1
    A[size:, size:] = 1
    np.fill_diagonal(A, 0)
    A[size - 1, size] = A[size, size - 1] = 1
    return A


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
