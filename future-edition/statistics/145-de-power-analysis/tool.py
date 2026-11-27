"""Toolkit 145: power of a "MWU + BH + |mean log1p diff| >= 0.25" DE rule.

How many cells do you need before a real fold change is called? The answer
depends on cells per group, baseline expression and the effect, and for
lowly expressed genes the mean-difference threshold on log1p scale caps
power below 1 no matter how many cells you add.
"""
import argparse
import json
import math

import numpy as np


def rankdata(a):
    a = np.asarray(a, dtype=float).ravel()
    order = np.argsort(a, kind="mergesort")
    s = a[order]
    edges = np.flatnonzero(np.r_[True, s[1:] != s[:-1], True])
    starts, ends = edges[:-1], edges[1:]
    ranks = np.empty(a.size)
    ranks[order] = np.repeat((starts + ends - 1) / 2.0 + 1.0, ends - starts)
    return ranks, ends - starts


def mwu_p(x, y):
    n1, n2 = len(x), len(y)
    n = n1 + n2
    ranks, t = rankdata(np.concatenate([x, y]))
    u = ranks[:n1].sum() - n1 * (n1 + 1) / 2.0
    var = n1 * n2 / 12.0 * ((n + 1) - np.sum(t ** 3 - t) / (n * (n - 1)))
    if var <= 0:
        return 1.0
    d = abs(u - n1 * n2 / 2.0)
    return min(1.0, math.erfc(max(d - 0.5, 0.0) / math.sqrt(2.0 * var)))


def bh_adjust(p):
    p = np.asarray(p, dtype=float)
    m = p.size
    order = np.argsort(p, kind="mergesort")
    q = np.minimum.accumulate((p[order] * m / np.arange(1, m + 1))[::-1])[::-1]
    out = np.empty(m)
    out[order] = np.minimum(q, 1.0)
    return out


def simulate_expression(rng, n, mu, log2fc=0.0, dispersion=0.5, genes=1):
    """Gamma-Poisson counts with a lognormal size factor, returned as log1p(count / size).

    Shape (n, genes). Mean count = size * mu * 2**log2fc; Var = m + dispersion m^2.
    """
    size = np.exp(rng.normal(0, 0.3, (n, 1)))
    mean = size * mu * 2.0 ** log2fc
    lam = rng.gamma(1.0 / dispersion, dispersion * mean, (n, genes))
    return np.log1p(rng.poisson(lam) / size)


def expected_delta(mu, log2fc, dispersion=0.5, n_mc=200000, seed=0):
    """Population mean difference on the log1p scale (Monte Carlo)."""
    rng = np.random.default_rng(seed)
    a = simulate_expression(rng, n_mc, mu, 0.0, dispersion).mean()
    b = simulate_expression(rng, n_mc, mu, log2fc, dispersion).mean()
    return float(b - a)


def de_power(rng, n_cells, mu, log2fc, dispersion=0.5, n_null=48, n_de=12, reps=10,
             alpha=0.05, min_delta=0.25):
    """Fraction of DE genes called and fraction of null genes called, BH over the panel."""
    hit, false = 0, 0
    for _ in range(reps):
        x = simulate_expression(rng, n_cells, mu, 0.0, dispersion, n_null + n_de)
        y = np.hstack([simulate_expression(rng, n_cells, mu, 0.0, dispersion, n_null),
                       simulate_expression(rng, n_cells, mu, log2fc, dispersion, n_de)])
        p = np.array([mwu_p(y[:, g], x[:, g]) for g in range(x.shape[1])])
        called = (bh_adjust(p) < alpha) & (np.abs(y.mean(0) - x.mean(0)) >= min_delta)
        hit += called[n_null:].sum()
        false += called[:n_null].sum()
    return {"power": hit / (reps * n_de), "null_call_rate": false / (reps * n_null)}


SETTINGS = [
    {"name": "mid_expr_lfc1", "mu": 5.0, "log2fc": 1.0},
    {"name": "mid_expr_lfc0.5", "mu": 5.0, "log2fc": 0.5},
    {"name": "low_expr_lfc1", "mu": 0.2, "log2fc": 1.0},
]


def demo(seed=7, grid=(25, 50, 100, 200, 400)):
    rng = np.random.default_rng(seed)
    out = {"rule": "BH(MWU) q < 0.05 AND |mean log1p diff| >= 0.25",
           "panel": "48 null + 12 DE genes per replicate, 10 replicates per cell",
           "cells_per_group": list(grid), "settings": {}}
    for s in SETTINGS:
        rows = [de_power(rng, n, s["mu"], s["log2fc"]) for n in grid]
        out["settings"][s["name"]] = {
            "mean_count": s["mu"], "log2fc": s["log2fc"],
            "expected_delta_log1p": round(expected_delta(s["mu"], s["log2fc"]), 4),
            "power": [round(r["power"], 4) for r in rows],
            "null_call_rate": [round(r["null_call_rate"], 4) for r in rows],
        }
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
