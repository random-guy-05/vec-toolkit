"""Robust aggregation of per-metric skills: what each aggregator costs and what it resists.

Summed skills let one metric compensate for another, so a team that pushes one or two
easily gamed metrics to the ceiling can outrank a balanced team. Compares sum, median,
trimmed mean, minimum, geometric mean of excess over the floor, and rank-sum (Borda):
(1) balanced vs specialist with the same total excess, (2) rank of a team that hacks
one metric to 100, (3) ranking accuracy on honest noisy boards (the efficiency cost).
"""
import argparse
import json

import numpy as np


def _trimmed(x, k=1):
    s = np.sort(x, axis=-1)
    return s[..., k:-k].mean(-1)


def _geo_excess(x):
    return 50.0 + np.exp(np.log(np.clip(x - 50.0, 0.5, None)).mean(-1))


def _borda(x):
    ranks = np.argsort(np.argsort(x, axis=0), axis=0)
    return ranks.sum(1).astype(float)


AGGREGATORS = {
    "sum": lambda x: x.sum(-1),
    "median": lambda x: np.median(x, -1),
    "trimmed_mean_1": _trimmed,
    "minimum": lambda x: x.min(-1),
    "geometric_mean_excess": _geo_excess,
    "rank_sum_borda": _borda,
}


def kendall_tau(a, b):
    i, j = np.triu_indices(len(a), 1)
    sa, sb = np.sign(a[i] - a[j]), np.sign(b[i] - b[j])
    n0 = len(i); ta, tb = (sa == 0).sum(), (sb == 0).sum()
    den = np.sqrt((n0 - ta) * (n0 - tb))
    return float((sa * sb).sum() / den) if den > 0 else 0.0


def run_demo(seed, n_metrics=7, n_teams=20, reps=200):
    rng = np.random.default_rng(seed)
    balanced = np.full(n_metrics, 50.0 + 14.0)                 # 14 excess on each metric
    specialist = np.full(n_metrics, 50.0); specialist[:2] = 50.0 + 49.0   # same 98 total excess
    q = rng.normal(65, 3, n_teams)
    board = q[:, None] + rng.normal(0, 2.0, (n_teams, n_metrics))
    hacker = int(np.argsort(q)[n_teams // 2])                  # a mid-table team
    hacked = board.copy(); hacked[hacker, 0] = 100.0
    out = {}
    for name, f in AGGREGATORS.items():
        if name == "rank_sum_borda":
            pair = f(np.vstack([balanced, specialist, board]))[:2]
            r0 = f(board); r1 = f(hacked)
        else:
            pair = np.array([f(balanced[None])[0], f(specialist[None])[0]])
            r0, r1 = f(board), f(hacked)
        rank = lambda v: int((v > v[hacker]).sum()) + 1
        taus = []
        for _ in range(reps):
            qq = rng.normal(65, 1.5, n_teams)
            taus.append(kendall_tau(f(qq[:, None] + rng.normal(0, 2.0, (n_teams, n_metrics))), qq))
        out[name] = {"balanced_minus_specialist": round(float(pair[0] - pair[1]), 3),
                     "hacker_rank_before": rank(r0), "hacker_rank_after_one_metric_100": rank(r1),
                     "honest_rank_tau": round(float(np.mean(taus)), 4)}
    return {"metrics": n_metrics, "teams": n_teams, "by_aggregator": out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
