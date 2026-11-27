"""Toolkit 146: how stable is a thresholded DE call? Bootstrap call frequencies.

A rule such as "q < 0.05 and |mean diff| >= 0.25" turns a continuous effect
into a yes/no call. Genes whose true effect sits near the threshold are
called in some replicates and not in others, so even the process that made
the truth would not reproduce its own DE set exactly. This item estimates
per-gene call frequencies by resampling cells and measures how much DE-set
agreement is lost between two replicates of the same biology.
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


def de_calls(x, y, alpha=0.05, min_delta=0.25):
    """x, y: (cells, genes). Boolean call per gene for MWU + BH + |mean diff| rule."""
    p = np.array([mwu_p(y[:, g], x[:, g]) for g in range(x.shape[1])])
    return (bh_adjust(p) < alpha) & (np.abs(y.mean(0) - x.mean(0)) >= min_delta)


def call_frequency(x, y, rng, n_boot=40, alpha=0.05, min_delta=0.25):
    """Fraction of cell-bootstrap replicates in which each gene is called.

    Cells are resampled with replacement within each group, using the same
    cell indices for all genes so that BH sees a realistic panel.
    """
    freq = np.zeros(x.shape[1])
    for _ in range(n_boot):
        ix = rng.integers(0, x.shape[0], x.shape[0])
        iy = rng.integers(0, y.shape[0], y.shape[0])
        freq += de_calls(x[ix], y[iy], alpha, min_delta)
    return freq / n_boot


def jaccard(a, b):
    u = np.sum(a | b)
    return float(np.sum(a & b) / u) if u else 1.0


def simulate(rng, true_delta, n=300, sd=0.6, dropout=0.15):
    """Log-expression with dropout; group y has the expressed level raised so that
    the population mean difference equals true_delta exactly."""
    g = true_delta.size
    on_x = rng.random((n, g)) > dropout
    on_y = rng.random((n, g)) > dropout
    x = on_x * rng.normal(1.0, sd, (n, g))
    y = on_y * rng.normal(1.0 + true_delta / (1 - dropout), sd, (n, g))
    return x, y


def demo(seed=7, genes=150, n=300):
    rng = np.random.default_rng(seed)
    true_delta = np.linspace(0.0, 0.5, genes)
    x, y = simulate(rng, true_delta, n)
    freq = call_frequency(x, y, rng)
    x2, y2 = simulate(rng, true_delta, n)
    c1, c2 = de_calls(x, y), de_calls(x2, y2)
    bins = [(0.0, 0.1), (0.1, 0.2), (0.2, 0.3), (0.3, 0.4), (0.4, 0.51)]
    r = lambda v: round(float(v), 4)
    return {
        "genes": genes, "cells_per_group": n, "threshold": 0.25,
        "mean_call_frequency_by_true_delta": {
            f"{lo:.1f}-{min(hi, 0.5):.1f}": r(freq[(true_delta >= lo) & (true_delta < hi)].mean())
            for lo, hi in bins},
        "fraction_genes_unstable_0.1_to_0.9": r(np.mean((freq > 0.1) & (freq < 0.9))),
        "replicate_A_calls": int(c1.sum()), "replicate_B_calls": int(c2.sum()),
        "jaccard_replicate_A_vs_B": r(jaccard(c1, c2)),
        "jaccard_excluding_genes_within_0.05_of_threshold": r(jaccard(
            c1[np.abs(true_delta - 0.25) > 0.05], c2[np.abs(true_delta - 0.25) > 0.05])),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
