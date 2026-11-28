#!/usr/bin/env python3
"""Methods Kit 056: differential abundance on kNN neighbourhoods.

When two conditions (wild type and mutant, two stages, treated and control) are profiled
with several replicate samples each, a common question is which cell states become more or
less frequent. Testing whole clusters misses changes that affect only part of a cluster.
Milo (Dann et al., Nature Biotechnology 2022) instead tests many small, overlapping kNN
neighbourhoods: sample index cells, count the cells from each sample in each index cell's
neighbourhood, test each neighbourhood across replicates, and control the false discovery
rate with a weighted ("spatial") Benjamini-Hochberg that accounts for the overlap.

This is a minimal NumPy version: refined index sampling, a per-neighbourhood two-sample
t-test on log proportions (Milo uses an edgeR negative-binomial GLM), and the spatial FDR of
Lun, Richard & Marioni (Nature Methods 2017). All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


# ---------------------------------------------------------------- kNN graph and neighbourhoods
def sqdist(A, B):
    """Squared Euclidean distances between the rows of A and the rows of B."""
    d = (A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2.0 * A @ B.T
    return np.maximum(d, 0.0)


def knn(X, k):
    """Indices (n, k) and distances (n, k) of the k nearest other cells, nearest first."""
    d = sqdist(X, X)
    np.fill_diagonal(d, np.inf)
    idx = np.argsort(d, axis=1, kind="stable")[:, :k]
    return idx, np.sqrt(np.take_along_axis(d, idx, 1))


def refined_index_cells(X, nn, prop, rng):
    """Milo-style refined sampling: draw a random `prop` of cells, then replace each by the cell
    of its neighbourhood closest to the neighbourhood's median position. Returns unique indices."""
    n = len(X)
    start = rng.choice(n, max(1, int(round(prop * n))), replace=False)
    out = []
    for i in start:
        members = np.r_[i, nn[i]]
        med = np.median(X[members], axis=0)
        out.append(members[np.argmin(((X[members] - med) ** 2).sum(1))])
    return np.unique(out)


def neighbourhood_counts(nn, index_cells, sample_of_cell, n_samples):
    """Count matrix (n_nhoods, n_samples): cells of each sample in each neighbourhood
    (a neighbourhood = the index cell plus its k nearest neighbours)."""
    C = np.zeros((len(index_cells), n_samples), np.int64)
    for r, i in enumerate(index_cells):
        np.add.at(C[r], sample_of_cell[np.r_[i, nn[i]]], 1)
    return C


# ---------------------------------------------------------------- per-neighbourhood test
def _betacf(a, b, x, max_iter=300, eps=1e-15):
    """Continued fraction for the regularised incomplete beta (modified Lentz)."""
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a, b, x):
    """Regularised incomplete beta function I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    if x < (a + 1.0) / (a + b + 2.0):
        return math.exp(lbt) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lbt) * _betacf(b, a, 1.0 - x) / b


def t_two_sided_p(t, df):
    """Two-sided p-value of Student's t: P(|T| >= |t|) = I_{df/(df+t^2)}(df/2, 1/2)."""
    return betainc(df / 2.0, 0.5, df / (df + t * t))


def da_test(C, totals, condition, pseudo=0.5):
    """Per neighbourhood: y_s = log((count_s + pseudo) / total_s) for each sample, then a pooled
    two-sample t-test between conditions (1 vs 0). Returns (logFC, t, p) arrays."""
    Y = np.log((C + pseudo) / totals[None, :])
    a, b = Y[:, condition == 1], Y[:, condition == 0]
    na, nb = a.shape[1], b.shape[1]
    df = na + nb - 2
    sp2 = ((na - 1) * a.var(1, ddof=1) + (nb - 1) * b.var(1, ddof=1)) / df
    diff = a.mean(1) - b.mean(1)
    t = diff / np.sqrt(np.maximum(sp2, 1e-12) * (1.0 / na + 1.0 / nb))
    p = np.array([t_two_sided_p(v, df) for v in t])
    return diff, t, p


def weighted_bh(p, w):
    """Weighted Benjamini-Hochberg (spatial FDR): adj_(i) = min_{j>=i} sum(w) p_(j) / cumsum(w)_(j).
    With equal weights this is the ordinary BH adjustment."""
    p, w = np.asarray(p, float), np.asarray(w, float)
    o = np.argsort(p, kind="stable")
    adj_sorted = w.sum() * p[o] / np.cumsum(w[o])
    adj_sorted = np.minimum.accumulate(adj_sorted[::-1])[::-1]
    out = np.empty_like(p)
    out[o] = np.minimum(adj_sorted, 1.0)
    return out


def milo_like(X, sample_of_cell, condition_of_sample, k=20, prop=0.1, rng=None):
    """Full pipeline. Returns dict with index cells, counts, logFC, p, spatial FDR."""
    rng = np.random.default_rng(0) if rng is None else rng
    nn, dist = knn(X, k)
    index = refined_index_cells(X, nn, prop, rng)
    n_samples = len(condition_of_sample)
    C = neighbourhood_counts(nn, index, sample_of_cell, n_samples)
    totals = np.bincount(sample_of_cell, minlength=n_samples).astype(float)
    lfc, t, p = da_test(C, totals, condition_of_sample)
    w = 1.0 / dist[index, -1]                 # weight = 1 / distance to the k-th neighbour
    return {"index": index, "counts": C, "logFC": lfc, "t": t, "p": p, "fdr": weighted_bh(p, w),
            "nn": nn}


