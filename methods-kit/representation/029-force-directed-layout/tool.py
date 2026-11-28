#!/usr/bin/env python3
"""Methods Kit 029: force-directed layout of a kNN graph.

Force-directed layouts treat the graph as a physical system: every pair of
cells repels, every edge pulls its two cells together, and the positions are
moved along the net force until they settle. Cells that are strongly
connected end up close together, so clusters and branches of a trajectory
become visible without any eigendecomposition. This item implements the
Fruchterman-Reingold layout with linear cooling, the energy whose negative
gradient is the force (checked by finite differences), and a few quality
measures on a kNN graph of cell populations.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def knn_graph(X, k):
    """Symmetric binary kNN adjacency (n, n)."""
    n = len(X)
    d2 = ((X[:, None, :] - X[None, :, :]) ** 2).sum(2)
    np.fill_diagonal(d2, np.inf)
    idx = np.argsort(d2, axis=1, kind="stable")[:, :k]
    A = np.zeros((n, n))
    A[np.repeat(np.arange(n), k), idx.ravel()] = 1.0
    return np.maximum(A, A.T)


def forces(pos, A, k):
    """Net force on every node: attraction d^2 / k along edges (times weight), repulsion k^2 / d between all pairs."""
    diff = pos[:, None, :] - pos[None, :, :]
    d = np.sqrt((diff ** 2).sum(2))
    np.fill_diagonal(d, 1.0)
    d = np.maximum(d, 1e-9)
    mag = (k * k / d) - A * (d / k) * d                 # repulsive minus attractive, per pair, along diff / d
    np.fill_diagonal(mag, 0.0)
    return ((mag / d)[:, :, None] * diff).sum(axis=1)


def energy(pos, A, k):
    """E = sum_edges w d^3 / (3 k) - k^2 sum_{i<j} ln d. forces() = -dE/dpos."""
    diff = pos[:, None, :] - pos[None, :, :]
    d = np.sqrt((diff ** 2).sum(2))
    iu = np.triu_indices(len(pos), 1)
    dd = np.maximum(d[iu], 1e-9)
    return float(np.sum(A[iu] * dd ** 3) / (3 * k) - k * k * np.sum(np.log(dd)))


def layout(A, n_iter=300, seed=0, k=None, history_at=()):
    """Fruchterman-Reingold. Displacement per step is the force direction capped by a temperature
    that cools linearly to zero. Returns (pos, {iteration: energy}) for iterations in history_at."""
    n = len(A)
    rng = np.random.default_rng(seed)
    k = 1.0 if k is None else k
    pos = rng.standard_normal((n, 2)) * np.sqrt(n) * 0.3 * k
    t0 = 0.1 * np.sqrt(n) * k
    hist = {0: energy(pos, A, k)} if 0 in history_at else {}
    for it in range(1, n_iter + 1):
        f = forces(pos, A, k)
        norm = np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-12)
        temp = t0 * (1 - (it - 1) / n_iter)
        pos = pos + f / norm * np.minimum(norm, temp)
        if it in history_at:
            hist[it] = energy(pos, A, k)
    return pos - pos.mean(0), hist


def hop_distances(A):
    """All-pairs hop counts (inf if disconnected) by repeated frontier expansion."""
    n = len(A)
    D = np.full((n, n), np.inf)
    np.fill_diagonal(D, 0.0)
    reach = np.eye(n, dtype=bool)
    adj = A > 0
    for h in range(1, n):
        new = (reach @ adj) & ~reach
        if not new.any():
            break
        D[new] = h
        reach |= new
    return D


def spearman(a, b):
    def midranks(values):
        _, inverse, counts = np.unique(values, return_inverse=True, return_counts=True)
        midpoints = np.cumsum(counts) - (counts - 1) / 2
        return midpoints[inverse]

    return float(np.corrcoef(midranks(a), midranks(b))[0, 1])


def cycle(n):
    A = np.zeros((n, n))
    i = np.arange(n)
    A[i, (i + 1) % n] = A[(i + 1) % n, i] = 1.0
    return A


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    out = {"item": "029-force-directed-layout", "seed": seed}

    # gradient check
    A0 = knn_graph(rng.standard_normal((25, 3)), 4)
    p0 = rng.standard_normal((25, 2))
    f = forces(p0, A0, 1.0)
    num = np.zeros((3, 2))
    for i in range(3):
        for c in range(2):
            pp, pm = p0.copy(), p0.copy()
            pp[i, c] += 1e-6
            pm[i, c] -= 1e-6
            num[i, c] = -(energy(pp, A0, 1.0) - energy(pm, A0, 1.0)) / 2e-6
    out["force_equals_minus_energy_gradient_max_abs_error"] = float("%.3g" % np.abs(f[:3] - num).max())

    # three populations
    centres = np.array([[0, 0, 0, 0, 0, 0, 0, 0], [6, 0, 0, 0, 0, 0, 0, 0], [3, 6, 0, 0, 0, 0, 0, 0]], float)
    lab = np.repeat(np.arange(3), 50)
    X = centres[lab] + rng.standard_normal((150, 8))
    A = knn_graph(X, 8)
    pos, hist = layout(A, 400, seed=seed, history_at=(0, 50, 100, 200, 400))
    D = np.linalg.norm(pos[:, None] - pos[None], axis=2)
    same = lab[:, None] == lab[None, :]
    off = ~np.eye(150, dtype=bool)
    hop = hop_distances(A)
    iu = np.triu_indices(150, 1)
    reachable = np.isfinite(hop[iu])
    ref_pos = np.random.default_rng(seed).standard_normal((150, 2))
    out["three_populations_150_cells"] = {
        "graph_edges": int(A.sum() // 2),
        "energy_at_iteration": {str(k): _r(v, 2) for k, v in hist.items()},
        "between_over_within_mean_distance": _r(D[~same].mean() / D[same & off].mean(), 3),
        "same_ratio_for_random_positions": _r(np.linalg.norm(ref_pos[:, None] - ref_pos[None], axis=2)[~same].mean()
                                              / np.linalg.norm(ref_pos[:, None] - ref_pos[None], axis=2)[same & off].mean(), 3),
        "spearman_layout_distance_vs_graph_hops": _r(spearman(D[iu][reachable], hop[iu][reachable]), 3),
        "edge_length_over_mean_pair_distance": _r(D[A > 0].mean() / D[off].mean(), 3)}

    # Radius variation measures how close the ring drawing is to circular.
    ring = cycle(60)
    pr, _ = layout(ring, 400, seed=seed)
    rad = np.linalg.norm(pr, axis=1)
    out["ring_graph_60_nodes"] = {"radius_coefficient_of_variation": _r(rad.std() / rad.mean(), 4)}

    # effect of too few iterations
    short = {}
    for n_it in (10, 50, 400):
        p, _ = layout(A, n_it, seed=seed)
        Dd = np.linalg.norm(p[:, None] - p[None], axis=2)
        short["iterations_%d" % n_it] = _r(spearman(Dd[iu][reachable], hop[iu][reachable]), 3)
    out["spearman_vs_hops_by_iterations"] = short
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
