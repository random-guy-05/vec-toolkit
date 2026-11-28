#!/usr/bin/env python3
"""Methods Kit 012: binomial thinning to equal depth versus normalising for depth.

Dividing counts by a size factor and taking log1p puts cells on the same scale on
average, but not in distribution: a gene with the same true level has more zeros in a
shallow cell, and E[log1p(x * scale / depth)] depends on depth (Jensen's inequality).
Groups sequenced to different depths therefore show differences for genes that have none.

Binomial thinning keeps each read independently with probability p_c = target / total_c.
A Poisson(m) count thinned with p is exactly Poisson(p m), and a negative binomial keeps
its shape parameter, so after thinning every cell has the count distribution of a cell
sequenced to the target depth. The price is the discarded reads.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np

_LGAMMA = np.vectorize(math.lgamma)


def _r(x, d=4):
    return float(round(float(x), d))


def binomial_thin(X, target, rng):
    """Keep each read with probability target / total per cell (expected total = target).

    X: (cells, genes) integer counts. Cells whose total is below `target` cannot be thinned
    up; they are returned unchanged and marked False in the returned mask.
    """
    X = np.asarray(X)
    tot = X.sum(1)
    p = np.minimum(1.0, target / np.maximum(tot, 1))
    out = rng.binomial(X.astype(np.int64), p[:, None])
    return out, tot >= target


def downsample_exact(X, target, rng):
    """Sample exactly `target` reads per cell without replacement (multivariate hypergeometric).

    Cells with fewer than `target` reads are returned unchanged and marked False in the mask.
    """
    X = np.asarray(X).astype(np.int64)
    out = X.copy()
    ok = X.sum(1) >= target
    for i in np.nonzero(ok)[0]:
        out[i] = rng.multivariate_hypergeometric(X[i], target)
    return out, ok


def log_normalise(X, scale=1e4):
    """log1p(x / total * scale): library-size normalisation followed by log1p."""
    tot = X.sum(1, keepdims=True)
    return np.log1p(X / np.maximum(tot, 1) * scale)


def count_pmf(k, mean, theta=None):
    """Poisson (theta None) or negative-binomial (variance mean + mean^2 / theta) pmf at k."""
    k = np.asarray(k, float)
    if theta is None:
        return np.exp(k * np.log(mean) - mean - _LGAMMA(k + 1))
    return np.exp(_LGAMMA(k + theta) - _LGAMMA(theta) - _LGAMMA(k + 1)
                  + theta * np.log(theta / (theta + mean)) + k * np.log(mean / (theta + mean)))


def expected_log_norm(level, depth, scale=1e4, theta=None):
    """Exact E[log1p(x * scale / depth)] for x with mean level * depth / scale.

    `level` is the normalised expression (counts per `scale`), identical across depths, so
    any dependence of the result on `depth` is pure depth bias.
    """
    m = level * depth / scale
    kmax = int(m + 30 * math.sqrt(m + 1) + 50) if theta is None else int(m + 60 * math.sqrt(m + m * m / theta + 1) + 50)
    k = np.arange(kmax + 1)
    pmf = count_pmf(k, m, theta)
    return float((pmf * np.log1p(k * scale / depth)).sum() / pmf.sum())


def welch_z(A, B):
    """Per-gene Welch statistic (mean A - mean B) / standard error."""
    va, vb = A.var(0, ddof=1) / len(A), B.var(0, ddof=1) / len(B)
    return (A.mean(0) - B.mean(0)) / np.sqrt(np.maximum(va + vb, 1e-12))


def simulate(seed, n_per_group=400, n_genes=1000, depth=(6000, 1500), n_de=50, fold=2.0, theta=20.0):
    """Two groups with the same biology except `n_de` genes `fold` up in group B.

    Group A is sequenced to about depth[0] reads per cell and group B to depth[1].
    Returns counts, group labels (0 = A), DE mask, gene fractions q (group A) and theta.
    """
    rng = np.random.default_rng(seed)
    q = np.exp(rng.normal(0, 1.5, n_genes))
    q /= q.sum()
    de = np.zeros(n_genes, bool)
    de[rng.choice(n_genes, n_de, replace=False)] = True
    qb = q * np.where(de, fold, 1.0)
    qb /= qb.sum()
    grp = np.r_[np.zeros(n_per_group, int), np.ones(n_per_group, int)]
    lib = np.array(depth, float)[grp] * np.exp(rng.normal(0, 0.2, len(grp)))
    mean = np.where(grp[:, None] == 0, q, qb) * lib[:, None]
    X = rng.poisson(rng.gamma(theta, mean / theta))                  # negative binomial
    return X, grp, de, q, theta


def compare(seed, z_cut=4.0):
    X, grp, de, q, theta = simulate(seed)
    rng = np.random.default_rng(seed + 1)
    target = int(X.sum(1).min())
    Xt, ok = binomial_thin(X, target, rng)
    out = {}
    for name, Y in (("log_normalise", log_normalise(X)), ("thin_to_min_depth_then_log1p", np.log1p(Xt))):
        z = welch_z(Y[grp == 0], Y[grp == 1])
        out[name] = {"null_genes_mean_z2": _r(np.mean(z[~de] ** 2), 2),
                     "false_calls_null_genes": int(np.sum(np.abs(z[~de]) > z_cut)),
                     "true_calls_planted_genes": int(np.sum(np.abs(z[de]) > z_cut)),
                     "false_calls_pointing_to_deep_group": int(np.sum(z[~de] > z_cut))}
    # closed-form depth bias of log normalisation for null genes, against what was observed
    dA, dB = np.median(X[grp == 0].sum(1)), np.median(X[grp == 1].sum(1))
    level = q * 1e4
    Y = log_normalise(X)
    obs = Y[grp == 0].mean(0) - Y[grp == 1].mean(0)
    pred = np.array([expected_log_norm(l, dA, theta=theta) - expected_log_norm(l, dB, theta=theta) for l in level])
    tert = np.quantile(level, [1 / 3, 2 / 3])
    bins = np.digitize(level, tert)
    out["depth_bias_null_genes"] = {
        "corr_observed_vs_closed_form": _r(np.corrcoef(obs[~de], pred[~de])[0, 1], 3),
        "mean_shift_observed_by_expression_tertile": [_r(obs[~de & (bins == b)].mean(), 3) for b in range(3)],
        "mean_shift_closed_form_by_expression_tertile": [_r(pred[~de & (bins == b)].mean(), 3) for b in range(3)]}
    out["thinning"] = {"target_reads": target, "median_reads_before": {"A": int(dA), "B": int(dB)},
                       "fraction_of_reads_kept": _r(Xt.sum() / X.sum(), 3), "cells_below_target": int((~ok).sum())}
    return out


def run_demo(seed=7):
    res = compare(seed)
    table = {}
    for level in (0.5, 5.0, 50.0):
        table["level_%g_per_10k" % level] = {"depth_1500": _r(expected_log_norm(level, 1500, theta=20.0), 4),
                                             "depth_6000": _r(expected_log_norm(level, 6000, theta=20.0), 4),
                                             "true_log1p_level": _r(math.log1p(level), 4)}
    return {"item": "012-binomial-thinning-vs-normalising", "seed": seed,
            "design": {"cells_per_group": 400, "genes": 1000, "planted_2fold_genes": 50,
                       "depth_A": 6000, "depth_B": 1500, "call_rule": "|Welch z| > 4"},
            "exact_mean_log_normalised_value": table, **res}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