# ---------------------------------------------------------------- synthetic experiment
def simulate(rng, n_per_sample=250, n_rep=4, effect=2.0, sample_sd=0.15):
    """2-D embedding with three cell states (one elongated), 2 x n_rep samples.
    In condition 1 the cells in one end of the elongated state (x > 2) are `effect` times
    more frequent. Every sample also gets random log-normal composition noise (sd `sample_sd`)
    per state, so replicates differ as real samples do.
    Returns (X, sample_of_cell, condition_of_sample, state_of_cell, in_da_region)."""
    centres = np.array([[0.0, 0.0], [0.0, 6.0], [6.0, 3.0]])
    X, samp, state = [], [], []
    cond = np.repeat([0, 1], n_rep)
    for s in range(2 * n_rep):
        base = np.array([1.0, 1.0, 1.0]) * np.exp(rng.normal(0, sample_sd, 3))
        # draw candidate cells from each state, then thin to the sample's composition
        pts, st, wts = [], [], []
        for j, c in enumerate(centres):
            m = 3 * n_per_sample
            if j == 0:      # elongated state along x from -3.5 to +3.5
                p = np.c_[rng.uniform(-3.5, 3.5, m), rng.normal(0, 0.6, m)] + c
            else:
                p = c + rng.normal(0, 0.8, (m, 2))
            wgt = np.full(m, base[j])
            if j == 0 and cond[s] == 1:
                wgt = np.where(p[:, 0] > 2.0, wgt * effect, wgt)
            pts.append(p)
            st.append(np.full(m, j))
            wts.append(wgt)
        w0 = np.concatenate(wts)
        P, S = np.vstack(pts), np.concatenate(st)
        pick = rng.choice(len(P), n_per_sample, replace=False, p=w0 / w0.sum())
        X.append(P[pick])
        state.append(S[pick])
        samp.append(np.full(n_per_sample, s))
    X, samp, state = np.vstack(X), np.concatenate(samp), np.concatenate(state)
    region = (state == 0) & (X[:, 0] > 2.0)
    return X, samp, cond, state, region


def evaluate(res, region, alpha=0.1):
    """Significant neighbourhoods at spatial FDR alpha; a neighbourhood is 'truly DA' if most
    of its cells lie in the planted region, 'truly null' if none do."""
    frac = np.array([region[np.r_[i, res["nn"][i]]].mean() for i in res["index"]])
    sig = res["fdr"] < alpha
    true_da, true_null = frac > 0.5, frac == 0.0
    return {"n_nhoods": int(len(sig)), "n_significant": int(sig.sum()),
            "significant_in_planted_region": int((sig & true_da).sum()),
            "significant_with_no_planted_cells": int((sig & true_null).sum()),
            "recall_of_planted_nhoods": _r(sig[true_da].mean() if true_da.any() else 0.0, 3)}


def cluster_level_test(sample_of_cell, state, condition):
    """The coarse alternative: the same t-test on whole states. Returns {state: p}."""
    n_s = len(condition)
    C = np.zeros((state.max() + 1, n_s), np.int64)
    np.add.at(C, (state, sample_of_cell), 1)
    totals = np.bincount(sample_of_cell, minlength=n_s).astype(float)
    lfc, _, p = da_test(C, totals, condition)
    return {"state_%d" % j: {"logFC": _r(lfc[j], 3), "p": _r(p[j], 4)} for j in range(len(p))}


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, samp, cond, state, region = simulate(rng)
    res = milo_like(X, samp, cond, rng=np.random.default_rng(seed))
    planted = evaluate(res, region)
    in_region = np.array([region[np.r_[i, res["nn"][i]]].mean() > 0.5 for i in res["index"]])
    planted["median_logFC_in_region"] = _r(np.median(res["logFC"][in_region]), 3)
    planted["true_logFC_in_region"] = _r(math.log(2.0), 3)
    Xn, sn, cn, stn, rn = simulate(np.random.default_rng(seed + 1), effect=1.0)
    resn = milo_like(Xn, sn, cn, rng=np.random.default_rng(seed + 1))
    null = evaluate(resn, rn)
    unweighted = int((weighted_bh(res["p"], np.ones(len(res["p"]))) < 0.1).sum())
    return {"item": "056-differential-abundance-knn", "seed": seed,
            "cells": int(len(X)), "samples": "4 per condition", "k": 20,
            "planted_change": "2x more cells at one end (x > 2) of state 0 in condition 1",
            "neighbourhood_test_with_planted_change": planted,
            "significant_with_plain_BH_instead_of_spatial_FDR": unweighted,
            "whole_state_test_with_planted_change": cluster_level_test(samp, state, cond),
            "no_change_control": {"n_nhoods": null["n_nhoods"], "n_significant": null["n_significant"]}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
