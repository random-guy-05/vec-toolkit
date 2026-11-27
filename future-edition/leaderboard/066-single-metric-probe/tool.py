#!/usr/bin/env python3
"""Toolkit 066: find rows that copy another row and change exactly one metric.

When per-metric scores are revealed, a second account can resubmit someone's file with
one component altered and read off how that single metric responds. On the board this
shows as a later row that equals an earlier row on M-1 metrics (to 4 decimals) and
differs on exactly one. The detector hashes, for each metric m, the tuple of the other
M-1 values; rows sharing a key but differing in m are (source, probe) candidates. Each
candidate gets tie-rarity evidence bits from the shared *continuous* metrics
(sum of log2(N / multiplicity)); lattice and capped metrics must match but add no bits.
Same-account single-metric edits are normal iteration and are reported separately.
All accounts are synthetic.
"""
import argparse
import json
import math
from collections import defaultdict

import numpy as np

METRICS = ("de", "dir", "mmd", "vario", "d2", "dice", "nbhd")
CONTINUOUS = (1, 2, 3, 5, 6)  # de is k/46, d2 is capped at 100


def make_board(seed, n_accounts=40, subs=6, plant=True):
    """Returns accounts, times (hours), values (4 dp), and planted (source, probe, metric)."""
    rng = np.random.default_rng(seed)
    acct, times, vals = [], [], []
    for a in range(n_accounts):
        lvl = rng.normal(65, 6)
        for _ in range(subs):
            row = lvl + rng.normal(0, 4, len(METRICS))
            row[0] = 100.0 * rng.binomial(46, np.clip(lvl / 100, .05, .95)) / 46
            row[4] = min(100.0, lvl + 22 + rng.normal(0, 8))
            acct.append("acct-%02d" % a)
            times.append(rng.uniform(0, 600))
            vals.append(row)
    vals = np.round(np.array(vals), 4)
    times = np.array(times)
    planted = []
    if plant:
        src = int(np.argmin(np.where(times < 300, -vals.mean(1), np.inf)))   # a strong early row
        for k, m in enumerate((0, 0, 0, 2)):                                   # de series + one mmd probe
            row = vals[src].copy()
            row[m] = round(row[m] + (100.0 / 46 if m == 0 else 0.37) * (k + 1), 4)
            vals = np.vstack([vals, row])
            acct.append("Probe-sim")
            times = np.append(times, times[src] + 5 + 3 * k)
            planted.append((src, len(vals) - 1, METRICS[m]))
        own = int(rng.integers(0, len(vals) - 4))                              # benign own edit
        row = vals[own].copy()
        row[6] = round(row[6] + 1.234, 4)
        vals = np.vstack([vals, row])
        acct.append(acct[own])
        times = np.append(times, times[own] + 1)
    return acct, times, vals, planted


def tie_bits(vals, i, j, cols=CONTINUOUS):
    n = len(vals)
    bits = 0.0
    for m in cols:
        if vals[i, m] == vals[j, m]:
            bits += math.log2(n / int(np.sum(vals[:, m] == vals[i, m])))
    return bits


def find_probes(acct, times, vals, min_bits=15.0):
    """[{source, probe, metric, delta, same_account, bits}] with source = earlier row."""
    out = []
    for m in range(vals.shape[1]):
        other = [c for c in range(vals.shape[1]) if c != m]
        groups = defaultdict(list)
        for i in range(len(vals)):
            groups[tuple(vals[i, other])].append(i)
        for rows in groups.values():
            if len(rows) < 2:
                continue
            rows.sort(key=lambda r: times[r])
            src = rows[0]
            for p in rows[1:]:
                if vals[p, m] == vals[src, m]:
                    continue  # full copy, not a single-metric change
                b = tie_bits(vals, src, p)
                if b >= min_bits:
                    out.append({"source": int(src), "probe": int(p), "metric": METRICS[m],
                                "delta": round(float(vals[p, m] - vals[src, m]), 4),
                                "same_account": acct[src] == acct[p], "bits": round(b, 2),
                                "source_account": acct[src], "probe_account": acct[p],
                                "lag": round(float(times[p] - times[src]), 2)})
    return sorted(out, key=lambda d: (d["same_account"], d["source"], d["probe"]))


def series(probes):
    """Cross-account probes grouped by (source, metric): a series shows what was tuned."""
    g = defaultdict(list)
    for p in probes:
        if not p["same_account"]:
            g[(p["source"], p["metric"])].append(p["delta"])
    return [{"source": k[0], "metric": k[1], "n_probes": len(v), "deltas": v} for k, v in g.items()]


def run(seed=7):
    acct, times, vals, planted = make_board(seed)
    probes = find_probes(acct, times, vals)
    return {"seed": seed, "n_rows": len(vals),
            "cross_account_probes": [p for p in probes if not p["same_account"]],
            "same_account_single_metric_edits": [p for p in probes if p["same_account"]],
            "series": series(probes),
            "planted": [{"source": s, "probe": p, "metric": m} for s, p, m in planted]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
