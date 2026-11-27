"""Tie-breaking rules for rounded leaderboard scores: how often they decide a prize, and
whether they pick the truly better team.

Synthetic teams have a true quality; each team's board score is the best of its noisy
submissions (so more submissions inflate the score), rounded to d decimals. For ties at
the prize boundary (top 3) the tool compares rules: unrounded score, fewest submissions,
earliest timestamp, secondary metric, and shared placing.
"""
import argparse
import json

import numpy as np


def simulate_board(rng, n_teams=40, noise=0.6):
    q = rng.normal(70.0, 1.0, n_teams)
    n_sub = rng.integers(1, 40, n_teams)
    best_noise = np.array([rng.normal(0, noise, k).max() for k in n_sub])
    raw = q + best_noise
    secondary = q + rng.normal(0, 1.0, n_teams)          # a correlated secondary metric
    timestamp = rng.random(n_teams)                      # unrelated to quality
    return q, raw, n_sub, secondary, timestamp


RULES = {
    "unrounded_score": lambda i, j, raw, ns, sec, ts: i if raw[i] > raw[j] else j,
    "fewest_submissions": lambda i, j, raw, ns, sec, ts: i if ns[i] < ns[j] else (j if ns[j] < ns[i] else None),
    "earliest_timestamp": lambda i, j, raw, ns, sec, ts: i if ts[i] < ts[j] else j,
    "secondary_metric": lambda i, j, raw, ns, sec, ts: i if sec[i] > sec[j] else j,
}


def run_demo(seed, decimals=(0, 1, 2), boards=3000, prize_k=3):
    rng = np.random.default_rng(seed)
    out = {}
    for d in decimals:
        tie_boards, correct, decided = 0, {r: 0 for r in RULES}, {r: 0 for r in RULES}
        for _ in range(boards):
            q, raw, ns, sec, ts = simulate_board(rng)
            shown = np.round(raw, d)
            order = np.argsort(-shown, kind="stable")
            cut = shown[order[prize_k - 1]]
            if shown[order[prize_k]] != cut:
                continue                                    # no tie straddles the prize line
            tie_boards += 1
            tied = np.flatnonzero(shown == cut)
            i, j = rng.choice(tied, 2, replace=False)
            better = i if q[i] > q[j] else j
            for r, f in RULES.items():
                w = f(i, j, raw, ns, sec, ts)
                if w is not None:
                    decided[r] += 1
                    correct[r] += int(w == better)
        out[f"decimals={d}"] = {
            "p_tie_at_prize_line": round(tie_boards / boards, 4),
            "p_rule_picks_truly_better": {r: (round(correct[r] / decided[r], 3) if decided[r] else None)
                                          for r in RULES}}
    return {"boards_per_setting": boards, "prize_places": prize_k, "by_rounding": out,
            "shared_placing": "always fair to both teams but splits the prize; use when no rule beats 0.5"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
