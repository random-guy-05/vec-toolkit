#!/usr/bin/env python3
"""Toolkit 067: full-row copies across accounts, and late jumps onto someone's earlier row.

Rows are grouped by their full metric tuple (all values to 4 decimals). A group with more
than one account is a cross-account copy; the earliest row is the origin. Each copy is
classified from public fields only:
  * co-submission     - same row from two accounts within `co_minutes` (one file, two uploads);
  * late jump         - the copying account's best rises far beyond its own history, onto a
                        row another account posted much earlier (robust z of the jump against
                        the account's own earlier improvements);
  * cross-account copy - anything else.
Same-account duplicates (resubmitting one file) are listed separately as benign.
All accounts are synthetic.
"""
import argparse
import json
import math
from collections import defaultdict

import numpy as np

METRICS = ("de", "dir", "mmd", "vario", "d2", "dice", "nbhd")
DAY = 24 * 60.0


def make_board(seed, n_accounts=30, subs=8, period_days=30, plant=True):
    """accounts, times (minutes), values. Each account improves along a saturating path."""
    rng = np.random.default_rng(seed)
    T = period_days * DAY
    acct, times, vals = [], [], []
    for a in range(n_accounts):
        lvl, gain = rng.normal(62, 5), rng.uniform(2, 8)
        ts = np.sort(rng.uniform(0, T, subs))
        for t in ts:
            row = lvl + gain * (1 - math.exp(-3 * t / T)) + rng.normal(0, 1.5, len(METRICS))
            acct.append("acct-%02d" % a)
            times.append(t)
            vals.append(row)
    vals = np.round(np.array(vals), 4)
    times = np.array(times)
    acct = list(acct)
    if plant:
        def add(a, t, row):
            nonlocal vals, times
            acct.append(a)
            times = np.append(times, t)
            vals = np.vstack([vals, row])

        mid = np.where((times > 0.4 * T) & (times < 0.7 * T))[0]
        src = int(mid[np.argmax(vals[mid].mean(1))])               # strong mid-period row
        lvl = vals.mean() - 6
        for k, t in enumerate(np.sort(rng.uniform(0, 0.9 * T, 6))):  # a weak, slowly improving account
            add("Jumper-sim", t, np.round(lvl + 0.4 * k + rng.normal(0, 0.8, len(METRICS)), 4))
        add("Jumper-sim", 0.97 * T, vals[src])                      # late jump onto src
        twin = np.round(rng.normal(66, 3, len(METRICS)), 4)
        t0 = rng.uniform(0.2 * T, 0.8 * T)
        add("Twin-a", t0, twin)
        add("Twin-b", t0 + 3.0, twin)                                # one file, two accounts
        own = int(rng.integers(0, n_accounts * subs))
        add(acct[own], times[own] + 90.0, vals[own])                 # benign self-duplicate
    return acct, times, vals


def robust_z(x, ref):
    ref = np.asarray(ref, float)
    if len(ref) < 2:
        return float("inf") if x > 0 else 0.0
    med = float(np.median(ref))
    mad = 1.4826 * float(np.median(np.abs(ref - med)))
    return (x - med) / max(mad, 0.25)


def find_copies(acct, times, vals, co_minutes=60.0, late_frac=0.85, z_jump=3.0):
    T = float(times.max())
    score = vals.mean(1)
    groups = defaultdict(list)
    for i in range(len(vals)):
        groups[tuple(vals[i])].append(i)
    cross, self_dup = [], []
    for rows in groups.values():
        if len(rows) < 2:
            continue
        rows.sort(key=lambda r: times[r])
        origin = rows[0]
        for c in rows[1:]:
            lag = float(times[c] - times[origin])
            if acct[c] == acct[origin]:
                self_dup.append({"origin": origin, "copy": c, "account": acct[c], "lag_min": round(lag, 1)})
                continue
            own = np.array([i for i in range(len(vals)) if acct[i] == acct[c] and times[i] < times[c]])
            prev_best = float(score[own].max()) if len(own) else float("nan")
            best_path = np.maximum.accumulate(score[own[np.argsort(times[own])]]) if len(own) else np.array([])
            incs = np.diff(best_path) if len(best_path) > 1 else np.array([])
            jump = float(score[c] - prev_best) if len(own) else 0.0
            z = robust_z(jump, incs[incs > 0]) if len(own) else 0.0
            if lag <= co_minutes:
                kind = "co-submission"
            elif times[c] >= late_frac * T and jump > 0 and z >= z_jump:
                kind = "late jump"
            else:
                kind = "cross-account copy"
            cross.append({"origin": origin, "copy": c, "origin_account": acct[origin],
                          "copy_account": acct[c], "lag_days": round(lag / DAY, 3), "kind": kind,
                          "jump_over_own_best": round(jump, 4), "jump_robust_z": round(min(z, 99.0), 2)})
    return cross, self_dup


def run(seed=7):
    acct, times, vals = make_board(seed)
    cross, self_dup = find_copies(acct, times, vals)
    return {"seed": seed, "n_rows": len(vals), "n_accounts": len(set(acct)),
            "cross_account": cross, "self_duplicates": self_dup}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
