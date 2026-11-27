#!/usr/bin/env python3
"""Toolkit 064: do two accounts submit minutes apart, in a fixed order, again and again?

For every ordered account pair (a, b) the statistic S is the number of b *sessions*
(runs of submissions with gaps < 90 min) that start within w minutes after some
a-submission. Null: b's sessions are placed independently and uniformly in time, a's
timeline is kept. Each session then lands in a's follow windows with probability
q = |union of a's windows| / T, so S ~ Binomial(n_sessions_b, q) and tiny p-values are
exact, which Bonferroni over all ordered pairs needs.

For comparison the item also computes the exact null of a single circular shift of b's
whole timeline. That null keeps more structure but its smallest p-value is about w/T,
so it can never pass a Bonferroni threshold over hundreds of pairs. All accounts are synthetic.
"""
import argparse
import json

import numpy as np

T_MIN = 30 * 24 * 60.0  # board open for 30 days, times in minutes


def make_events(seed, n_background=24, n_bursts=8):
    """{account: sorted times}. Accounts G1 -> G2 -> G3 submit in a fixed order on
    `n_bursts` occasions, 2-6 minutes apart; everyone else submits in random sessions."""
    rng = np.random.default_rng(seed)
    ev = {}

    def sessions(k):
        out = []
        for start in rng.uniform(0, T_MIN, k):
            out.extend(start + np.cumsum(rng.uniform(5, 60, rng.integers(1, 5))))
        return out

    for i in range(n_background):
        ev["acct-%02d" % i] = sessions(rng.poisson(6) + 1)
    group = {g: sessions(2) for g in ("G1", "G2", "G3")}
    for t in rng.uniform(0, T_MIN - 60, n_bursts):
        g2 = t + rng.uniform(2, 6)
        group["G1"].append(t)
        group["G2"].append(g2)
        group["G3"].append(g2 + rng.uniform(2, 6))
    ev.update(group)
    return {k: np.sort(np.mod(v, T_MIN)) for k, v in ev.items()}


def follow_count(ta, tb, w, period=T_MIN, shift=0.0):
    """Number of a-events with a b-event in (t, t + w], circular time."""
    d = np.mod((tb[None, :] + shift) - ta[:, None], period)
    return int(((d > 0) & (d <= w)).any(axis=1).sum())


def union_length(t, w, period=T_MIN):
    """Length of the union of windows [t_i, t_i + w) on the circle."""
    s = np.sort(np.mod(t, period))
    gaps = np.diff(np.concatenate([s, [s[0] + period]]))
    return float(np.minimum(gaps, w).sum())


def exact_shift_null(ta, tb, w, period=T_MIN):
    """Exact distribution of follow_count under a uniform circular shift of tb.
    Returns (counts, probabilities)."""
    base = np.mod(ta[:, None] - tb[None, :], period).ravel()
    bps = np.unique(np.concatenate([base, np.mod(base + w, period), [0.0, period]]))
    mids = (bps[:-1] + bps[1:]) / 2.0
    lens = np.diff(bps)
    d = np.mod((tb[None, None, :] + mids[:, None, None]) - ta[None, :, None], period)
    counts = ((d > 0) & (d <= w)).any(axis=2).sum(axis=1)
    vals = np.unique(counts)
    return vals, np.array([lens[counts == v].sum() for v in vals]) / period


def session_starts(t, gap=90.0):
    """First event of every run of events separated by less than `gap` minutes."""
    t = np.sort(t)
    keep = np.concatenate([[True], np.diff(t) >= gap])
    return t[keep]


def binom_sf(k, n, q):
    """P(X >= k) for X ~ Binomial(n, q)."""
    from math import comb
    return float(min(1.0, sum(comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(k, n + 1))))


def session_test(ta, tb, w, gap=90.0):
    starts = session_starts(tb, gap)
    d = np.mod(starts[:, None] - ta[None, :], T_MIN)
    s = int(((d > 0) & (d <= w)).any(axis=1).sum())
    q = union_length(ta, w) / T_MIN
    return s, len(starts), q, binom_sf(s, len(starts), q)


def scan(events, w=10.0, alpha=0.05):
    names = sorted(events)
    m = len(names) * (len(names) - 1)
    rows = []
    for a in names:
        for b in names:
            if a == b:
                continue
            ta, tb = events[a], events[b]
            s, ns, q, p = session_test(ta, tb, w)
            d = np.mod(tb[None, :] - ta[:, None], T_MIN)
            lags = d[(d > 0) & (d <= w)]
            rows.append({"from": a, "to": b, "sessions_following": s, "b_sessions": ns,
                         "expected": round(ns * q, 3), "p_session": float("%.3g" % p),
                         "significant": bool(p * m <= alpha),
                         "median_lag_min": round(float(np.median(lags)), 2) if len(lags) else None})
    rows.sort(key=lambda r: (r["p_session"], -r["sessions_following"]))
    for r in rows[:6]:  # single-shift null for comparison (floor ~ w/T)
        ta, tb = events[r["from"]], events[r["to"]]
        vals, probs = exact_shift_null(ta, tb, w)
        r["p_single_shift"] = float("%.3g" % probs[vals >= follow_count(ta, tb, w)].sum())
    return rows, m


def run(seed=7, w=10.0, top=6):
    events = make_events(seed)
    rows, m = scan(events, w)
    sig = [r for r in rows if r["significant"]]
    return {"seed": seed, "n_accounts": len(events), "window_min": w, "ordered_pairs_tested": m,
            "bonferroni_threshold": float("%.3g" % (0.05 / m)), "top_pairs": rows[:top],
            "significant_chain": [[r["from"], r["to"]] for r in sig],
            "planted_order": ["G1", "G2", "G3"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--window", type=float, default=10.0)
    a = ap.parse_args()
    print(json.dumps(run(a.seed, a.window), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
