#!/usr/bin/env python3
"""Methods Kit 186: class-conditional (Mondrian) conformal coverage.

Ordinary conformal sets cover 1 - alpha of cells *on average*. If one cell
type is rare, or is easily confused with a neighbour, it can be covered much
less than 1 - alpha while common types are covered more, and the average
still looks fine. Calibrating a separate threshold inside each true class
(a "Mondrian" taxonomy, Vovk et al.) gives 1 - alpha coverage for every type.
The price: a type with fewer than about 1/alpha calibration cells cannot be
calibrated and must return the full label set.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def lda_fit(X, y, K):
    mu = np.array([X[y == k].mean(0) for k in range(K)])
    R = X - mu[y]
    S = R.T @ R / (len(X) - K) + 1e-6 * np.eye(X.shape[1])
    return mu, np.linalg.inv(S), np.bincount(y, minlength=K) / len(y)


def lda_proba(X, model):
    mu, Si, prior = model
    lg = X @ Si @ mu.T - 0.5 * np.einsum("kd,de,ke->k", mu, Si, mu) + np.log(prior)
    lg -= lg.max(1, keepdims=True)
    p = np.exp(lg)
    return p / p.sum(1, keepdims=True)


def conformal_quantile(scores, alpha):
    s = np.sort(np.asarray(scores, float))
    k = math.ceil((len(s) + 1) * (1 - alpha) - 1e-9)        # tolerance guards against float round-up
    return float("inf") if k > len(s) else float(s[k - 1])


def marginal_threshold(P_cal, y_cal, alpha):
    """One threshold for every class (score = 1 - p of the true class)."""
    return np.full(P_cal.shape[1], conformal_quantile(1 - P_cal[np.arange(len(y_cal)), y_cal], alpha))


def mondrian_thresholds(P_cal, y_cal, alpha):
    """One threshold per class, from the calibration cells of that class only."""
    K = P_cal.shape[1]
    return np.array([conformal_quantile(1 - P_cal[y_cal == k, k], alpha) for k in range(K)])


def prediction_sets(P_new, thresholds):
    """Class k is in the set if 1 - p_k <= threshold_k (inf threshold = always)."""
    return (1 - P_new) <= thresholds[None, :]


def per_class_coverage(sets, y, K):
    return np.array([sets[y == k, k].mean() if np.any(y == k) else np.nan for k in range(K)])


PRIOR = np.array([0.45, 0.35, 0.15, 0.05])
MU = np.array([[0, 0], [4.0, 0], [0, 4.0], [0.5, 1.6]])          # rare type 3 sits between types 0 and 2


def make_data(rng, n, prior=PRIOR, noise=1.0):
    y = rng.choice(len(prior), size=n, p=prior)
    return MU[y] + rng.normal(0, noise, (n, 2)), y


def one_run(seed, alpha, n_train=2000, n_cal=2000, n_test=20000):
    rng = np.random.default_rng(seed)
    Xtr, ytr = make_data(rng, n_train)
    Xca, yca = make_data(rng, n_cal)
    Xte, yte = make_data(rng, n_test)
    m = lda_fit(Xtr, ytr, len(PRIOR))
    Pca, Pte = lda_proba(Xca, m), lda_proba(Xte, m)
    res = {}
    for name, th in (("marginal", marginal_threshold(Pca, yca, alpha)),
                     ("mondrian", mondrian_thresholds(Pca, yca, alpha))):
        S = prediction_sets(Pte, th)
        res[name] = (per_class_coverage(S, yte, len(PRIOR)), float(S[np.arange(len(yte)), yte].mean()), float(S.sum(1).mean()))
    return res


def run_demo(seed=7, alpha=0.1):
    reps = [one_run(seed * 100 + r, alpha) for r in range(20)]
    out = {"item": "186-class-conditional-mondrian-conformal", "seed": seed, "alpha": alpha,
           "target_coverage": 1 - alpha, "class_prior": PRIOR.tolist(), "repeats": 20}
    for name in ("marginal", "mondrian"):
        out[name] = {"mean_coverage_by_true_class": [_r(v) for v in np.mean([r[name][0] for r in reps], 0)],
                     "mean_overall_coverage": _r(np.mean([r[name][1] for r in reps])),
                     "mean_set_size": _r(np.mean([r[name][2] for r in reps]), 3)}
    # too few calibration cells in a class: the threshold is infinite and the class gets every label
    rng = np.random.default_rng(seed)
    Xca, yca = make_data(rng, 2000)
    keep = np.r_[np.nonzero(yca != 3)[0], np.nonzero(yca == 3)[0][:5]]
    Xtr, ytr = make_data(rng, 2000)
    m = lda_fit(Xtr, ytr, len(PRIOR))
    th = mondrian_thresholds(lda_proba(Xca[keep], m), yca[keep], alpha)
    out["with_only_5_calibration_cells_of_type_3"] = {
        "threshold_is_infinite_for_type_3": bool(np.isinf(th[3])),
        "needs_at_least_calibration_cells": int(math.ceil(1 / alpha) - 1)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
