#!/usr/bin/env python3
"""Methods Kit 016: measuring batch mixing with a kBET-style test and the local inverse Simpson index.

After integration you want to know whether batches are mixed locally while cell types
stay apart. Two neighbourhood measures:
  * kBET: in the k nearest neighbours of a cell, are the batch counts consistent with the
    global batch frequencies? A chi-square test per sampled cell; report the rejection rate
    (about alpha when mixed, near 1 when batches are separate).
  * LISI: the inverse Simpson index of batch labels in a cell's neighbourhood, with Gaussian
    weights whose bandwidth gives a fixed perplexity. iLISI over batches ranges from 1 to the
    number of batches; cLISI over cell types should stay near 1.
Both are computed here from scratch, including the chi-square tail probability.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def gammaincc(a, x):
    """Regularised upper incomplete gamma Q(a, x), by series (x < a + 1) or continued fraction."""
    if x <= 0:
        return 1.0
    lg = math.lgamma(a)
    if x < a + 1.0:
        term = s = 1.0 / a
        ap = a
        for _ in range(1000):
            ap += 1.0
            term *= x / ap
            s += term
            if abs(term) < abs(s) * 1e-15:
                break
        return max(0.0, 1.0 - s * math.exp(-x + a * math.log(x) - lg))
    b, c, d = x + 1.0 - a, 1e300, 1.0 / (x + 1.0 - a)        # modified Lentz
    h = d
    for i in range(1, 1000):
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1.0 / d
        h *= d * c
        if abs(d * c - 1.0) < 1e-15:
            break
    return math.exp(-x + a * math.log(x) - lg) * h


def chi2_sf(x, df):
    """P(X >= x) for a chi-square variable with `df` degrees of freedom."""
    return gammaincc(df / 2.0, x / 2.0)


def knn_indices(Z, k):
    """k nearest neighbours of every cell (self excluded), sorted by distance; also returns squared distances."""
    sq = (Z * Z).sum(1)
    D = np.maximum(sq[:, None] + sq[None, :] - 2.0 * Z @ Z.T, 0.0)
    np.fill_diagonal(D, np.inf)
    nn = np.argpartition(D, k - 1, axis=1)[:, :k]
    dn = np.take_along_axis(D, nn, 1)
    o = np.argsort(dn, 1, kind="stable")
    return np.take_along_axis(nn, o, 1), np.take_along_axis(dn, o, 1)


def kbet(Z, batch, k=25, n_test=None, alpha=0.05, seed=0, nn=None):
    """kBET-style rejection rate.

    For each tested cell: o_b = number of its k neighbours in batch b, e_b = k * f_b with f_b the
    global batch frequency, statistic sum_b (o_b - e_b)^2 / e_b, df = B - 1. Returns
    (rejection_rate, p_values of the tested cells).
    """
    batch = np.asarray(batch)
    labs, code = np.unique(batch, return_inverse=True)
    B = len(labs)
    f = np.bincount(code, minlength=B) / len(code)
    if nn is None:
        nn, _ = knn_indices(Z, k)
    rng = np.random.default_rng(seed)
    cells = np.arange(len(Z)) if n_test is None else rng.choice(len(Z), min(n_test, len(Z)), replace=False)
    O = np.stack([(code[nn[cells, :k]] == b).sum(1) for b in range(B)], 1)
    E = k * f[None, :]
    stat = ((O - E) ** 2 / E).sum(1)
    p = np.array([chi2_sf(s, B - 1) for s in stat])
    return float((p < alpha).mean()), p


def _perplexity_weights(d2, perplexity, tol=1e-5, n_iter=60):
    """Gaussian weights exp(-beta d2) over one cell's neighbours, with beta set by bisection so that
    the entropy of the weights equals log(perplexity)."""
    target = math.log(perplexity)
    d = d2 - d2.min()
    lo, hi, beta = 0.0, np.inf, 1.0 / max(np.median(d), 1e-12)
    for _ in range(n_iter):
        w = np.exp(-beta * d)
        P = w / w.sum()
        H = -(P[P > 0] * np.log(P[P > 0])).sum()
        if abs(H - target) < tol:
            break
        if H > target:                      # too flat: sharpen
            lo = beta
            beta = beta * 2 if hi == np.inf else (beta + hi) / 2
        else:
            hi = beta
            beta = (beta + lo) / 2
    return P


def inverse_simpson(weights, labels, n_labels):
    """1 / sum_l (total weight of label l)^2 for weights summing to 1."""
    p = np.bincount(labels, weights=weights, minlength=n_labels)
    return float(1.0 / (p * p).sum())


def lisi(Z, labels, perplexity=30, k=None, nn=None, d2=None):
    """Local inverse Simpson index of `labels` for every cell (Korsunsky et al. 2019 style).

    Uses the k = 3 * perplexity nearest neighbours (self excluded) with perplexity-calibrated weights.
    """
    labs, code = np.unique(np.asarray(labels), return_inverse=True)
    k = k or int(3 * perplexity)
    if nn is None:
        nn, d2 = knn_indices(Z, k)
    out = np.empty(len(Z))
    for i in range(len(Z)):
        out[i] = inverse_simpson(_perplexity_weights(d2[i, :k], perplexity), code[nn[i, :k]], len(labs))
    return out


def simulate(seed, delta=0.0, n_per_batch=(500, 500), d=10, unique_type=False):
    """Two batches, three shared types; batch 2 is shifted by `delta` (in units of the within-type sd)
    along a random direction. With `unique_type`, batch 2 also has a fourth type of its own."""
    rng = np.random.default_rng(seed)
    centres = rng.normal(0, 4.0, (4, d))
    u = rng.normal(size=d)
    u /= np.linalg.norm(u)
    batch = np.repeat([0, 1], n_per_batch)
    t0 = rng.choice(3, n_per_batch[0], p=[0.4, 0.35, 0.25])
    t1 = rng.choice(4, n_per_batch[1], p=[0.3, 0.25, 0.2, 0.25]) if unique_type else rng.choice(3, n_per_batch[1], p=[0.4, 0.35, 0.25])
    typ = np.r_[t0, t1]
    Z = centres[typ] + rng.normal(0, 1.0, (len(typ), d)) + delta * (batch == 1)[:, None] * u[None, :]
    return Z, batch, typ


def run_demo(seed=7):
    out = {"item": "016-batch-mixing-kbet-and-lisi", "seed": seed, "cells": 1000, "k": 25, "perplexity": 30}
    sweep = {}
    for delta in (0.0, 0.5, 1.0, 2.0, 4.0):
        Z, batch, typ = simulate(seed, delta)
        nn, d2 = knn_indices(Z, 90)
        sweep[str(delta)] = {"kbet_rejection": _r(kbet(Z, batch, 25, nn=nn)[0], 3),
                             "mean_iLISI": _r(lisi(Z, batch, nn=nn, d2=d2).mean(), 3),
                             "mean_cLISI": _r(lisi(Z, typ, nn=nn, d2=d2).mean(), 3)}
    out["batch_shift_sweep"] = sweep
    rng = np.random.default_rng(seed)
    Z, batch, typ = simulate(seed, 0.0)
    nulls = [kbet(Z, rng.permutation(batch), 25)[0] for _ in range(5)]
    out["kbet_rejection_random_labels_mean_of_5"] = _r(np.mean(nulls), 3)
    Z, batch, typ = simulate(seed, 0.0, unique_type=True)
    nn, d2 = knn_indices(Z, 90)
    rej, p = kbet(Z, batch, 25, nn=nn)
    il = lisi(Z, batch, nn=nn, d2=d2)
    shared = typ < 3
    per_type = {}
    for t in range(4):
        m = typ == t
        rt = kbet(Z[m], batch[m], 25)[0] if len(np.unique(batch[m])) > 1 else 1.0
        per_type[str(t)] = rt
    out["no_batch_effect_but_type_3_only_in_batch_2"] = {
        "kbet_rejection_all_cells": _r(rej, 3),
        "kbet_rejection_shared_type_cells": _r((p[shared] < 0.05).mean(), 3),
        "mean_iLISI_shared_types": _r(il[shared].mean(), 3),
        "mean_iLISI_type_3": _r(il[~shared].mean(), 3),
        "kbet_rejection_run_within_each_shared_type": {t: _r(per_type[t], 3) for t in ("0", "1", "2")}}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
