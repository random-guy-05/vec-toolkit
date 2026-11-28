#!/usr/bin/env python3
"""Methods Kit 152: network motif enrichment against degree-preserving randomisation.

A motif is a small wiring pattern that occurs more often in a network than in comparable random
networks. "Comparable" is the whole question: a network with a few hub regulators contains many
feed-forward loops simply because hubs touch many edges. The standard null keeps every gene's
in-degree and out-degree and shuffles the rest, by repeatedly swapping the targets of two edges
(a->b, c->d  becomes  a->d, c->b) when that creates no self-loop or duplicate edge.

This item counts three directed patterns with matrix algebra (checked against brute force):
  feed-forward loop (FFL)  i->j, j->k, i->k
  feedback 3-cycle         i->j, j->k, k->i
  mutual pair              i->j and j->i
and reports a z-score against both the degree-preserving null and a plain random (Erdos-Renyi)
null with the same number of edges, to show how much of an apparent enrichment the degrees alone
explain.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=3):
    return float(round(float(x), d))


def motif_counts(A):
    """Counts for a directed 0/1 adjacency matrix without self-loops.

    FFL: ordered triples of distinct nodes (i, j, k) with A_ij A_jk A_ik = 1 = sum((A A) * A).
    3-cycles: trace(A^3) / 3 (each cycle is counted once per starting node).
    Mutual pairs: unordered pairs with both directions = sum(A * A^T) / 2.
    """
    A = np.asarray(A, dtype=np.int64)
    A2 = A @ A
    return {"ffl": int((A2 * A).sum()), "cycle3": int(np.trace(A2 @ A) // 3),
            "mutual": int((A * A.T).sum() // 2)}


def edges_of(A):
    return [tuple(e) for e in np.argwhere(A)]


def degree_preserving_shuffle(A, rng, swaps_per_edge=10):
    """Return a randomised copy of A with every in- and out-degree unchanged."""
    edges = edges_of(A)
    present = set(edges)
    m = len(edges)
    for _ in range(swaps_per_edge * m):
        e1, e2 = rng.integers(0, m, 2)
        (a, b), (c, d) = edges[e1], edges[e2]
        if a == d or c == b or (a, d) in present or (c, b) in present:
            continue                                     # would make a self-loop or duplicate edge
        present.difference_update(((a, b), (c, d)))
        present.update(((a, d), (c, b)))
        edges[e1], edges[e2] = (a, d), (c, b)
    B = np.zeros_like(A)
    for a, b in edges:
        B[a, b] = 1
    return B


def erdos_renyi(n, m, rng):
    """Random directed graph with exactly m edges and no self-loops."""
    off = np.flatnonzero(~np.eye(n, dtype=bool))
    B = np.zeros(n * n, dtype=np.int64)
    B[rng.choice(off, m, replace=False)] = 1
    return B.reshape(n, n)


def enrichment(A, rng, n_random=100, null="degree"):
    """z-scores of observed motif counts against a null ensemble.

    Returns {motif: {"observed", "null_mean", "null_sd", "z"}}. z uses the ensemble standard
    deviation; when the null never varies the z-score is reported as 0.
    """
    obs = motif_counts(A)
    n, m = len(A), int(A.sum())
    sims = []
    for _ in range(n_random):
        B = degree_preserving_shuffle(A, rng) if null == "degree" else erdos_renyi(n, m, rng)
        sims.append(motif_counts(B))
    out = {}
    for k, v in obs.items():
        x = np.array([s[k] for s in sims], float)
        sd = x.std(ddof=1)
        out[k] = {"observed": v, "null_mean": _r(x.mean(), 2), "null_sd": _r(sd, 2),
                  "z": _r((v - x.mean()) / sd if sd > 0 else 0.0, 2)}
    return out


# --------------------------------------------------------------------------- synthetic networks
def planted_ffl_network(n, m_background, n_ffl, rng):
    """Random background edges plus n_ffl planted feed-forward loops on random distinct triples."""
    A = erdos_renyi(n, m_background, rng)
    for _ in range(n_ffl):
        i, j, k = rng.choice(n, 3, replace=False)
        A[i, j] = A[j, k] = A[i, k] = 1
    return A


def hub_network(n, m, rng, n_hubs=4, hub_weight=12.0):
    """Edges drawn with probability proportional to out-weight(source) x in-weight(target).

    A few genes get a large weight on both sides, so they act as hub regulators and hub targets.
    No motif is planted: any FFL excess comes from the degree sequence alone.
    """
    w_out = np.ones(n)
    w_in = np.ones(n)
    hubs = rng.choice(n, n_hubs, replace=False)
    w_out[hubs] = hub_weight
    w_in[hubs] = hub_weight
    P = np.outer(w_out, w_in)
    np.fill_diagonal(P, 0)
    flat = rng.choice(n * n, m, replace=False, p=(P / P.sum()).ravel())
    A = np.zeros(n * n, dtype=np.int64)
    A[flat] = 1
    return A.reshape(n, n)


def run_demo(seed=7, n_random=100):
    rng = np.random.default_rng(seed)
    n = 50
    planted = planted_ffl_network(n, 110, 35, rng)
    hubs = hub_network(n, int(planted.sum()), rng)
    plain = erdos_renyi(n, int(planted.sum()), rng)
    out = {"item": "152-network-motif-enrichment-degree-preserving", "seed": seed,
           "genes": n, "edges": int(planted.sum()), "random_networks_per_null": n_random}
    for name, A in (("planted_ffl", planted), ("hubs_no_motif", hubs), ("random_graph", plain)):
        deg = enrichment(A, rng, n_random, "degree")
        er = enrichment(A, rng, n_random, "er")
        out[name] = {"max_out_degree": int(A.sum(1).max()),
                     "ffl": {"observed": deg["ffl"]["observed"],
                             "z_degree_preserving": deg["ffl"]["z"], "z_erdos_renyi": er["ffl"]["z"],
                             "null_mean_degree_preserving": deg["ffl"]["null_mean"]},
                     "cycle3_z_degree_preserving": deg["cycle3"]["z"],
                     "mutual_z_degree_preserving": deg["mutual"]["z"]}
    # how thoroughly the swaps mix: fraction of original edges kept after one shuffle
    B = degree_preserving_shuffle(planted, rng)
    out["fraction_of_edges_unchanged_after_shuffle"] = _r((B * planted).sum() / planted.sum())
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--n-random", type=int, default=100)
    a = ap.parse_args(argv)
    print(json.dumps(run_demo(a.seed, a.n_random), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
