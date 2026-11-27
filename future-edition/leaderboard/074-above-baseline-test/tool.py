#!/usr/bin/env python3
"""Toolkit 074: which teams are really above the baseline row?

Organisers usually post a baseline (e.g. "copy the nearest training stage"). Rescoring that
file r times with different scorer seeds gives replicates b_1..b_r, hence a baseline mean
and the scorer noise. A team's displayed score is its best of k submissions. Three tests
of H0 "team = baseline quality":
  naive    p = 1 - Phi(z),           z = (best - mean(b)) / sd(b)   (ignores selection)
  plug-in  p = 1 - Phi(z)^k                                          (ignores that sd(b) is estimated)
  pivot    T = (best - mean(b)) / sd(b) has a null law that depends only on (k, r) because
           it is location-scale invariant, so p = P(T_sim >= T_obs) from simulated N(0,1)
           data is exact up to Monte Carlo error.
Holm's step-down then controls the family-wise error over all teams. Synthetic teams.
"""
import argparse
import json
import math

import numpy as np

WORDS = ("Aster", "Birch", "Cedar", "Dahlia", "Elm", "Fern", "Ginkgo", "Hazel", "Iris",
         "Juniper", "Kelp", "Larch", "Maple", "Nettle", "Olive", "Poppy", "Quince", "Rowan")


def norm_cdf(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def make_field(seed, n_teams=16, n_better=5, effect=4.0, sigma=1.0, base=60.0, n_rep=12):
    rng = np.random.default_rng(seed)
    reps = np.round(base + rng.normal(0, sigma, n_rep), 4)
    k = rng.integers(1, 40, n_teams)
    mu = np.full(n_teams, base)
    mu[:n_better] += rng.uniform(0.5, 1.5, n_better) * effect
    best = np.array([np.max(m + rng.normal(0, sigma, kk)) for m, kk in zip(mu, k)])
    return [WORDS[i] for i in range(n_teams)], reps, k, np.round(best, 4), mu > base


class PivotNull:
    """Cached sorted null samples of T = (max of k N(0,1) - mean(r reps)) / sd(r reps)."""

    def __init__(self, r, n_sim=20000, seed=0):
        self.r, self.n_sim, self.rng, self.cache = r, n_sim, np.random.default_rng(seed), {}

    def sample(self, k):
        if k not in self.cache:
            mx = self.rng.normal(size=(self.n_sim, k)).max(1)
            rep = self.rng.normal(size=(self.n_sim, self.r))
            self.cache[k] = np.sort((mx - rep.mean(1)) / rep.std(1, ddof=1))
        return self.cache[k]

    def p(self, t, k):
        s = self.sample(int(k))
        return (1 + len(s) - np.searchsorted(s, t, side="left")) / (len(s) + 1)


def pvalues(best, k, reps, null):
    b, s = float(np.mean(reps)), float(np.std(reps, ddof=1))
    z = (np.asarray(best) - b) / s
    naive = np.array([1 - norm_cdf(v) for v in z])
    plug = np.array([1 - norm_cdf(v) ** int(kk) for v, kk in zip(z, k)])
    piv = np.array([null.p(v, kk) for v, kk in zip(z, k)])
    return z, naive, plug, piv


def holm(p, alpha=0.05):
    """Boolean rejections under Holm's step-down."""
    p = np.asarray(p)
    order = np.argsort(p, kind="stable")
    rej = np.zeros(len(p), bool)
    for rank, i in enumerate(order):
        if p[i] <= alpha / (len(p) - rank):
            rej[i] = True
        else:
            break
    return rej


def familywise_error(null, alpha, n_sim, rng, n_teams=16, n_rep=12):
    """Share of global-null boards where Holm declares at least one team, per test."""
    hits = np.zeros(3)
    for _ in range(n_sim):
        r = 60 + rng.normal(0, 1, n_rep)
        kk = rng.integers(1, 40, n_teams)
        bb = np.array([np.max(60 + rng.normal(0, 1, x)) for x in kk])
        _, pn, pp, pv = pvalues(bb, kk, r, null)
        hits += [holm(pn, alpha).any(), holm(pp, alpha).any(), holm(pv, alpha).any()]
    return dict(zip(("naive", "plug_in", "pivot"), np.round(hits / n_sim, 3).tolist()))


def run(seed=7, alpha=0.05, n_sim=300):
    names, reps, k, best, truly = make_field(seed)
    null = PivotNull(len(reps), seed=seed + 2)
    z, naive, plug, piv = pvalues(best, k, reps, null)
    rej = holm(piv, alpha)
    fw = familywise_error(null, alpha, n_sim, np.random.default_rng(seed + 1))
    order = np.argsort(piv, kind="stable")
    return {"seed": seed, "baseline_mean": round(float(reps.mean()), 4),
            "scorer_sd_from_%d_replicates" % len(reps): round(float(reps.std(ddof=1)), 4), "alpha": alpha,
            "table": [{"team": names[i], "k": int(k[i]), "best": float(best[i]), "z": round(float(z[i]), 2),
                       "p_naive": float("%.3g" % naive[i]), "p_plug_in": float("%.3g" % plug[i]),
                       "p_pivot": float("%.3g" % piv[i]), "above_baseline_holm": bool(rej[i]),
                       "truly_above": bool(truly[i])} for i in order],
            "n_declared": {"naive": int(holm(naive, alpha).sum()), "plug_in": int(holm(plug, alpha).sum()),
                           "pivot": int(rej.sum())},
            "n_truly_above": int(truly.sum()),
            "familywise_error_global_null": fw, "fwe_n_sim": n_sim}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
