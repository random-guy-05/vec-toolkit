#!/usr/bin/env python3
"""Methods Kit 185: conformal prediction sets for cell-type annotation.

A classifier returns one label per cell and no promise about being right.
Conformal prediction turns any classifier's probabilities into a *set* of
labels per cell that contains the true type with probability at least
1 - alpha, whatever the classifier is. Confident cells get one label,
ambiguous cells get two or three, and cells the classifier cannot place get
many. Two non-conformity scores are implemented: the "least ambiguous" score
1 - p(true class) and the cumulative-probability (APS-style) score.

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


def _lac_scores(P):
    return 1.0 - P                                        # (n, K): score if class k were true


def _aps_scores(P):
    order = np.argsort(-P, axis=1)
    cum = np.cumsum(np.take_along_axis(P, order, 1), axis=1)
    S = np.empty_like(P)
    np.put_along_axis(S, order, cum, 1)                   # inclusive cumulative mass up to class k
    return S


def score_matrix(P, method):
    return {"lac": _lac_scores, "aps": _aps_scores}[method](P)


def calibrate(P_cal, y_cal, alpha=0.1, method="lac"):
    s = score_matrix(P_cal, method)[np.arange(len(y_cal)), y_cal]
    return conformal_quantile(s, alpha)


def prediction_sets(P_new, q, method="lac"):
    """Boolean (n, K) membership matrix: class k is in the set if its score <= q."""
    return score_matrix(P_new, method) <= q


def summarise(sets, y):
    n = len(y)
    size = sets.sum(1)
    return {"coverage": float(sets[np.arange(n), y].mean()), "mean_set_size": float(size.mean()),
            "frac_singleton": float((size == 1).mean()), "frac_empty": float((size == 0).mean())}


def make_data(rng, n, mu, noise=1.0):
    y = rng.integers(0, len(mu), n)
    return mu[y] + rng.normal(0, noise, (n, mu.shape[1])), y


MU = np.array([[0, 0], [4.0, 0], [0, 4.0], [4.0, 4.0], [5.0, 4.8]])   # types 3 and 4 are close neighbours


def run_demo(seed=7, alpha=0.1):
    rng = np.random.default_rng(seed)
    Xtr, ytr = make_data(rng, 2000, MU)
    Xca, yca = make_data(rng, 1000, MU)
    Xte, yte = make_data(rng, 4000, MU)
    model = lda_fit(Xtr, ytr, len(MU))
    Pca, Pte = lda_proba(Xca, model), lda_proba(Xte, model)
    out = {"item": "185-conformal-sets-cell-type-annotation", "seed": seed, "alpha": alpha,
           "target_coverage": 1 - alpha,
           "top1_accuracy": _r(np.mean(Pte.argmax(1) == yte))}
    for method in ("lac", "aps"):
        q = calibrate(Pca, yca, alpha, method)
        sets = prediction_sets(Pte, q, method)
        res = summarise(sets, yte)
        res = {k: _r(v) for k, v in res.items()}
        res["mean_set_size_by_true_type"] = [_r(sets[yte == k].sum(1).mean(), 3) for k in range(len(MU))]
        out[method] = res
    # a useless classifier: random probabilities. Coverage still holds; sets get large.
    Prand = np.random.default_rng(seed + 1).dirichlet(np.ones(len(MU)), size=len(yca) + len(yte))
    q = calibrate(Prand[:len(yca)], yca, alpha)
    res = summarise(prediction_sets(Prand[len(yca):], q), yte)
    out["random_probabilities_lac"] = {k: _r(v) for k, v in res.items()}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
