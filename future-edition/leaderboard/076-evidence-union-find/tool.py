#!/usr/bin/env python3
"""Toolkit 076: cluster accounts by pooled evidence with an explicit bit threshold.

Evidence that two accounts are linked comes as bits from several sources: exact ties on
continuous metrics (sum of log2(N / multiplicity) over shared values), plus any external
edges you supply (submission cadence, name templates...). Account-pair evidence is the
sum over their row pairs and external edges. Accounts are joined with union-find when a
pair reaches T bits. Single linkage chains (A-B strong, B-C strong, A-C nothing), so each
cluster reports its weakest spanning link and the share of member pairs with direct
evidence >= T. A threshold sweep shows how the clustering refines as T rises.
All accounts are synthetic; a cluster is a pattern to review, not a finding.
"""
import argparse
import itertools
import json
import math
from collections import defaultdict

import numpy as np

METRICS = ("de", "dir", "mmd", "vario", "d2", "dice", "nbhd")
CONTINUOUS = (1, 2, 3, 5, 6)


class UnionFind:
    def __init__(self, items):
        self.parent = {x: x for x in items}
        self.rank = {x: 0 for x in items}

    def find(self, x):
        root = x
        while self.parent[root] != root:
            root = self.parent[root]
        while self.parent[x] != root:
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        self.rank[ra] += self.rank[ra] == self.rank[rb]

    def groups(self):
        g = defaultdict(list)
        for x in self.parent:
            g[self.find(x)].append(x)
        return sorted((sorted(v) for v in g.values()), key=lambda v: (-len(v), v))


def make_board(seed, n_accounts=40, subs=6):
    """Background accounts plus a copy chain A1-A2-A3, a partial pair B1-B2, and an
    external cadence edge C1-C2 (12 bits) that is too weak alone."""
    rng = np.random.default_rng(seed)
    acct, vals = [], []

    def row(lvl):
        r = lvl + rng.normal(0, 4, len(METRICS))
        r[0] = 100.0 * rng.binomial(46, np.clip(lvl / 100, .05, .95)) / 46
        r[4] = min(100.0, lvl + 22 + rng.normal(0, 8))
        return r

    names = ["acct-%02d" % i for i in range(n_accounts)] + ["A1", "A2", "A3", "B1", "B2", "C1", "C2"]
    for a in names:
        lvl = rng.normal(65, 6)
        for _ in range(subs):
            acct.append(a)
            vals.append(row(lvl))
    vals = np.round(np.array(vals), 4)
    idx = {a: [i for i, x in enumerate(acct) if x == a] for a in names}
    vals[idx["A2"][0]] = vals[idx["A1"][2]]                      # full copy
    vals[idx["A3"][1], [1, 2, 3, 5]] = vals[idx["A2"][4], [1, 2, 3, 5]]  # 4 continuous metrics
    vals[idx["B2"][3], [2, 3, 6]] = vals[idx["B1"][1], [2, 3, 6]]        # 3 continuous metrics
    external = {("C1", "C2"): 12.0}
    return acct, vals, external


def account_evidence(acct, vals, external=None, cols=CONTINUOUS):
    """{(a, b): bits} summed over cross-account row pairs plus external edges."""
    n = len(vals)
    ev = defaultdict(float)
    for m in cols:
        groups = defaultdict(list)
        for i, v in enumerate(vals[:, m]):
            groups[v].append(i)
        for rows in groups.values():
            if len(rows) < 2:
                continue
            b = math.log2(n / len(rows))
            for i, j in itertools.combinations(rows, 2):
                if acct[i] != acct[j]:
                    ev[tuple(sorted((acct[i], acct[j])))] += b
    for k, b in (external or {}).items():
        ev[tuple(sorted(k))] += b
    return dict(ev)


def cluster(accounts, ev, T):
    uf = UnionFind(accounts)
    for (a, b), bits in ev.items():
        if bits >= T:
            uf.union(a, b)
    return [g for g in uf.groups() if len(g) > 1]


def describe(group, ev, T):
    """Weakest link of the maximum spanning tree and share of pairs with direct evidence >= T."""
    pairs = list(itertools.combinations(group, 2))
    w = {p: ev.get(p, 0.0) for p in pairs}
    uf = UnionFind(group)
    bottleneck = math.inf
    for p in sorted(pairs, key=lambda p: -w[p]):
        if uf.find(p[0]) != uf.find(p[1]):
            uf.union(*p)
            bottleneck = min(bottleneck, w[p])
    direct = float(np.mean([w[p] >= T for p in pairs]))
    return {"members": group, "weakest_link_bits": round(bottleneck, 2),
            "direct_pair_share": round(direct, 3), "chained": direct < 1.0}


def run(seed=7, T=20.0, sweep=(5, 10, 15, 20, 30, 45, 60)):
    acct, vals, external = make_board(seed)
    accounts = sorted(set(acct))
    ev = account_evidence(acct, vals, external)
    top = sorted(ev.items(), key=lambda kv: -kv[1])[:8]
    return {"seed": seed, "n_rows": len(vals), "n_accounts": len(accounts), "threshold_bits": T,
            "single_chance_tie_bits": round(math.log2(len(vals) / 2), 2),
            "top_account_pairs": [{"pair": list(k), "bits": round(v, 2)} for k, v in top],
            "clusters": [describe(g, ev, T) for g in cluster(accounts, ev, T)],
            "sweep": [{"T": t, "clusters": cluster(accounts, ev, t)} for t in sweep]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--threshold", type=float, default=20.0)
    a = ap.parse_args()
    print(json.dumps(run(a.seed, a.threshold), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
