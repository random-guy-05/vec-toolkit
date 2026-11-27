#!/usr/bin/env python3
"""Toolkit 069: one overall ranking from several boards - the rule picks the winner.

Teams enter some of several boards (e.g. a temporal scRNA board, two spatial boards and a
perturbation board) whose scores have different spreads. Five aggregation rules are
compared on a synthetic field:
  mean_score    - mean raw score over boards entered (scale-dependent);
  mean_z        - mean of per-board z-scores over boards entered;
  mean_rank     - mean per-board rank over boards entered;
  borda_missing - Borda points, a missing board counts as last place;
  copeland      - pairwise majority over shared boards (wins minus losses).
The item reports each rule's order, the winner, and Kendall tau between rule orders.
"""
import argparse
import json

import numpy as np

BOARDS = ("temporal", "heart", "embryo", "perturb")
WORDS = ("Aster", "Birch", "Cedar", "Dahlia", "Elm", "Fern", "Ginkgo", "Hazel",
         "Iris", "Juniper", "Kelp", "Larch", "Maple", "Nettle", "Olive", "Poppy")


def make_scores(seed, n_teams=14, p_missing=0.2):
    """(n_teams, n_boards) with NaN for boards not entered. Board spreads differ 1x-4x."""
    rng = np.random.default_rng(seed)
    skill = rng.normal(0, 1, n_teams)
    spread = np.array([1.0, 4.0, 2.0, 1.5])
    centre = np.array([75.0, 65.0, 70.0, 60.0])
    s = centre + spread * (skill[:, None] * 2.0 + rng.normal(0, 2.0, (n_teams, len(BOARDS))))
    miss = rng.random(s.shape) < p_missing
    miss[np.arange(n_teams), rng.integers(0, len(BOARDS), n_teams)] = False  # >= 1 board each
    s[miss] = np.nan
    return [WORDS[i] for i in range(n_teams)], np.round(s, 4)


def board_ranks(s):
    """Per-board rank (1 = best) among teams present; NaN where absent; ties averaged."""
    r = np.full(s.shape, np.nan)
    for b in range(s.shape[1]):
        ok = ~np.isnan(s[:, b])
        v = s[ok, b]
        r[ok, b] = [1 + np.sum(v > x) + (np.sum(v == x) - 1) / 2 for x in v]
    return r


def aggregate(s):
    """Dict rule -> per-team value where HIGHER is better."""
    present = ~np.isnan(s)
    r = board_ranks(s)
    n = s.shape[0]
    z = (s - np.nanmean(s, 0)) / np.nanstd(s, 0)
    borda = np.where(present, n - r, 0.0).sum(1)
    cope = np.zeros(n)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            both = present[i] & present[j]
            if both.any():
                w = np.sum(s[i, both] > s[j, both]) - np.sum(s[i, both] < s[j, both])
                cope[i] += np.sign(w)
    return {"mean_score": np.nanmean(s, 1), "mean_z": np.nanmean(z, 1),
            "mean_rank": -np.nanmean(r, 1), "borda_missing": borda, "copeland": cope}


def order(v):
    return list(np.argsort(-v, kind="stable"))


def kendall_tau_a(x, y):
    n = len(x)
    c = 0
    for i in range(n):
        for j in range(i + 1, n):
            c += np.sign(x[i] - x[j]) * np.sign(y[i] - y[j])
    return float(c / (n * (n - 1) / 2))


def run(seed=7):
    names, s = make_scores(seed)
    agg = aggregate(s)
    rules = list(agg)
    taus = {"%s~%s" % (a, b): round(kendall_tau_a(agg[a], agg[b]), 3)
            for i, a in enumerate(rules) for b in rules[i + 1:]}
    return {"seed": seed, "boards": list(BOARDS), "n_teams": len(names),
            "boards_entered": {names[i]: int((~np.isnan(s[i])).sum()) for i in range(len(names))},
            "winners": {k: names[order(v)[0]] for k, v in agg.items()},
            "top5": {k: [names[i] for i in order(v)[:5]] for k, v in agg.items()},
            "n_distinct_winners": len({names[order(v)[0]] for v in agg.values()}),
            "kendall_tau_between_rules": taus}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
