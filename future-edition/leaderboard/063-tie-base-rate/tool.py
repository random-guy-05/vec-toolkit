#!/usr/bin/env python3
"""Toolkit 063: calibrate the base rate of "k or more exact ties" before flagging pairs.

A rule like "flag any two rows that tie exactly on >= 2 metrics" sounds strict, but
its false-flag count is C(N,2) * P(>= 2 ties | unrelated rows). This item computes that
base rate two ways (analytic Poisson-binomial over per-metric collision probabilities,
and empirically over all pairs) for every metric set and threshold, and shows how
lattice (k/n) and capped metrics make a naive rule flag hundreds of unrelated pairs.
All rows and team names are synthetic.
"""
import argparse
import json
from collections import defaultdict

import numpy as np

METRICS = ("de", "dir", "mmd", "vario", "d2", "dice", "nbhd")
LATTICE = ("de", "dice")
CAPPED = ("d2",)


def make_board(seed, n_teams=60, subs=5, plant=True):
    rng = np.random.default_rng(seed)
    vals, team = [], []
    for t in range(n_teams):
        lvl = rng.normal(65, 6)
        for _ in range(subs):
            row = lvl + rng.normal(0, 4, len(METRICS))
            p = np.clip(lvl / 100, 0.05, 0.95)
            row[0] = 100.0 * rng.binomial(46, p) / 46
            row[5] = 100.0 * rng.binomial(25, p) / 25
            row[4] = min(100.0, lvl + 22 + rng.normal(0, 8))
            vals.append(row)
            team.append(t)
    vals = np.round(np.array(vals), 4)
    team = np.array(team)
    planted = []
    if plant:
        n = len(vals)
        picks = rng.choice(n, 8, replace=False)
        for k in range(4):
            a, b = int(picks[2 * k]), int(picks[2 * k + 1])
            share = [1, 2, 3, 6] if k == 0 else list(rng.choice([1, 2, 3, 6], 2, replace=False))
            vals[b, share] = vals[a, share]
            team[b] = n_teams + k
            planted.append(sorted((a, b)))
    return vals, team, planted


def collision_prob(col, res=1e-4, bins=40):
    """P(two unrelated rows tie): exact counting for lattice/capped columns
    (sum of squared value frequencies) and a smoothed density for continuous ones,
    where one-off planted ties would otherwise dominate."""
    n = len(col)
    m = np.unique(col, return_counts=True)[1]
    empirical = float(np.sum(m * (m - 1)) / (n * (n - 1)))
    cnt, edges = np.histogram(col, bins=bins)
    h = edges[1] - edges[0]
    idx = np.clip(np.searchsorted(edges, col, side="right") - 1, 0, bins - 1)
    smooth = res * float(np.mean((cnt[idx] - 1) / ((n - 1) * h)))
    return empirical if len(m) < 0.5 * n or m.max() > 0.02 * n else smooth


def poisson_binomial_sf(q, k):
    """P(at least k successes) for independent Bernoulli(q_i), exact DP."""
    dist = np.zeros(len(q) + 1)
    dist[0] = 1.0
    for p in q:
        dist[1:] = dist[1:] * (1 - p) + dist[:-1] * p
        dist[0] *= 1 - p
    return float(dist[k:].sum())


def pair_tie_counts(vals, cols):
    """{(i, j): number of exactly tied metrics among cols} for pairs with >= 1 tie."""
    acc = defaultdict(int)
    for m in cols:
        groups = defaultdict(list)
        for i, v in enumerate(vals[:, m]):
            groups[v].append(i)
        for rows in groups.values():
            for x in range(len(rows)):
                for y in range(x + 1, len(rows)):
                    acc[(rows[x], rows[y])] += 1
    return acc


def run(seed=7):
    vals, team, planted = make_board(seed)
    n = len(vals)
    n_pairs = n * (n - 1) // 2
    sets = {"all_metrics": list(range(len(METRICS))),
            "continuous_only": [i for i, m in enumerate(METRICS) if m not in LATTICE + CAPPED]}
    q = {m: collision_prob(vals[:, i]) for i, m in enumerate(METRICS)}
    planted_set = {tuple(p) for p in planted}
    table = []
    for name, cols in sets.items():
        counts = pair_tie_counts(vals, cols)
        cross = {p: c for p, c in counts.items() if team[p[0]] != team[p[1]]}
        for k in (1, 2, 3):
            base = poisson_binomial_sf([q[METRICS[c]] for c in cols], k)
            flagged = {p for p, c in cross.items() if c >= k}
            table.append({"metric_set": name, "min_ties": k,
                          "analytic_base_rate": float("%.3g" % base),
                          "empirical_base_rate": float("%.3g" % (sum(c >= k for c in counts.values()) / n_pairs)),
                          "expected_false_flags": float("%.3g" % (base * n_pairs)),
                          "flagged_cross_team_pairs": len(flagged),
                          "planted_recovered": len(flagged & planted_set)})
    return {"seed": seed, "n_rows": n, "n_pairs": n_pairs,
            "collision_prob": {m: float("%.3g" % v) for m, v in q.items()},
            "table": table, "n_planted": len(planted)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
