#!/usr/bin/env python3
"""Toolkit 033: correlate perturbation *changes*, not raw expression profiles.

Pearson correlation between predicted and true mean profiles is dominated by
the spread of baseline expression across genes, so a no-change prediction
(copy the control) scores ~0.99. Correlating the change relative to the control
(delta) separates useful from useless perturbation predictions.
"""
import argparse
import json

import numpy as np


def pearson(a, b):
    a, b = a - a.mean(), b - b.mean()
    den = np.sqrt((a @ a) * (b @ b))
    return float(a @ b / den) if den > 0 else None


def rankdata(x):
    """Average ranks for ties (1-based)."""
    order = np.argsort(x, kind="mergesort")
    r = np.empty(len(x))
    xs = x[order]
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and xs[j + 1] == xs[i]:
            j += 1
        r[order[i:j + 1]] = 0.5 * (i + j) + 1
        i = j + 1
    return r


def spearman(a, b):
    return pearson(rankdata(a), rankdata(b))


def raw_corr_bound(base_var, err_var):
    """Approximate raw-profile correlation when pred = truth + independent error."""
    return float(np.sqrt(base_var / (base_var + err_var)))


def simulate(rng, g=500, n_de=50):
    ctrl = np.clip(rng.normal(1.5, 1.0, g), 0, None)
    d = np.zeros(g)
    idx = rng.choice(g, n_de, replace=False)
    d[idx] = rng.normal(0, 0.7, n_de)
    truth_pert = ctrl + d + rng.normal(0, 0.05, g)
    return ctrl, d, truth_pert


def run(seed=7):
    rng = np.random.default_rng(seed)
    ctrl, d, tp = simulate(rng)
    g = len(ctrl)
    preds = {
        "exact_copy_of_control": ctrl.copy(),
        "copy_control_plus_noise": ctrl + rng.normal(0, 0.05, g),
        "good_0.8x_delta_plus_noise": ctrl + 0.8 * d + rng.normal(0, 0.1, g),
        "wrong_sign_delta": ctrl - d,
        "delta_on_wrong_genes": ctrl + rng.permutation(d),
    }
    res = {}
    for k, p in preds.items():
        dp, dt = p - ctrl, tp - ctrl
        pr = pearson(dp, dt)
        res[k] = {"pearson_raw": round(pearson(p, tp), 4), "spearman_raw": round(spearman(p, tp), 4),
                  "pearson_delta": None if pr is None else round(pr, 4)}
    err = preds["wrong_sign_delta"] - tp
    return {
        "item": "033-delta-vs-raw-correlation",
        "seed": seed, "n_genes": g, "n_true_changed": int((d != 0).sum()),
        "results": res,
        "raw_corr_approx_for_wrong_sign": round(raw_corr_bound(tp.var(), err.var()), 4),
        "note": "delta is taken against the same control profile for prediction and truth",
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
