#!/usr/bin/env python3
"""Methods Kit 008: calling cells versus empty droplets.

Most barcodes in a droplet experiment hold no cell, only ambient RNA. Two ways
to separate them:
  * knee point on the rank/total plot: keep barcodes above the bend. Fast, but a
    cell with little RNA sits below the bend and is lost, and a droplet with a lot
    of ambient RNA can sit above it.
  * a profile test: compare each barcode's counts with the ambient profile under a
    Dirichlet-multinomial model and test with a Monte Carlo p-value. A small cell
    has the wrong profile for an empty droplet even when its total is low.
This item implements both, with Benjamini-Hochberg control, on a simulation with
ordinary cells, small cells and RNA-rich empty droplets.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np

_LGAMMA = np.vectorize(math.lgamma)


def _r(x, d=4):
    return float(round(float(x), d))


def knee_point(totals, window=None, min_total=30):
    """Total-count threshold at the steepest drop of the log-log rank plot.

    Barcodes are sorted by total; the slope of log10 total against log10 rank is
    measured over a window of `window` ranks (default max(10, n // 100)) among barcodes with total >= min_total. The knee is
    the steepest window, and the threshold is the geometric mean of the totals at its
    two ends. Barcodes with total >= threshold are called cells. (A chord-distance
    "elbow" is the usual alternative; with a plateau of cells it tends to land inside
    the plateau, which is why the steepest drop is used here.)
    """
    totals = np.asarray(totals, float)
    t = np.sort(totals[totals >= min_total])[::-1]       # integer-valued tails are too coarse for slopes
    n = len(t)
    w = int(window or max(10, n // 100))
    x = np.log10(np.arange(1, n + 1))
    y = np.log10(t)
    slope = (y[w:] - y[:-w]) / (x[w:] - x[:-w])
    k = int(np.argmin(slope))
    return float(np.sqrt(t[k] * t[k + w]))


def ambient_from_low_barcodes(X, max_total, pseudo=0.5):
    """Ambient profile from barcodes with total <= max_total (smoothed so no gene has probability 0)."""
    low = X.sum(1) <= max_total
    s = X[low].sum(0) + pseudo
    return s / s.sum(), int(low.sum())


def dm_loglik(X, alpha_p):
    """Dirichlet-multinomial log-likelihood of each row of X (without the multinomial coefficient)."""
    a0 = alpha_p.sum()
    n = X.sum(1)
    return (math.lgamma(a0) - _LGAMMA(n + a0)
            + (_LGAMMA(X + alpha_p[None, :]) - _LGAMMA(alpha_p)[None, :]).sum(1))


def fit_concentration(X_amb, p, grid=(10, 20, 50, 100, 200, 500, 1000, 5000, 20000), max_rows=200, seed=0):
    """Maximum-likelihood Dirichlet concentration alpha for the ambient droplets (grid search)."""
    rng = np.random.default_rng(seed)
    X_amb = X_amb[X_amb.sum(1) > 0]
    if len(X_amb) > max_rows:
        X_amb = X_amb[rng.choice(len(X_amb), max_rows, replace=False)]
    ll = [dm_loglik(X_amb, a * p).sum() for a in grid]
    return float(grid[int(np.argmax(ll))])


def multinomial_loglik(X, p):
    return X @ np.log(p)


def empty_drops_pvalues(X, p, alpha, n_sim=399, seed=0):
    """Monte Carlo p-values that each row of X is an ambient droplet.

    Statistic: multinomial log-likelihood under the ambient profile p (low = unlike ambient).
    Null: for each barcode draw q ~ Dirichlet(alpha p), then counts ~ Multinomial(n, q) with
    the barcode's own total n. p = (1 + #{null stat <= observed}) / (n_sim + 1).
    """
    rng = np.random.default_rng(seed)
    obs = multinomial_loglik(X, p)
    logp = np.log(p)
    pv = np.empty(len(X))
    for i, row in enumerate(X):
        n = int(row.sum())
        q = rng.dirichlet(alpha * p, size=n_sim)
        sims = np.array([rng.multinomial(n, qq) for qq in q]) @ logp
        pv[i] = (1 + np.sum(sims <= obs[i] + 1e-9)) / (n_sim + 1)
    return pv


def benjamini_hochberg(p):
    """BH-adjusted p-values (monotone step-up)."""
    p = np.asarray(p, float)
    n = len(p)
    o = np.argsort(p)
    adj = p[o] * n / (np.arange(n) + 1)
    adj = np.minimum.accumulate(adj[::-1])[::-1]
    out = np.empty(n)
    out[o] = np.minimum(adj, 1.0)
    return out


def call_cells(X, ambient_max=25, test_min=40, fdr=0.05, n_sim=399, seed=0):
    """Knee-point cells are kept; barcodes in [test_min, knee) are tested against the ambient profile."""
    tot = X.sum(1)
    knee = knee_point(tot)
    p, n_amb = ambient_from_low_barcodes(X, ambient_max)
    alpha = fit_concentration(X[tot <= ambient_max], p, seed=seed)
    cand = np.nonzero((tot >= test_min) & (tot < knee))[0]
    pv = empty_drops_pvalues(X[cand], p, alpha, n_sim, seed)
    q = benjamini_hochberg(pv)
    called = np.zeros(len(X), bool)
    called[tot >= knee] = True
    called[cand[q <= fdr]] = True
    return {"called": called, "knee": knee, "alpha": alpha, "candidates": cand, "p": pv, "q": q, "ambient_profile": p}


def simulate(seed, n_empty=2500, n_big=250, n_small=60, n_genes=300):
    """Empty droplets (some RNA-rich), ordinary cells, and small cells of a distinct type.

    Returns counts, kind (0 empty, 1 cell, 2 small cell).
    """
    rng = np.random.default_rng(seed)
    base = np.exp(rng.normal(0, 1.0, n_genes))
    gl = rng.permutation(n_genes)
    pa, pb = base.copy(), base.copy()
    pa[gl[:40]] *= 25.0                                # type A (common, large cells)
    pb[gl[40:80]] *= 25.0                              # type B (rare, small cells)
    pa, pb = pa / pa.sum(), pb / pb.sum()
    soup = 0.9 * pa + 0.1 * pb                         # ambient RNA comes mostly from the common type
    rows, kind = [], []
    for _ in range(n_empty):
        n = max(int(np.exp(rng.normal(np.log(15), 0.8))), 1)
        rows.append(rng.multinomial(n, rng.dirichlet(300.0 * soup)))
        kind.append(0)
    for _ in range(n_big):
        n = int(np.exp(rng.normal(np.log(3000), 0.3)))
        rows.append(rng.multinomial(n, 0.9 * pa + 0.1 * soup))
        kind.append(1)
    for _ in range(n_small):
        n = int(np.exp(rng.normal(np.log(150), 0.25)))
        rows.append(rng.multinomial(n, 0.9 * pb + 0.1 * soup))
        kind.append(2)
    return np.array(rows, float), np.array(kind)


def run_demo(seed=7):
    X, kind = simulate(seed)
    tot = X.sum(1)
    knee = knee_point(tot)
    by_knee = tot >= knee
    res = call_cells(X, seed=seed)
    called = res["called"]
    def rep(c):
        return {"cells_recovered": _r(c[kind == 1].mean(), 3), "small_cells_recovered": _r(c[kind == 2].mean(), 3),
                "empty_droplets_called": int(c[kind == 0].sum()), "false_discovery_proportion": _r(
                    (c & (kind == 0)).sum() / max(c.sum(), 1), 4)}
    rich_empty = (kind == 0) & (tot >= 40)
    return {"item": "008-calling-cells-vs-empty-droplets", "seed": seed,
            "n_barcodes": int(len(X)), "n_cells": int((kind == 1).sum()), "n_small_cells": int((kind == 2).sum()),
            "knee_total_count": _r(knee, 1),
            "barcodes_tested_below_knee": int(len(res["candidates"])),
            "empty_droplets_with_total_ge_40": int(rich_empty.sum()),
            "fitted_dirichlet_concentration": res["alpha"],
            "knee_only": rep(by_knee), "knee_plus_profile_test": rep(called)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
