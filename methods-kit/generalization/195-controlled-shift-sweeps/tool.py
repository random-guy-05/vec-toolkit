#!/usr/bin/env python3
"""Methods Kit 195: controlled shift sweeps for stress-testing your own model.

A single held-out accuracy says how a model does on data like its training
data. A shift sweep says how it degrades when the data change: apply one
kind of synthetic shift at increasing severity to the held-out cells, re-run
the trained model, and plot the metric against severity. Each kind of shift
(a global expression offset, per-gene gains as from a new platform, dropout,
extra noise, a change in cell-type mix) is a question about one invariance.
Common random numbers (the same shift draw scaled by severity) make the
curves smooth, and a breakpoint (the severity at which the metric falls by a
set tolerance) turns a curve into one number to compare models with.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np

SHIFT_KINDS = ("offset", "gene_gain", "dropout", "noise", "composition")


def _r(x, d=4):
    return float(round(float(x), d))


# ---------------------------------------------------------------- shifts
def apply_shift(X, y, kind, severity, rng):
    """Return a shifted copy (X', y') of held-out cells. severity = 0 returns
    the input unchanged. The random draw is made in the same way at every
    severity, so a fixed rng seed gives common random numbers across a sweep.

    offset       X + severity * u, u a random unit direction times sqrt(d)
                 (a global expression offset of `severity` SDs per gene on average)
    gene_gain    X * exp(severity * g), g ~ N(0, 1) per gene (platform gain)
    dropout      each entry set to 0 with probability severity (severity in [0, 1])
    noise        X + severity * N(0, 1) per entry
    composition  drop cells of the other classes (in a fixed random order) until
                 class 0 makes up (1 - severity) * its original share + severity
    """
    X = np.array(X, float)
    y = np.asarray(y)
    n, d = X.shape
    if kind == "offset":
        u = rng.normal(size=d)
        return X + severity * u / np.linalg.norm(u) * np.sqrt(d), y
    if kind == "gene_gain":
        return X * np.exp(severity * rng.normal(size=d)), y
    if kind == "dropout":
        keep = rng.random((n, d)) >= severity
        return X * keep, y
    if kind == "noise":
        return X + severity * rng.normal(size=(n, d)), y
    if kind == "composition":
        first = np.nonzero(y == 0)[0]
        others = rng.permutation(np.nonzero(y != 0)[0])
        share = (1 - severity) * len(first) / n + severity
        m = n - len(first) if severity == 0 else int(round(len(first) * (1 - share) / share))
        idx = np.sort(np.r_[first, others[:m]])
        return X[idx], y[idx]
    raise ValueError("unknown shift kind %r" % kind)


def shift_sweep(predict, X, y, kind, severities, reps=5, seed=0, metric=None):
    """Metric of a trained model under one shift kind at each severity.

    predict: function (n, d) array -> (n,) labels. metric(y_true, y_pred)
    defaults to accuracy. Returns dict(severity, mean, sd) with one entry per
    severity; rep r uses rng seed (seed, r) at every severity (common random numbers).
    """
    metric = metric or (lambda a, b: float(np.mean(a == b)))
    vals = np.zeros((len(severities), reps))
    for r in range(reps):
        for i, s in enumerate(severities):
            Xs, ys = apply_shift(X, y, kind, s, np.random.default_rng([seed, r]))
            vals[i, r] = metric(ys, predict(Xs))
    return {"severity": np.asarray(severities, float), "mean": vals.mean(1), "sd": vals.std(1)}


def breakpoint(severities, metric, tolerance):
    """Smallest severity at which the metric has fallen `tolerance` below its
    value at the first severity, linearly interpolated between grid points.
    Returns inf if it never falls that far."""
    s, m = np.asarray(severities, float), np.asarray(metric, float)
    target = m[0] - tolerance
    below = np.nonzero(m <= target)[0]
    if len(below) == 0:
        return float("inf")
    i = below[0]
    if i == 0:
        return float(s[0])
    return float(s[i - 1] + (m[i - 1] - target) / (m[i - 1] - m[i]) * (s[i] - s[i - 1]))


def degradation_area(severities, metric):
    """Area between the clean metric and the curve, divided by the severity
    range: the average loss over the sweep (0 = fully robust)."""
    s, m = np.asarray(severities, float), np.asarray(metric, float)
    gap = m[0] - m
    return float(np.sum((gap[1:] + gap[:-1]) / 2 * np.diff(s)) / (s[-1] - s[0]))


# ---------------------------------------------------------------- models
def nearest_centroid(X, y, standardise=False):
    """Nearest-centroid cell-type classifier. With standardise=True, every
    data set (the training cells, and each batch passed to predict) is
    z-scored per gene on its own before comparing with the centroids."""
    def prep(Z):
        return (Z - Z.mean(0)) / (Z.std(0) + 1e-12) if standardise else Z
    Z = prep(np.asarray(X, float))
    K = int(np.max(y)) + 1
    C = np.array([Z[y == k].mean(0) for k in range(K)])

    def predict(Xn):
        Zn = prep(np.asarray(Xn, float))
        d2 = (Zn ** 2).sum(1)[:, None] - 2 * Zn @ C.T + (C ** 2).sum(1)[None, :]
        return d2.argmin(1)
    return predict


def make_cells(rng, n=1200, d=30, K=4, sep=0.7):
    """Log-expression-like data: K types with Gaussian profiles around type
    means in d genes, a positive baseline, unit noise."""
    mu = 3.0 + rng.normal(0, sep, (K, d))
    def draw(m):
        y = rng.integers(0, K, m)
        return mu[y] + rng.normal(size=(m, d)), y
    return draw(n), draw(n)


GRIDS = {"offset": np.linspace(0, 2, 9), "gene_gain": np.linspace(0, 0.6, 7), "dropout": np.linspace(0, 0.6, 7),
         "noise": np.linspace(0, 2, 9), "composition": np.linspace(0, 1, 6)}


def run_demo(seed=7, tolerance=0.05):
    rng = np.random.default_rng(seed)
    (Xtr, ytr), (Xte, yte) = make_cells(rng)
    models = {"raw_centroids": nearest_centroid(Xtr, ytr), "per_batch_standardised": nearest_centroid(Xtr, ytr, True)}
    out = {"item": "195-controlled-shift-sweeps", "seed": seed, "n_genes": 30, "n_types": 4,
           "tolerance_for_breakpoint": tolerance, "reps_per_severity": 5}
    for name, pred in models.items():
        res = {"clean_accuracy": _r(np.mean(pred(Xte) == yte))}
        for kind in SHIFT_KINDS:
            sw = shift_sweep(pred, Xte, yte, kind, GRIDS[kind], reps=5, seed=seed)
            res[kind] = {"severities": [_r(v, 3) for v in sw["severity"]],
                         "accuracy": [_r(v, 3) for v in sw["mean"]],
                         "breakpoint": None if np.isinf(bp := breakpoint(sw["severity"], sw["mean"], tolerance)) else _r(bp, 3),
                         "mean_loss_over_sweep": _r(degradation_area(sw["severity"], sw["mean"]))}
        out[name] = res
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
