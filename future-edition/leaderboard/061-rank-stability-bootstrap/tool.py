#!/usr/bin/env python3
"""Toolkit 061: how stable is each leaderboard rank under score noise?

Two bootstraps on a synthetic board (invented teams):
  * parametric: redraw every per-metric value as obs + N(0, sigma_metric);
  * metric bootstrap: resample the metric columns with replacement, which asks
    "would the order survive a slightly different metric set?".
Both give per-team rank intervals, P(rank 1) and P(top k).
"""
import argparse
import json

import numpy as np

WORDS = ("Aster", "Birch", "Cedar", "Dahlia", "Elm", "Fern", "Ginkgo", "Hazel",
         "Iris", "Juniper", "Kelp", "Larch", "Maple", "Nettle", "Olive", "Poppy",
         "Quince", "Rowan", "Sorrel", "Tansy", "Umber", "Vetch", "Willow", "Yarrow")
METRICS = ("de", "dir", "mmd", "vario", "d2", "dice", "nbhd")


def make_board(seed, n_teams=14, sigma=1.0):
    """True per-metric skill T and observed values obs = T + noise (4 decimals)."""
    rng = np.random.default_rng(seed)
    level = rng.normal(70.0, 4.0, n_teams)
    true = level[:, None] + rng.normal(0.0, 4.0, (n_teams, len(METRICS)))
    obs = np.round(true + rng.normal(0.0, sigma, true.shape), 4)
    names = [WORDS[i % len(WORDS)] for i in range(n_teams)]
    return names, true, obs


def ranks_desc(scores):
    """Rank 1 = highest. Works on 1-D or 2-D (rows = draws). Ties broken by index."""
    s = np.atleast_2d(scores)
    order = np.argsort(-s, axis=1, kind="stable")
    r = np.empty_like(order)
    rows = np.arange(s.shape[0])[:, None]
    r[rows, order] = np.arange(1, s.shape[1] + 1)[None, :]
    return r if scores.ndim == 2 else r[0]


def parametric_draws(obs, sigma, n_boot, rng):
    """(n_boot, n_teams) aggregate scores with every metric redrawn around obs."""
    noise = rng.normal(0.0, 1.0, (n_boot,) + obs.shape) * np.asarray(sigma)
    return (obs[None] + noise).mean(axis=2)


def metric_bootstrap_draws(obs, n_boot, rng):
    """(n_boot, n_teams) aggregate scores over metric columns drawn with replacement."""
    cols = rng.integers(0, obs.shape[1], (n_boot, obs.shape[1]))
    return obs[:, cols].mean(axis=2).T


def rank_summary(draws, top_k=3, level=0.95):
    """Rank interval (percentile), P(rank 1), P(rank <= top_k) per team."""
    r = ranks_desc(draws)
    a = (1.0 - level) / 2.0
    lo = np.quantile(r, a, axis=0, method="lower")
    hi = np.quantile(r, 1.0 - a, axis=0, method="higher")
    return {"lo": lo.astype(int), "hi": hi.astype(int),
            "p_top1": (r == 1).mean(axis=0), "p_topk": (r <= top_k).mean(axis=0)}


def run(seed=7, n_teams=14, sigma=1.0, n_boot=2000, top_k=3):
    rng = np.random.default_rng(seed + 1000)
    names, true, obs = make_board(seed, n_teams, sigma)
    score = obs.mean(axis=1)
    rank = ranks_desc(score)
    true_rank = ranks_desc(true.mean(axis=1))
    par = rank_summary(parametric_draws(obs, sigma, n_boot, rng), top_k)
    met = rank_summary(metric_bootstrap_draws(obs, n_boot, rng), top_k)
    order = np.argsort(rank)
    teams = []
    for i in order:
        teams.append({"team": names[i], "score": round(float(score[i]), 4), "rank": int(rank[i]),
                      "true_rank": int(true_rank[i]),
                      "noise_rank_ci": [int(par["lo"][i]), int(par["hi"][i])],
                      "p_rank1_noise": round(float(par["p_top1"][i]), 3),
                      "p_top%d_noise" % top_k: round(float(par["p_topk"][i]), 3),
                      "metric_set_rank_ci": [int(met["lo"][i]), int(met["hi"][i])]})
    cover = float(np.mean((true_rank >= par["lo"]) & (true_rank <= par["hi"])))
    return {"seed": seed, "n_teams": n_teams, "sigma_per_metric": sigma, "n_boot": n_boot,
            "teams": teams,
            "mean_noise_ci_width": round(float(np.mean(par["hi"] - par["lo"])), 3),
            "mean_metric_set_ci_width": round(float(np.mean(met["hi"] - met["lo"])), 3),
            "true_rank_coverage_noise_ci": round(cover, 3),
            "leader_p_rank1_noise": round(float(par["p_top1"][order[0]]), 3)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--teams", type=int, default=14)
    ap.add_argument("--sigma", type=float, default=1.0)
    ap.add_argument("--boot", type=int, default=2000)
    a = ap.parse_args()
    print(json.dumps(run(a.seed, a.teams, a.sigma, a.boot), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
