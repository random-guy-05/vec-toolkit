"""Reconstruct a lineage tree from categorical readouts with neighbour joining."""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))



def categorical_distance(observations):
    """Fraction of jointly observed feature calls that disagree for each pair.

    Rows are sampled cells. Columns are categorical features, with -1 for missing.
    """
    calls = np.asarray(observations)
    if calls.ndim != 2 or len(calls) < 3 or np.any(calls < -1):
        raise ValueError("expected at least three rows with nonnegative categories or -1")
    left, right = calls[:, None, :], calls[None, :, :]
    observed = (left >= 0) & (right >= 0)
    shared = observed.sum(axis=2)
    if np.any(shared[np.triu_indices(len(calls), 1)] == 0):
        raise ValueError("some cell pairs have no jointly observed features")
    disagreement = (observed & (left != right)).sum(axis=2)
    distance = disagreement / np.maximum(shared, 1)
    np.fill_diagonal(distance, 0)
    return distance


# --------------------------------------------------------------------------- neighbour joining
def neighbour_joining(D):
    """Saitou-Nei neighbour joining on a symmetric distance matrix D (n, n).
    Returns a list of joins (node_a, node_b, new_node, branch_a, branch_b); leaves are 0..n-1,
    internal nodes n, n+1, ... The last three (or two) active nodes are joined at a final centre node."""
    D = np.array(D, float)
    n = len(D)
    active = list(range(n))
    joins = []
    nxt = n
    big = D.copy()
    while len(active) > 3:
        m = len(active)
        sub = big[np.ix_(active, active)]
        r = sub.sum(1)
        Q = (m - 2) * sub - r[:, None] - r[None, :]
        np.fill_diagonal(Q, np.inf)
        i, j = np.unravel_index(np.argmin(Q), Q.shape)
        a, b = active[i], active[j]
        la = 0.5 * sub[i, j] + (r[i] - r[j]) / (2 * (m - 2))
        lb = sub[i, j] - la
        dnew = 0.5 * (sub[i] + sub[j] - sub[i, j])
        grown = np.zeros((nxt + 1, nxt + 1))
        grown[:nxt, :nxt] = big
        for t, c in enumerate(active):
            grown[nxt, c] = grown[c, nxt] = dnew[t]
        big = grown
        joins.append((a, b, nxt, la, lb))
        active = [c for c in active if c not in (a, b)] + [nxt]
        nxt += 1
    joins.append(tuple(active) + (nxt,))
    return joins


def splits_from_joins(joins, n):
    """Non-trivial bipartitions (as frozensets of the side without leaf 0) of the NJ tree."""
    clade = {i: frozenset([i]) for i in range(n)}
    for j in joins[:-1]:
        a, b, new = j[0], j[1], j[2]
        clade[new] = clade[a] | clade[b]
    # every node created by a join is one side of an edge; the final centre has no parent edge
    return _normalise([clade[k] for k in clade if k >= n], n)


def splits_from_nested(tree, n):
    """Non-trivial bipartitions of a rooted tree given as nested tuples of leaf indices."""
    out = []

    def walk(t):
        if isinstance(t, int):
            return frozenset([t])
        s = frozenset().union(*[walk(c) for c in t])
        out.append(s)
        return s

    walk(tree)
    return _normalise(out, n)


def _normalise(sets, n):
    full = frozenset(range(n))
    res = set()
    for s in sets:
        side = full - s if 0 in s else s
        if 1 < len(side) < n - 1:
            res.add(side)
    return res


def robinson_foulds(s1, s2, n):
    """Normalised Robinson-Foulds distance between two sets of splits of binary trees on n leaves:
    |s1 symmetric-difference s2| / (2 (n - 3)); 0 = same topology, 1 = no split in common."""
    if n < 4:
        raise ValueError("normalised distance needs at least four leaves")
    return len(s1 ^ s2) / (2.0 * (n - 3))


def random_tree(n, rng):
    """Random binary tree on leaves 0..n-1 by random pairwise merging (nested tuples)."""
    pool = list(range(n))
    while len(pool) > 1:
        i, j = sorted(rng.choice(len(pool), 2, replace=False))
        b, a = pool.pop(j), pool.pop(i)
        pool.append((a, b))
    return pool[0]


def tree_metric(tree, n, rng):
    """Path-length distances between leaves of a tree (nested tuples) with random positive branch lengths."""
    D = np.zeros((n, n))

    def walk(t):
        if isinstance(t, int):
            return {t: 0.0}
        depth = {}
        groups = []
        for c in t:
            sub = walk(c)
            L = rng.uniform(0.1, 1.0)
            sub = {k: v + L for k, v in sub.items()}
            groups.append(sub)
        for gi in range(len(groups)):
            for gj in range(gi + 1, len(groups)):
                for x, dx in groups[gi].items():
                    for y, dy in groups[gj].items():
                        D[x, y] = D[y, x] = dx + dy
            depth.update(groups[gi])
        return depth

    walk(tree)
    return D



def tree_feature_matrix(tree, n):
    """Construct binary clade membership features for an abstract tree."""
    columns = []

    def walk(node):
        if isinstance(node, int):
            leaves = [node]
        else:
            leaves = [leaf for child in node for leaf in walk(child)]
        indicator = np.zeros(n, dtype=int)
        indicator[leaves] = 1
        columns.append(indicator)
        return leaves

    walk(tree)
    # Leave out the constant column for the whole tree.
    return np.column_stack(columns[:-1])


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n = 24
    tree = random_tree(n, rng)
    true_splits = splits_from_nested(tree, n)
    calls = tree_feature_matrix(tree, n)
    complete = categorical_distance(calls)
    missing_calls = calls.copy()
    missing_calls[rng.random(calls.shape) < 0.25] = -1
    missing = categorical_distance(missing_calls)
    random_splits = splits_from_nested(random_tree(n, rng), n)
    cases = [
        ("complete_calls", splits_from_joins(neighbour_joining(complete), n)),
        ("incomplete_calls", splits_from_joins(neighbour_joining(missing), n)),
        ("unrelated_tree", random_splits),
    ]
    return {
        "seed": seed, "cells": n, "features": calls.shape[1],
        "missing_fraction": _r((missing_calls == -1).mean()),
        "robinson_foulds_by_input": {name: _r(robinson_foulds(splits, true_splits, n)) for name, splits in cases},
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
