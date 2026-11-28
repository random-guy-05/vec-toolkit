#!/usr/bin/env python3
"""Methods Kit 189: how many shared genes do you need to integrate two platforms?

A reference atlas measured on one platform and a new dataset on another
often share only part of the gene panel. This item measures how well cell
types can be transferred as a function of the number m of shared genes: for
random shared panels of increasing size it standardises each gene within its
own platform (removing per-gene gain and offset), builds type centroids on
the reference and labels the new cells. It then fits a saturating curve to
accuracy versus m, reports the smallest panel reaching 95% of the plateau,
and compares random panels with panels chosen by between-type F statistic.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def make_platforms(rng, G=200, K=6, n=900, informative=0.3, effect=1.2, gain_sd=0.5, offset_sd=1.0):
    """Reference platform A and query platform B measure the same cell types.
    Only a fraction of genes differ between types. B has a per-gene gain and
    offset. Returns (XA, yA, XB, yB, info_mask)."""
    info = rng.random(G) < informative
    M = rng.normal(0, effect, (K, G)) * info
    gain = np.exp(rng.normal(0, gain_sd, G))
    off = rng.normal(0, offset_sd, G)
    yA, yB = rng.integers(0, K, n), rng.integers(0, K, n)
    XA = M[yA] + rng.normal(size=(n, G))
    XB = (M[yB] + rng.normal(size=(n, G))) * gain + off
    return XA, yA, XB, yB, info


def zscore(X):
    return (X - X.mean(0)) / (X.std(0) + 1e-12)


def transfer_accuracy(XA, yA, XB, yB, genes, standardise=True):
    """Label B cells by the nearest reference centroid, using only `genes`."""
    A, B = XA[:, genes], XB[:, genes]
    if standardise:
        A, B = zscore(A), zscore(B)
    K = int(yA.max()) + 1
    C = np.array([A[yA == k].mean(0) for k in range(K)])
    d2 = (B ** 2).sum(1)[:, None] - 2 * B @ C.T + (C ** 2).sum(1)[None, :]
    return float(np.mean(d2.argmin(1) == yB))


def f_statistic(X, y):
    """One-way ANOVA F per gene (between-type over within-type variance)."""
    K, n = int(y.max()) + 1, len(y)
    gm = X.mean(0)
    ssb = sum((y == k).sum() * (X[y == k].mean(0) - gm) ** 2 for k in range(K))
    ssw = sum(((X[y == k] - X[y == k].mean(0)) ** 2).sum(0) for k in range(K))
    return (ssb / (K - 1)) / (ssw / (n - K) + 1e-12)


def accuracy_curve(XA, yA, XB, yB, sizes, rng, reps=12, strategy="random", standardise=True):
    G = XA.shape[1]
    order = np.argsort(-f_statistic(XA, yA))                 # best genes first, from the reference only
    out = []
    for m in sizes:
        if strategy == "informed":
            out.append(transfer_accuracy(XA, yA, XB, yB, order[:m], standardise))
        else:
            out.append(np.mean([transfer_accuracy(XA, yA, XB, yB, rng.choice(G, m, replace=False), standardise) for _ in range(reps)]))
    return np.array(out)


def fit_saturation(sizes, acc, chance):
    """acc(m) = plateau - (plateau - chance) exp(-m / tau). Grid over the
    plateau, log-linear fit for tau. Returns plateau, tau and the smallest m
    reaching 95% of the way from chance to the plateau (m95 = tau * ln 20)."""
    sizes = np.asarray(sizes, float)
    best = None
    for plateau in np.linspace(max(acc) + 1e-4, 1.0, 120):
        gap = (plateau - acc) / (plateau - chance)
        ok = gap > 1e-3
        if ok.sum() < 3:
            continue
        slope, ic = np.polyfit(sizes[ok], np.log(gap[ok]), 1)
        if slope >= 0:
            continue
        pred = plateau - (plateau - chance) * np.exp(ic + slope * sizes)
        sse = float(np.sum((pred - acc) ** 2))
        if best is None or sse < best[0]:
            best = (sse, plateau, -1.0 / slope)
    if best is None:
        return {"plateau": float(max(acc)), "tau": float("nan"), "m95": float("nan")}
    return {"plateau": float(best[1]), "tau": float(best[2]), "m95": float(best[2] * np.log(20))}


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    XA, yA, XB, yB, info = make_platforms(rng)
    sizes = [1, 2, 4, 8, 16, 32, 64, 128, 200]
    rand = accuracy_curve(XA, yA, XB, yB, sizes, rng, reps=15)
    informed = accuracy_curve(XA, yA, XB, yB, sizes, rng, strategy="informed")
    raw = accuracy_curve(XA, yA, XB, yB, sizes, rng, reps=15, standardise=False)
    fit = fit_saturation(sizes, rand, 1 / 6)
    return {"item": "189-shared-genes-needed-platform-integration", "seed": seed,
            "n_genes_total": 200, "n_cell_types": 6, "fraction_informative_genes": _r(info.mean(), 3),
            "shared_panel_sizes": sizes,
            "accuracy_random_panels_standardised": [_r(v) for v in rand],
            "accuracy_f_ranked_panels_standardised": [_r(v) for v in informed],
            "accuracy_random_panels_not_standardised": [_r(v) for v in raw],
            "saturating_fit_random_panels": {k: _r(v, 3) for k, v in fit.items()}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
