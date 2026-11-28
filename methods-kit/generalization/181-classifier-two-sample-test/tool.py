#!/usr/bin/env python3
"""Methods Kit 181: classifier two-sample test for dataset shift.

Question: do the cells of dataset A and dataset B come from the same
distribution? Train a classifier to tell them apart on held-out folds. If it
cannot beat 50% accuracy, the datasets look alike to that classifier; if it
can, the shift is real and the classifier's weights show where it lives.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def _sigmoid(z):
    return 0.5 * (1.0 + np.tanh(z / 2.0))


def fit_logreg(X, y, l2=1.0, iters=40):
    """Ridge-penalised logistic regression by Newton steps. Returns (b, w)."""
    n, d = X.shape
    A = np.c_[np.ones(n), X]
    pen = np.r_[0.0, np.full(d, l2)]
    w = np.zeros(d + 1)
    for _ in range(iters):
        p = _sigmoid(A @ w)
        g = A.T @ (p - y) + pen * w
        H = (A * (p * (1 - p))[:, None]).T @ A + np.diag(pen) + 1e-9 * np.eye(d + 1)
        step = np.linalg.solve(H, g)
        w -= step
        if np.max(np.abs(step)) < 1e-8:
            break
    return w[0], w[1:]


def _features(Z, quad):
    return np.c_[Z, Z ** 2] if quad else Z


def _cv_accuracy(F, lab, folds, l2):
    correct = 0
    for k in np.unique(folds):
        te = folds == k
        b, w = fit_logreg(F[~te], lab[~te], l2)
        correct += np.sum(((F[te] @ w + b) > 0) == (lab[te] == 1))
    return correct / len(lab)


def _stratified_folds(lab, n_splits, rng):
    folds = np.zeros(len(lab), int)
    for c in (0, 1):
        idx = rng.permutation(np.nonzero(lab == c)[0])
        folds[idx] = np.arange(len(idx)) % n_splits
    return folds


def c2st(A, B, n_splits=5, l2=1.0, quad=False, n_perm=0, seed=0):
    """Classifier two-sample test (Lopez-Paz & Oquab style).

    A: (n_a, d), B: (n_b, d). Returns held-out accuracy, a normal-approximation
    p-value (accuracy ~ N(1/2, 1/(4n)) under H0, after balancing classes) and,
    if n_perm > 0, a label-permutation p-value with the +1 rule. quad=True
    adds squared features so that variance-only shifts become visible.
    """
    rng = np.random.default_rng(seed)
    m = min(len(A), len(B))                  # balance classes so chance is 1/2
    A = A[rng.permutation(len(A))[:m]]
    B = B[rng.permutation(len(B))[:m]]
    Z = np.vstack([A, B])
    Z = (Z - Z.mean(0)) / (Z.std(0) + 1e-12)
    lab = np.r_[np.zeros(m), np.ones(m)]
    F = _features(Z, quad)
    folds = _stratified_folds(lab, n_splits, rng)
    acc = _cv_accuracy(F, lab, folds, l2)
    n = len(lab)
    z = (acc - 0.5) / math.sqrt(0.25 / n)
    out = {"accuracy": acc, "z": z, "p_normal": 0.5 * math.erfc(z / math.sqrt(2))}
    if n_perm:
        ge = 0
        for _ in range(n_perm):
            pl = rng.permutation(lab)
            ge += _cv_accuracy(F, pl, _stratified_folds(pl, n_splits, rng), l2) >= acc
        out["p_perm"] = (1 + ge) / (1 + n_perm)
    return out


def shift_directions(A, B, l2=1.0):
    """Fit the classifier on all cells; |standardised weight| says which
    features carry the shift. Returns weights for the standardised features."""
    Z = np.vstack([A, B])
    Z = (Z - Z.mean(0)) / (Z.std(0) + 1e-12)
    lab = np.r_[np.zeros(len(A)), np.ones(len(B))]
    return fit_logreg(Z, lab, l2)[1]


def simulate(rng, n, d, mean_shift=0.0, n_shifted=2, scale=1.0):
    A = rng.normal(size=(n, d))
    B = rng.normal(size=(n, d))
    B[:, :n_shifted] = B[:, :n_shifted] * scale + mean_shift
    return A, B


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n, d = 200, 20
    cases = {}
    for name, kw, quad in (("no_shift", dict(), False),
                           ("mean_shift_0.5_in_2_of_20_genes", dict(mean_shift=0.5), False),
                           ("variance_only_x2_linear_features", dict(scale=2.0), False),
                           ("variance_only_x2_quadratic_features", dict(scale=2.0), True)):
        A, B = simulate(rng, n, d, **kw)
        res = c2st(A, B, quad=quad, n_perm=40, seed=seed)
        cases[name] = {k: _r(v) for k, v in res.items()}
    A, B = simulate(rng, n, d, mean_shift=0.5)
    w = shift_directions(A, B)
    top = [int(i) for i in np.argsort(-np.abs(w))[:3]]
    # calibration: how often is H0 rejected at 5% when there is no shift?
    rej0 = np.mean([c2st(*simulate(rng, n, d), seed=s)["p_normal"] < 0.05 for s in range(40)])
    rej1 = np.mean([c2st(*simulate(rng, n, d, mean_shift=0.5), seed=s)["p_normal"] < 0.05 for s in range(40)])
    return {"item": "181-classifier-two-sample-test", "seed": seed, "n_per_dataset": n, "n_genes": d,
            "cases": cases, "top3_genes_by_classifier_weight": top,
            "rejection_rate_at_5pct_no_shift_40_reps": _r(rej0, 3),
            "rejection_rate_at_5pct_with_shift_40_reps": _r(rej1, 3)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
