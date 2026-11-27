#!/usr/bin/env python3
"""Toolkit 077: set the flag threshold from a permutation null, not by intuition.

The flagging statistic is the tie-evidence of a pair of rows from different teams,
bits(i, j) = sum over metrics where they tie exactly of log2(N / multiplicity).
Null: permute every metric column independently across rows. That keeps each column's
multiset of values (so lattice and capped columns keep their pile-ups and tie rates) and
destroys any row-level link. The 95th percentile of the null *maximum* pair score is a
threshold with ~5% family-wise false-flag rate for the whole board. This works even when
lattice or capped metrics are included, where analytic base rates are awkward.

Caveat built into the demo: metrics are correlated through team quality (a strong team is
high on every metric), so two rows of similar quality tie on several lattice metrics
together more often than independent columns predict. A plain column permutation breaks
that dependence and gives too low a threshold. The fix used here permutes each column
*within strata* of the row's mean score, which keeps the quality dependence.
Synthetic board with invented teams.
"""
import argparse
import json
import math
from collections import defaultdict

import numpy as np

METRICS = ("de", "dir", "mmd", "vario", "d2", "dice", "nbhd")
CONTINUOUS = [1, 2, 3, 6]


def make_board(seed, n_teams=60, subs=5, plant=True):
    rng = np.random.default_rng(seed)
    vals, team = [], []
    for t in range(n_teams):
        lvl = rng.normal(65, 6)
        p = np.clip(lvl / 100, 0.05, 0.95)
        for _ in range(subs):
            r = lvl + rng.normal(0, 4, len(METRICS))
            r[0] = 100.0 * rng.binomial(46, p) / 46
            r[5] = 100.0 * rng.binomial(25, p) / 25
            r[4] = min(100.0, lvl + 22 + rng.normal(0, 8))
            vals.append(r)
            team.append(t)
    vals, team = np.round(np.array(vals), 4), np.array(team)
    planted = []
    if plant:
        pk = rng.choice(len(vals), 6, replace=False)
        for k, share in enumerate(([1, 2], [3, 6], list(range(7)))):
            a, b = int(pk[2 * k]), int(pk[2 * k + 1])
            vals[b, share] = vals[a, share]
            team[b] = n_teams + k
            planted.append(tuple(sorted((a, b))))
    return vals, team, planted


def pair_scores(vals, team, cols):
    """{(i, j): bits} for cross-team pairs with at least one exact tie in cols."""
    n = len(vals)
    acc = defaultdict(float)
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
                    i, j = rows[x], rows[y]
                    if team[i] != team[j]:
                        acc[(i, j)] += b
    return acc


def strata_of(vals, n_strata):
    """Stratum label per row from quantiles of the row mean (None -> one stratum)."""
    if not n_strata or n_strata <= 1:
        return np.zeros(len(vals), int)
    mean = vals.mean(1)
    edges = np.quantile(mean, np.linspace(0, 1, n_strata + 1)[1:-1])
    return np.searchsorted(edges, mean)


def permute_columns(vals, rng, strata=None):
    """Permute every column independently, within strata if given."""
    strata = np.zeros(len(vals), int) if strata is None else strata
    out = vals.copy()
    for m in range(vals.shape[1]):
        for s in np.unique(strata):
            idx = np.where(strata == s)[0]
            out[idx, m] = vals[rng.permutation(idx), m]
    return out


def null_max(vals, team, cols, n_perm, rng, n_strata=10):
    st = strata_of(vals, n_strata)
    mx = []
    for _ in range(n_perm):
        s = pair_scores(permute_columns(vals, rng, st), team, cols)
        mx.append(max(s.values()) if s else 0.0)
    return np.array(mx)


def run(seed=7, n_perm=200, alpha=0.05, naive_bits=8.0):
    vals, team, planted = make_board(seed)
    rng = np.random.default_rng(seed + 1)
    out = {"seed": seed, "n_rows": len(vals), "n_perm": n_perm, "alpha": alpha, "planted": [list(p) for p in planted]}
    for name, cols in (("continuous_only", CONTINUOUS), ("all_metrics", list(range(len(METRICS))))):
        nm = null_max(vals, team, cols, n_perm, rng)
        thr = float(np.quantile(nm, 1 - alpha, method="higher"))
        thr_plain = float(np.quantile(null_max(vals, team, cols, n_perm, rng, n_strata=0), 1 - alpha, method="higher"))
        obs = pair_scores(vals, team, cols)
        flagged = sorted(p for p, b in obs.items() if b > thr)
        perm_one = pair_scores(permute_columns(vals, rng), team, cols)
        out[name] = {"null_max_quantiles": {q: round(float(np.quantile(nm, float(q))), 2) for q in ("0.5", "0.95", "0.99")},
                     "calibrated_threshold_bits": round(thr, 2),
                     "unstratified_threshold_bits": round(thr_plain, 2),
                     "flagged_pairs": [{"rows": list(p), "bits": round(obs[p], 2)} for p in flagged],
                     "planted_flagged": sum(p in set(flagged) for p in planted),
                     "naive_threshold_bits": naive_bits,
                     "naive_flags_on_one_null_board": sum(b > naive_bits for b in perm_one.values())}
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--perm", type=int, default=200)
    a = ap.parse_args()
    print(json.dumps(run(a.seed, a.perm), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
