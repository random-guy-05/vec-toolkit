"""Toolkit 121: trivial floors (copy-last-stage, pooled train mean) with closed-form errors.

Every temporal method should first be compared to these two floors. On a linear
developmental drift the floors have exact bias formulas, so a participant can tell
whether a method is beating the floor for a real reason.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def copy_last(train):
    """train: dict stage -> (labels, X). Returns the last stage's cells unchanged."""
    return train[max(train)]


def train_mean(train):
    """Pool every training stage's cells (the 'train mean' population)."""
    L = np.concatenate([train[s][0] for s in sorted(train)])
    X = np.concatenate([train[s][1] for s in sorted(train)])
    return L, X


def closed_form_bias_rmse(w, t_target, t_source):
    """Composition-weighted RMSE of type means when the source stage (or the
    pooled mean stage) t_source stands in for t_target under a linear drift."""
    p = ds.composition(w, t_target)
    bias = ds.type_means(w, t_source) - ds.type_means(w, t_target)
    return float(np.sqrt((p * (bias ** 2).mean(1)).sum()))


def pooled_type_means(w, stages):
    """Exact type means of the pooled train population: each stage enters type k
    with weight p_k(stage), so a drifting composition tilts the effective stage."""
    P = np.array([ds.composition(w, float(s)) for s in stages])          # S x K
    M = np.array([ds.type_means(w, float(s)) for s in stages])           # S x K x G
    return (P[:, :, None] * M).sum(0) / P.sum(0)[:, None]


def closed_form_pooled_rmse(w, t_target, stages):
    p = ds.composition(w, t_target)
    bias = pooled_type_means(w, stages) - ds.type_means(w, t_target)
    return float(np.sqrt((p * (bias ** 2).mean(1)).sum()))


def evaluate(pred, w, t, rng):
    labels, X = pred
    _, Xt = ds.sample_cells(w, t, 600, rng)
    return {
        "type_mean_rmse": round(ds.type_mean_rmse(labels, X, ds.type_means(w, t), ds.composition(w, t)), 4),
        "comp_l1": round(ds.comp_l1(labels, ds.composition(w, t)), 4),
        "energy": round(ds.energy_distance(X, Xt, rng), 4),
    }


def run(seed=7, n=600, stages=(0, 1, 2, 3, 4), horizons=(1, 2, 3)):
    rng = np.random.default_rng(seed)
    w = ds.make_world(seed)
    train = {s: ds.sample_cells(w, float(s), n, rng) for s in stages}
    t_last, t_bar = max(stages), float(np.mean(stages))
    extrap = {}
    for h in horizons:
        t = t_last + h
        oracle = ds.sample_cells(w, t, n, rng)
        extrap[f"h={h}"] = {
            "copy_last": evaluate(copy_last(train), w, t, rng),
            "train_mean": evaluate(train_mean(train), w, t, rng),
            "oracle_resample": evaluate(oracle, w, t, rng),
            "closed_form_type_mean_rmse": {
                "copy_last": round(closed_form_bias_rmse(w, t, t_last), 4),
                "train_mean": round(closed_form_pooled_rmse(w, t, stages), 4),
            },
        }
    # interpolation: hold out the middle stage
    mid = stages[len(stages) // 2]
    inner = {s: train[s] for s in stages if s != mid}
    nearest = inner[mid - 1]
    interp = {
        "target_stage": mid,
        "copy_nearest": evaluate(nearest, w, float(mid), rng),
        "train_mean": evaluate(train_mean(inner), w, float(mid), rng),
        "closed_form_type_mean_rmse": {
            "copy_nearest": round(closed_form_bias_rmse(w, float(mid), float(mid - 1)), 4),
            "train_mean": round(closed_form_pooled_rmse(w, float(mid), [s for s in stages if s != mid]), 4),
            "train_mean_if_composition_frozen": round(closed_form_bias_rmse(w, float(mid), float(mid)), 4),
        },
    }
    # pooled within-type variance inflation = b^2 * Var(t) (population variance of stages)
    Lp, Xp = train_mean(train)
    k = int(np.argmax(ds.composition(w, t_bar)))
    var_pooled = Xp[Lp == k].var(0)
    var_single = np.diag(ds.type_cov(w, k))
    excess = var_pooled - var_single
    predicted = w.b[k] ** 2 * np.var(np.asarray(stages, float))
    return {
        "item": "121-trivial-floors",
        "seed": seed,
        "extrapolation": extrap,
        "interpolation": interp,
        "pooled_variance_inflation": {
            "type": k,
            "mean_excess_variance": round(float(excess.mean()), 4),
            "closed_form_mean_b2_var_t": round(float(predicted.mean()), 4),
            "corr_excess_vs_closed_form": round(float(np.corrcoef(excess, predicted)[0, 1]), 3),
        },
        "error_growth_ratio_h3_over_h1": round(
            extrap["h=3"]["copy_last"]["type_mean_rmse"] / extrap["h=1"]["copy_last"]["type_mean_rmse"], 3),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
