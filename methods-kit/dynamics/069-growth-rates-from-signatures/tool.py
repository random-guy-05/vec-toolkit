#!/usr/bin/env python3
"""Methods Kit 069: proliferation and death rates from gene signatures, as growth terms.

Cell populations grow and shrink between time points, and a transport or
population model needs a per-cell growth rate. A common estimate scores each
cell on a proliferation signature and an apoptosis signature, maps the scores
to a birth rate and a death rate with a bounded logistic curve, and takes
growth g = birth - death; a cell is then expected to leave exp(g dt)
descendants after dt. This item implements the signature score with
expression-matched control genes (so that a signature made of highly
expressed genes does not score high just for that reason), the logistic
rate map, and the growth multiplier, and tests them on synthetic counts with
planted proliferating and dying cells.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def log_normalise(counts, target=1e4):
    size = counts.sum(1, keepdims=True)
    return np.log1p(counts / size * target)


def module_score(X, sig, rng, n_bins=25, n_ctrl=50):
    """Signature score with expression-matched controls (the scheme of Tirosh et al. 2016, also behind
    Seurat's AddModuleScore and scanpy's score_genes). Genes are binned by mean expression; for every
    signature gene g, up to n_ctrl control genes are drawn from g's bin (excluding the signature), and
    score = mean over g of [x_g - mean(x over g's controls)].
    Keeping one control set per signature gene (rather than pooling the union of controls) keeps the bins
    weighted as in the signature, which matters when the signature crowds into a few bins of a small panel."""
    sig = np.asarray(sig)
    mean = X.mean(0)
    edges = np.quantile(mean, np.linspace(0, 1, n_bins + 1))
    edges[-1] += 1e-9
    gbin = np.clip(np.searchsorted(edges, mean, side="right") - 1, 0, n_bins - 1)
    pool_mask = np.ones(X.shape[1], bool)
    pool_mask[sig] = False
    diffs = []
    for g in sig:
        cand = np.flatnonzero(pool_mask & (gbin == gbin[g]))
        if len(cand) == 0:
            cand = np.flatnonzero(pool_mask)
        ctrl = rng.choice(cand, size=min(n_ctrl, len(cand)), replace=False)
        diffs.append(X[:, g] - X[:, ctrl].mean(1))
    return np.mean(diffs, axis=0)


def robust_z(score):
    med = np.median(score)
    mad = np.median(np.abs(score - med)) * 1.4826
    return (score - med) / max(mad, 1e-12)


def logistic(x):
    return 1.0 / (1.0 + np.exp(-x))


def rates_from_scores(prolif, apop, birth_range=(0.1, 1.5), death_range=(0.1, 1.5),
                      prolif_centre=1.0, apop_centre=2.0, slope=1.5):
    """Bounded rates (per unit time): birth = b0 + (b1 - b0) logistic(slope (z_p - c_p)),
    death = d0 + (d1 - d0) logistic(slope (z_a - c_a)); z are robust z-scores of the signature scores.
    Returns birth, death and net growth g = birth - death."""
    zp, za = robust_z(prolif), robust_z(apop)
    b = birth_range[0] + (birth_range[1] - birth_range[0]) * logistic(slope * (zp - prolif_centre))
    d = death_range[0] + (death_range[1] - death_range[0]) * logistic(slope * (za - apop_centre))
    return b, d, b - d


def expected_descendants(g, dt):
    """Expected number of descendants of one cell after dt under net growth rate g (exponential growth)."""
    return np.exp(np.asarray(g) * dt)


def rank_average(x):
    """Ranks 1..n with ties given their average rank."""
    x = np.asarray(x, float)
    order = np.argsort(x, kind="mergesort")
    r = np.empty(len(x))
    r[order] = np.arange(1, len(x) + 1)
    _, inv, cnt = np.unique(x, return_inverse=True, return_counts=True)
    sums = np.bincount(inv, weights=r)
    return sums[inv] / cnt[inv]


def auc(score, positive):
    """Mann-Whitney AUC of score for the boolean labels `positive` (ties count one half)."""
    positive = np.asarray(positive, bool)
    r = rank_average(score)
    n1, n0 = positive.sum(), (~positive).sum()
    return float((r[positive].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def simulate_counts(n_cells, n_genes, rng, frac_prolif=0.4, frac_apop=0.12, n_sig=30, fold_p=1.3, fold_a=1.4):
    """Poisson counts. Gene means span 0.05..30 (log-uniform). Signature genes are drawn from the
    highly expressed half, which is what makes an uncorrected score biased. Proliferating cells up-regulate
    the proliferation signature fold_p-fold, apoptotic cells the apoptosis signature fold_a-fold. Library size varies.
    Returns counts, state (0 quiescent, 1 proliferating, 2 apoptotic), signatures."""
    mu = np.exp(rng.uniform(np.log(0.05), np.log(30), n_genes))
    order = np.argsort(mu)
    high = order[n_genes // 2:]
    pick = rng.choice(high, 2 * n_sig, replace=False)
    sig_p, sig_a = pick[:n_sig], pick[n_sig:]
    state = np.zeros(n_cells, int)
    u = rng.random(n_cells)
    state[u < frac_prolif] = 1
    state[u > 1 - frac_apop] = 2
    f = np.ones((n_cells, n_genes))
    f[np.ix_(state == 1, sig_p)] = fold_p
    f[np.ix_(state == 2, sig_a)] = fold_a
    size = np.exp(rng.normal(0, 0.3, n_cells))
    return rng.poisson(mu[None, :] * f * size[:, None]), state, sig_p, sig_a


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    counts, state, sig_p, sig_a = simulate_counts(1500, 600, rng)
    X = log_normalise(counts)
    sp = module_score(X, sig_p, rng)
    sa = module_score(X, sig_a, rng)
    b, d, g = rates_from_scores(sp, sa)
    # a null signature of highly expressed genes with no biology behind it
    null = rng.choice(np.argsort(X.mean(0))[-250:], 30, replace=False)
    raw_null = X[:, null].mean(1) - X.mean()
    ctrl_null = module_score(X, null, rng)
    dt = 1.0
    out = {"item": "069-growth-rates-from-signatures", "seed": seed, "n_cells": 1500, "n_genes": 600,
           "auc_proliferation_score_vs_proliferating": _r(auc(sp, state == 1)),
           "auc_apoptosis_score_vs_apoptotic": _r(auc(sa, state == 2)),
           "null_signature_of_highly_expressed_genes": {
               "mean_raw_minus_global_mean": _r(raw_null.mean()), "mean_control_subtracted": _r(ctrl_null.mean())},
           "mean_net_growth_by_state": {n: _r(g[state == i].mean()) for i, n in enumerate(("quiescent", "proliferating", "apoptotic"))},
           "mean_expected_descendants_dt_1": {n: _r(expected_descendants(g[state == i], dt).mean()) for i, n in enumerate(("quiescent", "proliferating", "apoptotic"))},
           "rate_bounds_respected": bool(b.min() >= 0.1 - 1e-12 and b.max() <= 1.5 + 1e-12 and d.min() >= 0.1 - 1e-12 and d.max() <= 1.5 + 1e-12)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
