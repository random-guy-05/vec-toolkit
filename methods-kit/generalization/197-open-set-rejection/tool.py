#!/usr/bin/env python3
"""Methods Kit 197: open-set rejection, refusing to label cells of an unseen type.

A cell-type classifier trained on K reference types will put every new
cell into one of those K types, including cells of a type the reference
never contained. Open-set recognition adds a reject option: compute a
"how familiar is this cell" score, set a threshold on held-out cells of the
known types so that only a chosen fraction alpha of them is rejected, and
answer "unknown" for cells beyond it. Two scores are compared:

  * maximum softmax probability (MSP): low when the cell sits between types;
  * Mahalanobis distance to the nearest type mean (shared covariance): high
    when the cell is far from every type.

MSP misses unseen types that lie *beyond* a known type, because softmax
confidence keeps growing away from the decision boundary; the distance
misses types that sit between known ones. Using both (each at alpha / 2)
catches both kinds. The threshold is
set with the conformal rank rule, so the known-type rejection rate is at
most alpha in expectation for exchangeable cells.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def lda_fit(X, y, K, ridge=1e-6):
    mu = np.array([X[y == k].mean(0) for k in range(K)])
    R = X - mu[y]
    S = R.T @ R / (len(X) - K) + ridge * np.eye(X.shape[1])
    return {"mu": mu, "Si": np.linalg.inv(S), "logprior": np.log(np.bincount(y, minlength=K) / len(y))}


def mahalanobis_sq(X, model):
    """(n, K) squared Mahalanobis distances to each type mean."""
    D = X[:, None, :] - model["mu"][None, :, :]
    return np.einsum("nkd,de,nke->nk", D, model["Si"], D)


def lda_proba(X, model):
    lg = -0.5 * mahalanobis_sq(X, model) + model["logprior"]
    lg -= lg.max(1, keepdims=True)
    p = np.exp(lg)
    return p / p.sum(1, keepdims=True)


def novelty_scores(X, model):
    """Higher = less familiar. Returns dict of (n,) arrays for each score."""
    return {"msp": 1.0 - lda_proba(X, model).max(1),
            "mahalanobis": mahalanobis_sq(X, model).min(1)}


def rejection_threshold(cal_scores, alpha):
    """Conformal threshold: reject a new known-type cell with probability
    <= alpha. Uses the ceil((n + 1)(1 - alpha))-th smallest calibration score."""
    s = np.sort(np.asarray(cal_scores, float))
    k = math.ceil((len(s) + 1) * (1 - alpha) - 1e-9)
    return float("inf") if k > len(s) else float(s[k - 1])


def auroc(score_known, score_unknown):
    """P(unknown cell scores higher than known cell), ties counted half
    (the Mann-Whitney statistic divided by n1 * n2)."""
    a = np.concatenate([score_known, score_unknown])
    order = np.argsort(a, kind="mergesort")
    ranks = np.empty(len(a))
    sa = a[order]
    i = 0
    while i < len(a):                                       # average ranks over ties
        j = i
        while j + 1 < len(a) and sa[j + 1] == sa[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    n0, n1 = len(score_known), len(score_unknown)
    return float((ranks[n0:].sum() - n1 * (n1 + 1) / 2) / (n0 * n1))


class OpenSetAnnotator:
    """LDA classifier with a reject option.

    score: "msp", "mahalanobis", or "both" (reject if either score exceeds
    its own threshold, each set at alpha / 2, so the known-type rejection
    rate stays at most alpha by the union bound).
    """

    def __init__(self, score="mahalanobis", alpha=0.05):
        self.score, self.alpha = score, alpha
        self.names = ("msp", "mahalanobis") if score == "both" else (score,)

    def fit(self, X_train, y_train, X_cal):
        """Fit types on training cells; calibrate the threshold(s) on separate
        known-type cells (their labels are not needed)."""
        self.K = int(np.max(y_train)) + 1
        self.model = lda_fit(X_train, y_train, self.K)
        a = self.alpha / len(self.names)
        cal = novelty_scores(X_cal, self.model)
        self.thresholds = {s: rejection_threshold(cal[s], a) for s in self.names}
        return self

    def predict(self, X):
        """Type index per cell, or -1 for 'unknown type'."""
        lab = lda_proba(X, self.model).argmax(1)
        sc = novelty_scores(X, self.model)
        reject = np.zeros(len(X), bool)
        for s in self.names:
            reject |= sc[s] > self.thresholds[s]
        lab[reject] = -1
        return lab


MU = np.array([[0.0, 0.0], [4.0, 0.0], [0.0, 4.0], [4.0, 4.0]])
UNSEEN = {"between_types": np.array([2.0, 2.0]),          # in the middle of the four known types
          "beyond_a_type": np.array([9.0, 0.0])}          # past type 1, away from all boundaries


def make_cells(rng, n, centres, d_extra=3):
    """2 informative genes plus d_extra noise genes; unit noise."""
    y = rng.integers(0, len(centres), n)
    X = np.c_[centres[y], np.zeros((n, d_extra))] + rng.normal(size=(n, 2 + d_extra))
    return X, y


def one_run(seed, alpha=0.05, n_train=2000, n_cal=1000, n_test=3000, n_unseen=1000):
    rng = np.random.default_rng(seed)
    Xtr, ytr = make_cells(rng, n_train, MU)
    Xca, _ = make_cells(rng, n_cal, MU)
    Xte, yte = make_cells(rng, n_test, MU)
    unseen = {k: make_cells(rng, n_unseen, c[None, :])[0] for k, c in UNSEEN.items()}
    out = {}
    for score in ("msp", "mahalanobis", "both"):
        ann = OpenSetAnnotator(score, alpha).fit(Xtr, ytr, Xca)
        pk = ann.predict(Xte)
        acc = pk != -1
        res = {"known_cells_rejected": float(np.mean(~acc)),
               "accuracy_on_accepted_known_cells": float(np.mean(pk[acc] == yte[acc]))}
        for name, Xu in unseen.items():
            res["rejected_" + name] = float(np.mean(ann.predict(Xu) == -1))
            if score != "both":
                res["auroc_" + name] = auroc(novelty_scores(Xte, ann.model)[score], novelty_scores(Xu, ann.model)[score])
        out[score] = res
    return out


def run_demo(seed=7, alpha=0.05):
    reps = [one_run(seed * 100 + r, alpha) for r in range(10)]
    out = {"item": "197-open-set-rejection", "seed": seed, "alpha": alpha, "repeats": 10,
           "known_types": MU.tolist(), "unseen_types": {k: v.tolist() for k, v in UNSEEN.items()}}
    for score in ("msp", "mahalanobis", "both"):
        out[score] = {k: _r(np.mean([r[score][k] for r in reps])) for k in reps[0][score]}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
