#!/usr/bin/env python3
"""Methods Kit 196: few-shot annotation with class prototypes.

A new cell type often arrives with only a handful of labelled cells. A
prototype classifier needs nothing more: average the k labelled "support"
cells of each type into a prototype, and label every other cell by its
nearest prototype (a softmax over negative squared distances gives
probabilities). What makes this work is the space the distances are taken
in. Here the space is learned once from *base* cell types that have plenty
of labels: their pooled within-type covariance tells which gene directions
are shared nuisance (cell cycle, depth, stress) and which carry identity.
Whitening by it is a minimal stand-in for the learned embedding of
prototypical networks.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def prototypes(Z, y, classes):
    """Mean of the support cells of each class: (len(classes), d)."""
    return np.array([Z[y == c].mean(0) for c in classes])


def proto_proba(Z, P, temperature=1.0):
    """Softmax over -||z - p_c||^2 / temperature: (n, n_classes)."""
    d2 = (Z ** 2).sum(1)[:, None] - 2 * Z @ P.T + (P ** 2).sum(1)[None, :]
    lg = -d2 / temperature
    lg -= lg.max(1, keepdims=True)
    e = np.exp(lg)
    return e / e.sum(1, keepdims=True)


def fit_metric(X_base, y_base, shrink=0.05):
    """Whitening map learned from base types only.

    W = Sw^(-1/2), where Sw is the pooled within-type covariance of the base
    cells, shrunk toward its average variance (shrink in [0, 1]; use more
    shrinkage when there are few base cells per gene). Returns (mean, W):
    embed with (X - mean) @ W.
    """
    X = np.asarray(X_base, float)
    mean = X.mean(0)
    R = np.vstack([X[y_base == c] - X[y_base == c].mean(0) for c in np.unique(y_base)])
    Sw = R.T @ R / (len(R) - len(np.unique(y_base)))
    d = Sw.shape[0]
    Sw = (1 - shrink) * Sw + shrink * np.trace(Sw) / d * np.eye(d)
    w, V = np.linalg.eigh(Sw)
    return mean, (V / np.sqrt(w)) @ V.T


def embed(X, metric):
    mean, W = metric
    return (np.asarray(X, float) - mean) @ W


def episode(rng, X, y, classes, k, n_query=30, metric=None):
    """One N-way k-shot episode on the given classes. Returns query accuracy."""
    Z = X if metric is None else embed(X, metric)
    sup, qry = [], []
    for c in classes:
        idx = rng.permutation(np.nonzero(y == c)[0])
        sup.append(idx[:k])
        qry.append(idx[k:k + n_query])
    sup, qry = np.concatenate(sup), np.concatenate(qry)
    P = prototypes(Z[sup], y[sup], classes)
    pred = np.asarray(classes)[proto_proba(Z[qry], P).argmax(1)]
    return float(np.mean(pred == y[qry]))


def make_atlas(rng, n_base=10, n_novel=5, d=40, n_per=150, nuisance_dims=6, nuisance_sd=3.0, signal_sd=0.6):
    """Cell types differ by small identity effects in every gene; all types
    share a few strong nuisance programmes (high-variance directions within
    each type). Types 0..n_base-1 are base types, the rest are novel."""
    K = n_base + n_novel
    mu = rng.normal(0, signal_sd, (K, d))
    L, _ = np.linalg.qr(rng.normal(size=(d, nuisance_dims)))
    y = np.repeat(np.arange(K), n_per)
    X = mu[y] + rng.normal(size=(len(y), d)) + nuisance_sd * rng.normal(size=(len(y), nuisance_dims)) @ L.T
    return X, y, np.arange(n_base), np.arange(n_base, K)


def compare(seed, shots=(1, 3, 5, 10, 20), episodes=40, **kw):
    rng = np.random.default_rng(seed)
    X, y, base, novel = make_atlas(rng, **kw)
    isb = np.isin(y, base)
    metric = fit_metric(X[isb], y[isb])
    out = {"euclidean": [], "base_type_whitening": []}
    for k in shots:
        er = np.random.default_rng([seed, k])
        out["euclidean"].append(np.mean([episode(er, X, y, novel, k) for _ in range(episodes)]))
        er = np.random.default_rng([seed, k])                     # same episodes for both spaces
        out["base_type_whitening"].append(np.mean([episode(er, X, y, novel, k, metric=metric) for _ in range(episodes)]))
    return {m: np.array(v) for m, v in out.items()}


def run_demo(seed=7):
    shots = (1, 3, 5, 10, 20)
    res = compare(seed, shots)
    flat = compare(seed, shots, nuisance_sd=0.0)
    return {"item": "196-few-shot-annotation-prototypes", "seed": seed,
            "setup": "10 base types with 150 labelled cells each; 5 novel types; 40 genes; 6 shared nuisance programmes",
            "episodes": "5-way, 30 query cells per type, 40 episodes per shot count",
            "chance_accuracy": 0.2, "shots": list(shots),
            "novel_type_accuracy_euclidean": [_r(v, 3) for v in res["euclidean"]],
            "novel_type_accuracy_base_type_whitening": [_r(v, 3) for v in res["base_type_whitening"]],
            "without_nuisance_programmes": {
                "euclidean": [_r(v, 3) for v in flat["euclidean"]],
                "base_type_whitening": [_r(v, 3) for v in flat["base_type_whitening"]]}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
