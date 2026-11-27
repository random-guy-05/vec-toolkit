"""Toolkit 142: what Mann-Whitney U tests, and why DE rules pair it with a mean-shift threshold.

MWU tests whether P(X>Y) + 0.5 P(X=Y) differs from 1/2. It is not a test
of mean difference. A gene can be MWU-significant with equal means (shape
change), or have a large mean change driven by a few cells with MWU silent.
A rule of the form "BH q < alpha AND |mean diff| >= threshold" keeps only
genes that pass both readings.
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


def mann_whitney_u(x, y):
    """Two-sided MWU, tie-corrected normal approximation with continuity correction."""
    n1, n2 = len(x), len(y)
    n = n1 + n2
    ranks, t = rankdata(np.concatenate([x, y]))
    u = ranks[:n1].sum() - n1 * (n1 + 1) / 2.0
    var = n1 * n2 / 12.0 * ((n + 1) - np.sum(t ** 3 - t) / (n * (n - 1)))
    if var <= 0:
        return u / (n1 * n2), 1.0
    d = u - n1 * n2 / 2.0
    z = math.copysign(max(abs(d) - 0.5, 0.0), d) / math.sqrt(var)
    return u / (n1 * n2), min(1.0, math.erfc(abs(z) / math.sqrt(2.0)))


def bh_adjust(p):
    p = np.asarray(p, dtype=float)
    m = p.size
    order = np.argsort(p)
    q = np.minimum.accumulate((p[order] * m / np.arange(1, m + 1))[::-1])[::-1]
    out = np.empty(m)
    out[order] = np.minimum(q, 1.0)
    return out


def de_calls(x, y, alpha=0.05, min_delta=0.25):
    """x, y: (cells, genes) log-scale expression for two conditions.

    Returns per-gene AUC, p, BH q, delta = mean(y) - mean(x) and three call
    masks: MWU+BH only, |delta| only, and the combined rule.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    res = [mann_whitney_u(y[:, g], x[:, g]) for g in range(x.shape[1])]
    auc = np.array([r[0] for r in res])
    p = np.array([r[1] for r in res])
    q = bh_adjust(p)
    delta = y.mean(0) - x.mean(0)
    sig = q < alpha
    big = np.abs(delta) >= min_delta
    return {"auc": auc, "p": p, "q": q, "delta": delta,
            "mwu_bh": sig, "delta_only": big, "combined": sig & big}


def simulate_panel(rng, n=400, genes_per_class=60):
    """Four gene classes with known ground truth for the two readings.

    null:      same distribution.
    shift:     every expressing cell moves up 0.8 (mean +0.48, ranks +).
    shape:     detection 0.9 -> 0.3, level 1 -> 3: equal means, ranks differ.
    outlier:   5% of cells gain +7: mean +0.35, ranks barely move.
    """
    def base(size, detect=0.6, level=1.0):
        on = rng.random(size) < detect
        return on * np.maximum(rng.normal(level, 0.3, size), 0.0)

    xs, ys, labels = [], [], []
    for cls in ("null", "shift", "shape", "outlier"):
        for _ in range(genes_per_class):
            x = base(n)
            if cls == "null":
                y = base(n)
            elif cls == "shift":
                on = rng.random(n) < 0.6
                y = on * np.maximum(rng.normal(1.8, 0.3, n), 0.0)
            elif cls == "shape":
                x = base(n, 0.9, 1.0)
                y = base(n, 0.3, 3.0)
            else:
                y = base(n) + 7.0 * (rng.random(n) < 0.05)
            xs.append(x)
            ys.append(y)
            labels.append(cls)
    return np.array(xs).T, np.array(ys).T, np.array(labels)


def demo(seed=7):
    rng = np.random.default_rng(seed)
    x, y, labels = simulate_panel(rng)
    res = de_calls(x, y)
    out = {"cells_per_group": x.shape[0], "genes_per_class": int(np.sum(labels == "null")),
           "rule": "BH q < 0.05 AND |mean diff| >= 0.25", "by_class": {}}
    for cls in ("null", "shift", "shape", "outlier"):
        m = labels == cls
        out["by_class"][cls] = {
            "mean_auc": round(float(res["auc"][m].mean()), 4),
            "mean_delta": round(float(res["delta"][m].mean()), 4),
            "frac_mwu_bh": round(float(res["mwu_bh"][m].mean()), 4),
            "frac_delta_only": round(float(res["delta_only"][m].mean()), 4),
            "frac_combined": round(float(res["combined"][m].mean()), 4),
        }
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
