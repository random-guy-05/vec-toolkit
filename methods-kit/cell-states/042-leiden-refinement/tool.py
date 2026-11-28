#!/usr/bin/env python3
"""Methods Kit 042: the Leiden refinement step and badly connected communities.

Louvain can return a community that is not even connected: a bridge node that held two
groups together moves away, and the two groups keep the same label. Leiden (Traag et
al. 2019) adds a refinement step between local moving and aggregation. Each community
is re-built from singletons, merging only well-connected nodes along real edges, and the
refined pieces (not the whole community) become the nodes of the next level. This item
implements a minimal dense-matrix Leiden, builds a graph where one Louvain local-moving
pass leaves a disconnected community, and shows the refinement removing it.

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


def n_components(A, nodes):
    """Number of connected components of the subgraph induced by `nodes`."""
    nodes = np.asarray(nodes)
    adj = A[np.ix_(nodes, nodes)] > 0
    seen = np.zeros(len(nodes), bool)
    comps = 0
    for s in range(len(nodes)):
        if seen[s]:
            continue
        comps += 1
        front = np.zeros(len(nodes), bool)
        front[s] = True
        while front.any():
            seen |= front
            front = adj[front].any(0) & ~seen
    return comps


def disconnected_communities(A, lab):
    """Communities whose induced subgraph is not connected: list of (label, n_components)."""
    out = []
    for c in np.unique(lab):
        nc = n_components(A, np.nonzero(lab == c)[0])
        if nc > 1:
            out.append((int(c), int(nc)))
    return out


def refine(A, lab, gamma, theta, rng):
    """Leiden refinement: inside each community start from singletons and merge a singleton
    into a sub-community of the same community only if (a) the node is well connected to its
    community, (b) the target is well connected to the rest of it, and (c) modularity does
    not drop. Among valid targets (and "stay alone") choose with probability ~ exp(gain/theta).
    Every refined community is connected by construction."""
    n = len(A)
    k = A.sum(1)
    two_m = A.sum()
    sub = np.arange(n)
    tot = k.copy()
    for i in rng.permutation(n):
        if np.sum(sub == sub[i]) > 1:
            continue
        same = lab == lab[i]
        w = A[i].copy()
        w[i] = 0.0
        K_C = k[same].sum()
        if w[same].sum() < gamma * k[i] * (K_C - k[i]) / two_m:
            continue
        kin = np.bincount(sub, weights=w * same, minlength=n)
        targets, gains = [], []
        for t in np.nonzero(kin > 0)[0]:
            mem = np.nonzero(sub == t)[0]
            rest = np.nonzero(same & (sub != t))[0]
            if A[np.ix_(mem, rest)].sum() < gamma * tot[t] * (K_C - tot[t]) / two_m:
                continue
            g = (kin[t] - gamma * k[i] * tot[t] / two_m) * 2.0 / two_m
            if g >= 0:
                targets.append(t)
                gains.append(g)
        if not targets:
            continue
        gains = np.array([0.0] + gains)
        p = np.exp((gains - gains.max()) / theta)
        j = rng.choice(len(p), p=p / p.sum())
        if j > 0:
            t = targets[j - 1]
            tot[sub[i]] -= k[i]
            sub[i] = t
            tot[t] += k[i]
    return np.unique(sub, return_inverse=True)[1]


def leiden(A, gamma=1.0, theta=0.01, rng=None, max_levels=50):
    """Minimal Leiden: local moving, refinement, aggregation on the refined communities
    (each starting inside its un-refined parent). Returns labels per original node."""
    rng = np.random.default_rng(0) if rng is None else rng
    A = np.asarray(A, float)
    member = np.arange(len(A))
    G, init = A.copy(), np.arange(len(A))
    for _ in range(max_levels):
        lab = init.copy()
        local_moving(G, lab, gamma, rng)
        lab = np.unique(lab, return_inverse=True)[1]
        sub = refine(G, lab, gamma, theta, rng)
        if sub.max() + 1 == len(G):
            return lab[member]
        member = sub[member]
        parent = np.zeros(sub.max() + 1, int)
        parent[sub] = lab
        G, init = aggregate_graph(G, sub), parent
    return init[member]


def bridge_graph():
    """Two K5 groups X, Y joined only through a bridge node h, plus a K5 group D that
    h is tied to more strongly. Start with C = X + h + Y as one community and D as another."""
    A = np.zeros((16, 16))
    for g in (range(0, 5), range(5, 10), range(11, 16)):
        for a in g:
            for b in g:
                if a != b:
                    A[a, b] = 1.0
    for a, b, w in ((10, 0, 2.0), (10, 5, 2.0), (10, 11, 6.0)):
        A[a, b] = A[b, a] = w
    lab = np.array([0] * 11 + [1] * 5)
    return A, lab


def random_noisy_graph(rng, n=150):
    """Weakly structured graph (sparse SBM) where borderline nodes are common."""
    sizes = [n // 5] * 5
    lab = np.repeat(np.arange(5), sizes)
    P = np.where(lab[:, None] == lab[None, :], 0.07, 0.02)
    U = np.triu(rng.random(P.shape) < P, 1)
    return (U | U.T).astype(float)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    A, lab0 = bridge_graph()
    lab = lab0.copy()
    local_moving(A, lab, 1.0, np.random.default_rng(seed))
    bad = disconnected_communities(A, lab)
    sub = refine(A, lab, 1.0, 0.01, np.random.default_rng(seed))
    nested = all(len(np.unique(lab[sub == s])) == 1 for s in np.unique(sub))
    bridge = {
        "bridge_node_final_label": int(lab[10]),
        "disconnected_after_one_louvain_pass": [{"community": c, "n_components": k} for c, k in bad],
        "n_communities_after_refinement": int(sub.max() + 1),
        "disconnected_after_refinement": len(disconnected_communities(A, sub)),
        "refined_communities_nested_in_parents": bool(nested),
    }
    full = leiden(A, 1.0, 0.01, np.random.default_rng(seed))
    bridge["full_leiden_run"] = {"labels": " ".join(str(int(x)) for x in full),
                                 "n_disconnected": len(disconnected_communities(A, full)),
                                 "Q": _r(modularity(A, full)),
                                 "Q_of_X_Y_and_h_plus_D": _r(modularity(A, np.repeat([0, 1, 2], [5, 5, 6])))}
    n_graph, lou_bad, lei_bad, q_l, q_e = 25, 0, 0, [], []
    for g in range(n_graph):
        G = random_noisy_graph(np.random.default_rng(seed * 1000 + g))
        a, _ = louvain(G, 1.0, np.random.default_rng(g))
        b = leiden(G, 1.0, 0.01, np.random.default_rng(g))
        lou_bad += len(disconnected_communities(G, a))
        lei_bad += len(disconnected_communities(G, b))
        q_l.append(modularity(G, a))
        q_e.append(modularity(G, b))
    noisy = {"n_graphs": n_graph, "disconnected_communities_louvain": lou_bad,
             "disconnected_communities_leiden": lei_bad,
             "mean_Q_louvain": _r(np.mean(q_l)), "mean_Q_leiden": _r(np.mean(q_e))}
    return {"item": "042-leiden-refinement", "seed": seed, "constructed_bridge_example": bridge,
            "noisy_random_graphs": noisy}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
