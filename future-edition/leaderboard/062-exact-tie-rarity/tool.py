#!/usr/bin/env python3
"""Toolkit 062: how rare is an exact metric tie? Evidence bits and a birthday bound.

On a board of N rows, a value v that appears in `mult` rows of a metric column is
shared by chance about as often as a random row lands on it, so a pair of rows that
share v gains log2(N / mult) bits of evidence that they are related. The item:
  * classifies columns as continuous / lattice (k/n valued) / capped, because only
    continuous, non-capped columns carry tie evidence;
  * computes the expected number of chance tie pairs per column from a smoothed
    density (birthday bound) and compares it with the observed count;
  * lists the row pairs with the most tie bits.
All rows and team names are synthetic.
"""
import argparse
import json
import math
from collections import defaultdict

import numpy as np

WORDS = ("Aster", "Birch", "Cedar", "Dahlia", "Elm", "Fern", "Ginkgo", "Hazel",
         "Iris", "Juniper", "Kelp", "Larch", "Maple", "Nettle", "Olive", "Poppy",
         "Quince", "Rowan", "Sorrel", "Tansy", "Umber", "Vetch", "Willow", "Yarrow")
METRICS = ("de", "dir", "mmd", "vario", "d2", "dice", "nbhd")
RES = 1e-4  # the board prints 4 decimals


def make_board(seed, n_teams=60, subs=5, plant=True):
    """Rows (team, values). de = 100*k/46 (lattice), d2 capped at 100, others continuous."""
    rng = np.random.default_rng(seed)
    teams, vals = [], []
    for t in range(n_teams):
        lvl = rng.normal(65, 6)
        for _ in range(subs):
            row = lvl + rng.normal(0, 4, len(METRICS))
            row[0] = 100.0 * rng.binomial(46, np.clip(lvl / 100, 0.05, 0.95)) / 46
            row[4] = min(100.0, lvl + 20 + rng.normal(0, 8))
            teams.append(WORDS[t % 24] + str(t // 24 + 1))
            vals.append(row)
    vals = np.round(np.array(vals), 4)
    planted = []
    if plant:
        n = len(vals)
        a, b = rng.choice(n, 2, replace=False)        # full-row copy across teams
        vals[b] = vals[a]; teams[b] = "Copy-sim"; planted.append(sorted((int(a), int(b))))
        c, d = rng.choice(np.setdiff1d(np.arange(n), [a, b]), 2, replace=False)
        vals[d, [1, 2, 3]] = vals[c, [1, 2, 3]]       # three continuous metrics shared
        teams[d] = "Partial-sim"; planted.append(sorted((int(c), int(d))))
    return teams, vals, planted


def multiplicity(col):
    """For each row, how many rows share its exact value in this column."""
    _, inv, cnt = np.unique(col, return_inverse=True, return_counts=True)
    return cnt[inv]


def classify(col, lattice_frac=0.5, cap_mass=0.02):
    """'lattice' if few distinct values, 'capped' if mass piles at the max, else 'continuous'."""
    n = len(col)
    distinct = len(np.unique(col)) / n
    at_max = float(np.mean(col == col.max()))
    if distinct < lattice_frac:
        kind = "lattice"
    elif at_max > cap_mass:
        kind = "capped"
    else:
        kind = "continuous"
    return {"kind": kind, "distinct_frac": round(distinct, 4), "mass_at_max": round(at_max, 4)}


def tie_pair_count(col):
    m = np.unique(col, return_counts=True)[1]
    return int(np.sum(m * (m - 1) // 2))


def expected_tie_pairs(col, res=RES, bins=40):
    """Birthday bound: C(N,2) * P(two random rows tie), P = res * E[f(X)] with f a
    leave-one-out histogram density. Valid for continuous columns only."""
    n = len(col)
    cnt, edges = np.histogram(col, bins=bins)
    h = edges[1] - edges[0]
    idx = np.clip(np.searchsorted(edges, col, side="right") - 1, 0, bins - 1)
    f = (cnt[idx] - 1) / ((n - 1) * h)
    q = res * float(np.mean(f))
    return n * (n - 1) / 2 * q


def poisson_sf(k, lam):
    """P(X >= k) for X ~ Poisson(lam)."""
    if k <= 0:
        return 1.0
    return max(0.0, 1.0 - sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(k)))


def pair_bits(vals, cols):
    """{(i, j): (bits, [metrics])} summing log2(N/mult) over shared values in `cols`."""
    n = len(vals)
    acc = defaultdict(lambda: [0.0, []])
    for m in cols:
        groups = defaultdict(list)
        for i, v in enumerate(vals[:, m]):
            groups[v].append(i)
        for rows in groups.values():
            if len(rows) < 2:
                continue
            b = math.log2(n / len(rows))
            for x in range(len(rows)):
                for y in range(x + 1, len(rows)):
                    e = acc[(rows[x], rows[y])]
                    e[0] += b
                    e[1].append(METRICS[m])
    return dict(acc)


def run(seed=7, top=5):
    teams, vals, planted = make_board(seed)
    n = len(vals)
    cols = []
    for m, name in enumerate(METRICS):
        c = classify(vals[:, m])
        c["metric"] = name
        c["observed_tie_pairs"] = tie_pair_count(vals[:, m])
        if c["kind"] == "continuous":
            lam = expected_tie_pairs(vals[:, m])
            c["expected_chance_tie_pairs"] = round(lam, 3)
            c["p_observed_or_more"] = round(poisson_sf(c["observed_tie_pairs"], lam), 6)
        cols.append(c)
    elig = [m for m, c in enumerate(cols) if c["kind"] == "continuous"]
    bits = pair_bits(vals, elig)
    best = sorted(bits.items(), key=lambda kv: -kv[1][0])[:top]
    return {"seed": seed, "n_rows": n, "bits_per_shared_unique_value": round(math.log2(n / 2), 3),
            "columns": cols, "eligible_metrics": [METRICS[m] for m in elig],
            "top_pairs": [{"rows": list(k), "teams": [teams[k[0]], teams[k[1]]],
                           "bits": round(v[0], 2), "shared": v[1]} for k, v in best],
            "planted_pairs": planted}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
