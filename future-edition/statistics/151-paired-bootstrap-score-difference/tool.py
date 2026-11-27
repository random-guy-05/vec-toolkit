"""Toolkit 151: bootstrap CI for the score difference of two predictions on one truth.

Two predictions scored against the same truth sample share the truth's
sampling noise. Resample truth cells once and recompute both scores
(paired bootstrap); bootstrapping each score separately and combining them
treats shared noise as independent and gives intervals that are too wide.
Includes a generic version for non-decomposable metrics.
"""
import argparse
import json

import numpy as np


def paired_bootstrap_ci(loss_a, loss_b, rng, n_boot=1000, level=0.95):
    """Per-truth-cell losses for A and B (same cells). Percentile CI of mean(b) - mean(a)."""
    loss_a, loss_b = np.asarray(loss_a, float), np.asarray(loss_b, float)
    idx = rng.integers(0, loss_a.size, (n_boot, loss_a.size))
    d = loss_b[idx].mean(1) - loss_a[idx].mean(1)
    lo, hi = np.quantile(d, [(1 - level) / 2, (1 + level) / 2])
    return float(loss_b.mean() - loss_a.mean()), (float(lo), float(hi))


def independent_bootstrap_ci(loss_a, loss_b, rng, n_boot=1000, level=0.95):
    """The mistake: resample A's and B's truth cells independently."""
    loss_a, loss_b = np.asarray(loss_a, float), np.asarray(loss_b, float)
    ia = rng.integers(0, loss_a.size, (n_boot, loss_a.size))
    ib = rng.integers(0, loss_b.size, (n_boot, loss_b.size))
    d = loss_b[ib].mean(1) - loss_a[ia].mean(1)
    lo, hi = np.quantile(d, [(1 - level) / 2, (1 + level) / 2])
    return float(loss_b.mean() - loss_a.mean()), (float(lo), float(hi))


def paired_bootstrap_metric(metric_a, metric_b, n_truth, rng, n_boot=500, level=0.95):
    """Generic: metric_x(truth_index_array) -> float. Same truth resample for both."""
    full = np.arange(n_truth)
    obs = metric_b(full) - metric_a(full)
    d = np.empty(n_boot)
    for i in range(n_boot):
        ix = rng.integers(0, n_truth, n_truth)
        d[i] = metric_b(ix) - metric_a(ix)
    lo, hi = np.quantile(d, [(1 - level) / 2, (1 + level) / 2])
    return float(obs), (float(lo), float(hi))


def kde_nll(points, ref, bw=0.5):
    """Per-point negative log density of `points` under a Gaussian KDE built on `ref`
    (a cross-entropy style loss; lower is better)."""
    d2 = ((points[:, None, :] - ref[None, :, :]) ** 2).sum(-1)
    m = -d2 / (2 * bw * bw)
    mx = m.max(1, keepdims=True)
    logp = mx[:, 0] + np.log(np.exp(m - mx).mean(1)) - ref.shape[1] * np.log(bw * np.sqrt(2 * np.pi))
    return -logp


def setup(rng, dim=3, n_pred=300):
    """Truth population N(0, I); prediction A is shifted 0.1, B shifted 0.4 along axis 0."""
    pred_a = rng.normal(0, 1, (n_pred, dim)) + np.r_[0.1, np.zeros(dim - 1)]
    pred_b = rng.normal(0, 1, (n_pred, dim)) + np.r_[0.4, np.zeros(dim - 1)]
    return pred_a, pred_b


def coverage_study(rng, reps=150, n_truth=300, n_boot=500, dim=3):
    pred_a, pred_b = setup(rng, dim)
    pop = rng.normal(0, 1, (20000, dim))
    true_diff = kde_nll(pop, pred_b).mean() - kde_nll(pop, pred_a).mean()
    res = {"paired": [], "independent": []}
    for _ in range(reps):
        t = rng.normal(0, 1, (n_truth, dim))
        la, lb = kde_nll(t, pred_a), kde_nll(t, pred_b)
        for name, fn in (("paired", paired_bootstrap_ci), ("independent", independent_bootstrap_ci)):
            _, (lo, hi) = fn(la, lb, rng, n_boot)
            res[name].append((lo <= true_diff <= hi, hi - lo, lo > 0))
    out = {"true_difference": float(true_diff)}
    for k, v in res.items():
        v = np.array(v, float)
        out[k] = {"coverage_95": float(v[:, 0].mean()), "mean_width": float(v[:, 1].mean()),
                  "fraction_excluding_zero": float(v[:, 2].mean())}
    return out, pred_a, pred_b


def demo(seed=7):
    rng = np.random.default_rng(seed)
    study, pred_a, pred_b = coverage_study(rng)
    t = rng.normal(0, 1, (300, 3))
    la, lb = kde_nll(t, pred_a), kde_nll(t, pred_b)
    centroid = lambda p: (lambda ix: float(np.linalg.norm(t[ix].mean(0) - p.mean(0))))
    obs, ci = paired_bootstrap_metric(centroid(pred_a), centroid(pred_b), 300, rng)
    r = lambda v: round(float(v), 4)
    return {
        "metric": "mean negative log KDE density of truth cells under each prediction (bw 0.5, 3 dims, lower is better)",
        "truth_cells": 300, "replicates": 150, "bootstrap": 500,
        "true_difference_B_minus_A": r(study["true_difference"]),
        "loss_correlation_A_B_one_sample": r(np.corrcoef(la, lb)[0, 1]),
        "paired": {k: r(v) for k, v in study["paired"].items()},
        "independent": {k: r(v) for k, v in study["independent"].items()},
        "width_ratio_independent_over_paired": r(study["independent"]["mean_width"] / study["paired"]["mean_width"]),
        "generic_metric_example": {"metric": "centroid distance", "diff_B_minus_A": r(obs),
                                   "paired_ci95": [r(ci[0]), r(ci[1])]},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
