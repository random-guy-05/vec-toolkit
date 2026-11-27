#!/usr/bin/env python3
"""Toolkit 075: Pareto fronts across metrics - who is best at *something*.

An aggregate score hides trade-offs: one team may win expression metrics and lose
geometry. Row a dominates row b if a >= b on every metric and > on at least one.
The item computes non-dominated sorting (front 1 = undominated, front 2 = undominated
once front 1 is removed, ...), how many rows dominate each row, crowding distance within
a front, and which teams win under at least one positive weighting of the metrics.
Every weighted-sum winner lies on front 1, but front-1 rows in a concave part of the
front win under no weighting. Synthetic teams with a built-in expression/geometry trade-off.
"""
import argparse
import json

import numpy as np

METRICS = ("de", "mmd", "vario", "d2", "nbhd")
WORDS = ("Aster", "Birch", "Cedar", "Dahlia", "Elm", "Fern", "Ginkgo", "Hazel", "Iris",
         "Juniper", "Kelp", "Larch", "Maple", "Nettle", "Olive", "Poppy", "Quince", "Rowan",
         "Sorrel", "Tansy", "Umber", "Vetch", "Willow", "Yarrow")


def make_board(seed, n_teams=24):
    rng = np.random.default_rng(seed)
    skill = rng.normal(0, 1, n_teams)
    trade = rng.uniform(-1, 1, n_teams)  # +: expression-leaning, -: geometry-leaning
    expr = 65 + 4 * skill + 6 * trade
    geo = 65 + 4 * skill - 6 * trade
    X = np.column_stack([expr, expr, geo, geo, (expr + geo) / 2]) + rng.normal(0, 1.5, (n_teams, 5))
    return [WORDS[i] for i in range(n_teams)], np.round(X, 4)


def dominates(a, b):
    return bool(np.all(a >= b) and np.any(a > b))


def dominance_matrix(X):
    ge = np.all(X[:, None, :] >= X[None, :, :], axis=2)
    gt = np.any(X[:, None, :] > X[None, :, :], axis=2)
    return ge & gt  # D[i, j]: i dominates j


def nondominated_sort(X):
    """Front number per row (1 = undominated)."""
    D = dominance_matrix(X)
    front = np.zeros(len(X), int)
    remaining = np.ones(len(X), bool)
    f = 1
    while remaining.any():
        dominated = (D[remaining][:, remaining]).any(axis=0)
        idx = np.where(remaining)[0][~dominated]
        front[idx] = f
        remaining[idx] = False
        f += 1
    return front


def crowding(X):
    """NSGA-II crowding distance within the given set (boundary rows get inf)."""
    n, m = X.shape
    d = np.zeros(n)
    for j in range(m):
        o = np.argsort(X[:, j], kind="stable")
        span = X[o[-1], j] - X[o[0], j]
        d[o[0]] = d[o[-1]] = np.inf
        if span > 0 and n > 2:
            d[o[1:-1]] += (X[o[2:], j] - X[o[:-2], j]) / span
    return d


def weight_winners(X, n_w, rng):
    """Rows that maximise w.X for at least one of n_w random positive weight vectors."""
    W = rng.dirichlet(np.ones(X.shape[1]), n_w)
    wins = np.argmax(X @ W.T, axis=0)
    return sorted(set(int(i) for i in wins))


def run(seed=7, n_w=5000):
    names, X = make_board(seed)
    front = nondominated_sort(X)
    D = dominance_matrix(X)
    f1 = np.where(front == 1)[0]
    cd = crowding(X[f1])
    ww = weight_winners(X, n_w, np.random.default_rng(seed + 1))
    agg = X.mean(1)
    return {"seed": seed, "metrics": list(METRICS), "n_teams": len(names),
            "n_fronts": int(front.max()),
            "front_sizes": [int(np.sum(front == f)) for f in range(1, front.max() + 1)],
            "front1": [{"team": names[i], "crowding": (None if np.isinf(c) else round(float(c), 3)),
                        "aggregate_rank": int(1 + np.sum(agg > agg[i])),
                        "wins_some_weighting": int(i) in ww} for i, c in zip(f1, cd)],
            "weighted_winners": [names[i] for i in ww],
            "most_dominated": sorted(({"team": names[i], "dominated_by": int(D[:, i].sum())}
                                      for i in range(len(names))), key=lambda d: -d["dominated_by"])[:3],
            "aggregate_winner": names[int(np.argmax(agg))]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
