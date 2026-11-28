#!/usr/bin/env python3
"""Methods Kit 063: detecting branch points on a kNN graph.

Developmental trajectories branch. A simple and robust way to find where is to
work on the kNN graph of cells: take geodesic (shortest-path) distance from a
root, call the cell farthest from the root a tip, then repeatedly add the cell
that is farthest from the part of the tree already found. The place where that
new path leaves the old one is a branch point. This item implements the
graph, Dijkstra with parent pointers, the greedy tip search with a minimum
branch length, and the branch-point rule, and tests it on planted Y- and
comb-shaped point clouds.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import heapq
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def knn_graph(X, k=10):
    """Symmetric kNN graph as adjacency lists [(neighbour, euclidean distance), ...]."""
    s = (X * X).sum(1)
    D = np.sqrt(np.maximum(s[:, None] + s[None, :] - 2 * X @ X.T, 0.0))
    np.fill_diagonal(D, np.inf)
    nn = np.argsort(D, axis=1)[:, :k]
    edges = {}
    for i in range(len(X)):
        for j in nn[i]:
            a, b = (i, int(j)) if i < j else (int(j), i)
            edges[(a, b)] = D[i, j]
    adj = [[] for _ in range(len(X))]
    for (a, b), w in edges.items():
        adj[a].append((b, w))
        adj[b].append((a, w))
    return adj


def dijkstra(adj, sources):
    """Shortest-path distance from a set of sources and the parent of each node on a shortest path."""
    n = len(adj)
    dist = np.full(n, np.inf)
    parent = np.full(n, -1, dtype=np.int64)
    heap = []
    for s in sources:
        dist[s] = 0.0
        heap.append((0.0, int(s)))
    heapq.heapify(heap)
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                parent[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, parent


def find_tips_and_branches(adj, root, min_branch_frac=0.2, max_tips=10):
    """Greedy tip search. Each new tip is the cell farthest (geodesic) from the tree found so far; its
    branch point is the tree node nearest to it by graph distance, i.e. where its branch leaves the tree.
    (Following root-based shortest-path parents instead would merge at an arbitrary node along a shared
    stem, because equal-length paths through a noisy tube are interchangeable.)
    Returns dict with root geodesic distance, tips (discovery order), branch_points (for every tip
    after the first), attach_nodes (all tips) and the tree node mask."""
    d_root, _ = dijkstra(adj, [root])
    if not np.all(np.isfinite(d_root)):
        raise ValueError("graph is disconnected; increase k")
    cutoff = min_branch_frac * d_root.max()
    in_tree = np.zeros(len(adj), bool)
    in_tree[root] = True
    tips, branches = [], []
    for _ in range(max_tips):
        d_tree, par_tree = dijkstra(adj, np.flatnonzero(in_tree))
        tip = int(np.argmax(d_tree))
        if d_tree[tip] < cutoff:
            break
        node = tip
        path = []
        while not in_tree[node]:
            path.append(node)
            node = int(par_tree[node])
        in_tree[path] = True
        tips.append(tip)
        branches.append(node)
    return {"d_root": d_root, "tips": tips, "branch_points": branches[1:], "attach_nodes": branches, "tree": in_tree}


def y_shape(n_per_unit, rng, noise=0.03, angle=0.7):
    """Stem of length 1 up to the origin, then two arms of length 1 at +-angle from vertical. Junction = (0, 0)."""
    def seg(p0, p1):
        n = int(n_per_unit * np.linalg.norm(p1 - p0))
        t = rng.random(n)[:, None]
        return p0 + t * (p1 - p0)
    o = np.zeros(2)
    up = lambda a: np.array([np.sin(a), np.cos(a)])
    X = np.vstack([seg(np.array([0.0, -1.0]), o), seg(o, up(angle)), seg(o, up(-angle))])
    return X + rng.normal(0, noise, X.shape), np.array([0.0, 0.0])


def comb_shape(n_per_unit, rng, noise=0.03):
    """Main axis (0,0)-(3,0) with side branches of length 1 at x=1 and x=2. Junctions (1,0) and (2,0)."""
    def seg(p0, p1):
        n = int(n_per_unit * np.linalg.norm(np.array(p1) - np.array(p0)))
        t = rng.random(n)[:, None]
        return np.array(p0) + t * (np.array(p1) - np.array(p0))
    X = np.vstack([seg((0, 0), (3, 0)), seg((1, 0), (1, 1)), seg((2, 0), (2, 1))])
    return X + rng.normal(0, noise, X.shape), np.array([[1.0, 0.0], [2.0, 0.0]])


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    out = {"item": "063-branch-points-knn-graph", "seed": seed}
    X, junction = y_shape(300, rng)
    adj = knn_graph(X, 10)
    root = int(np.argmin(X[:, 1]))
    res = find_tips_and_branches(adj, root)
    bp = X[res["branch_points"]]
    out["y_shape"] = {
        "n_cells": len(X), "n_tips_found": len(res["tips"]), "n_branch_points": len(bp),
        "branch_point_distance_to_true_junction": [_r(np.linalg.norm(b - junction)) for b in bp],
        "tip_positions": [[_r(v, 2) for v in X[t]] for t in res["tips"]],
    }
    # the same cloud, rooted at the end of one arm instead of the stem
    root2 = int(np.argmax(X[:, 0]))
    res2 = find_tips_and_branches(adj, root2)
    out["y_shape_rooted_at_arm_end"] = {
        "n_branch_points": len(res2["branch_points"]),
        "branch_point_distance_to_true_junction": [_r(np.linalg.norm(X[b] - junction)) for b in res2["branch_points"]],
    }
    Xc, jc = comb_shape(250, rng)
    resc = find_tips_and_branches(knn_graph(Xc, 10), int(np.argmin(Xc[:, 0])))
    bc = Xc[resc["branch_points"]]
    out["comb_shape"] = {
        "n_branch_points": len(bc),
        "nearest_true_junction_distance": sorted(_r(np.min(np.linalg.norm(jc - b, axis=1))) for b in bc),
    }
    L = np.c_[np.sort(rng.random(400)) * 3, rng.normal(0, 0.03, 400)]
    resl = find_tips_and_branches(knn_graph(L, 10), 0)
    out["unbranched_line"] = {"n_tips_found": len(resl["tips"]), "n_branch_points": len(resl["branch_points"])}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
