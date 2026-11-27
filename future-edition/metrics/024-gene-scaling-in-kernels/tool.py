#!/usr/bin/env python3
"""Toolkit 024: which genes a distance-based metric actually listens to.

Illustrative reimplementation; check veckit for the official definition.
Squared Euclidean distance between cells is a sum of per-gene terms, so each
gene's share of the pooled variance is its share of the distance budget.
Raw counts let a few highly expressed genes own the metric; log1p and
per-gene z-scoring spread it out and can reverse which prediction looks worse.
"""
import argparse
import json

import numpy as np


def sqdist(a, b):
    d = (a * a).sum(1)[:, None] + (b * b).sum(1)[None, :] - 2.0 * a @ b.T
    return np.maximum(d, 0.0)


def mmd2_unbiased_median(x, y):
    z = np.vstack([x, y])
    iu = np.triu_indices(len(z), 1)
    s2 = np.median(sqdist(z, z)[iu])
    g = 1.0 / (2.0 * s2)
    kxx, kyy, kxy = (np.exp(-g * sqdist(a, b)) for a, b in ((x, x), (y, y), (x, y)))
    n, m = len(x), len(y)
    return float((kxx.sum() - n) / (n * (n - 1)) + (kyy.sum() - m) / (m * (m - 1)) - 2 * kxy.mean())


def transform(x, kind, ref=None):
    """raw, log1p, or z (log1p then per-gene standardisation using ref statistics)."""
    if kind == "raw":
        return x.astype(float)
    lx = np.log1p(x)
    if kind == "log1p":
        return lx
    lr = np.log1p(ref)
    sd = lr.std(0)
    sd[sd == 0] = 1.0
    return (lx - lr.mean(0)) / sd


def variance_shares(x):
    """Per-gene share of the mean pairwise squared distance (= share of total variance)."""
    v = x.var(0)
    return v / v.sum()


def effective_genes(shares):
    return float(1.0 / np.sum(shares ** 2))


def simulate(rng, n=300, g=30):
    mu = 10 ** np.linspace(-0.5, 2.5, g)  # 0.3 .. 316 counts
    marker = np.arange(6)                 # low-expressed marker genes
    high = np.arange(g - 3, g)            # three highest genes

    def cells(marker_mode="types", high_scale=1.0):
        typ = rng.random(n) < 0.5
        m = np.tile(mu, (n, 1))
        if marker_mode == "types":
            m[:, marker] = np.where(typ[:, None], mu[marker] * 6, mu[marker] * 0.2)
        else:  # marker type structure lost; average level kept
            m[:, marker] = mu[marker] * 3.1
        m[:, high] *= high_scale
        lam = rng.gamma(5.0, m / 5.0)     # negative-binomial-like counts
        return rng.poisson(lam)

    return {"truth": cells(), "A_marker_structure_lost": cells("flat"),
            "B_high_genes_plus10pct": cells(high_scale=1.10)}


def run(seed=7):
    rng = np.random.default_rng(seed)
    d = simulate(rng)
    t = d["truth"]
    out = {}
    for kind in ("raw", "log1p", "z"):
        tt = transform(t, kind, t)
        sh = variance_shares(tt)
        a = mmd2_unbiased_median(transform(d["A_marker_structure_lost"], kind, t), tt)
        b = mmd2_unbiased_median(transform(d["B_high_genes_plus10pct"], kind, t), tt)
        out[kind] = {"top3_gene_share": round(float(np.sort(sh)[-3:].sum()), 4),
                     "marker_genes_share": round(float(sh[:6].sum()), 4),
                     "effective_genes": round(effective_genes(sh), 2),
                     "mmd2_A": round(a, 5), "mmd2_B": round(b, 5),
                     "worse": "A" if a > b else "B"}
    return {"item": "024-gene-scaling-in-kernels", "seed": seed, "n_genes": int(t.shape[1]),
            "by_transform": out,
            "note": "illustrative reimplementation; check veckit for the official definition"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
