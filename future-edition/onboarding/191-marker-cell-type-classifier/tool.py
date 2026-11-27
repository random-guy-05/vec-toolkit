"""Toolkit 191: a marker-gene cell-type classifier, and when it fails.

Labelling cells by a few known marker genes is usually the first thing a
newcomer does with a predicted or measured embryo. This tool implements the
standard recipe (normalise, log, z-score per gene, average the z-scores of
each type's markers, take the best type, leave cells unassigned below a
threshold) and measures on synthetic data how accuracy depends on the number
of markers per type and on counts per cell, and what happens to a cell type
that has no markers in your list.
"""
import argparse
import json

import numpy as np


def _r(x, d=3):
    return float(round(float(x), d))


def simulate(rng, n_types=5, n_genes=200, markers_per_type=5, n_cells=1500,
             depth=500.0, marker_fold=6.0, novel_type=True):
    """Return X, labels (novel type = n_types), markers {type: gene indices}."""
    k = n_types + (1 if novel_type else 0)
    base = rng.lognormal(0, 1.0, n_genes)
    prof = np.tile(base, (k, 1))
    markers = {}
    for t in range(n_types):
        g = np.arange(t * markers_per_type, (t + 1) * markers_per_type)
        prof[t, g] *= marker_fold
        markers[t] = g
    if novel_type:  # its own genes, outside every marker list
        prof[n_types, n_types * markers_per_type:(n_types + 1) * markers_per_type] *= marker_fold
    prof = prof / prof.sum(1, keepdims=True)
    labels = rng.integers(0, k, n_cells)
    lib = rng.lognormal(np.log(depth), 0.3, n_cells)
    X = rng.poisson(prof[labels] * lib[:, None])
    return X, labels, markers


def marker_scores(X, markers):
    X = np.asarray(X, float)
    L = np.log1p(1e4 * X / np.maximum(X.sum(1, keepdims=True), 1.0))
    Z = (L - L.mean(0)) / (L.std(0) + 1e-9)
    types = sorted(markers)
    return np.column_stack([Z[:, markers[t]].mean(1) for t in types]), types


def classify(X, markers, min_score=0.5):
    """Return labels; -1 = unassigned (best marker score below min_score)."""
    S, types = marker_scores(X, markers)
    best = np.argmax(S, 1)
    lab = np.array(types)[best]
    lab[S[np.arange(len(best)), best] < min_score] = -1
    return lab


def evaluate(X, labels, markers, min_score=0.5):
    pred = classify(X, markers, min_score)
    known = np.isin(labels, list(markers))
    return {"accuracy_known_types": float(np.mean(pred[known] == labels[known])),
            "unassigned_known": float(np.mean(pred[known] == -1)),
            "novel_left_unassigned": float(np.mean(pred[~known] == -1)) if (~known).any() else None}


def run(seed):
    rng = np.random.default_rng(seed)
    X, lab, mk = simulate(rng, markers_per_type=5, depth=200)
    by_markers = {}
    for m in (1, 2, 3, 5):
        sub = {t: g[:m] for t, g in mk.items()}
        by_markers[str(m)] = _r(evaluate(X, lab, sub)["accuracy_known_types"])
    by_depth = {}
    for d in (50, 200, 1000):
        Xd, ld, mkd = simulate(np.random.default_rng(seed + d), depth=d)
        by_depth[str(d)] = _r(evaluate(Xd, ld, mkd)["accuracy_known_types"])
    thr = {}
    for t in (0.0, 0.5, 1.0):
        e = evaluate(X, lab, mk, min_score=t)
        thr[str(t)] = {k: _r(v) for k, v in e.items()}
    return {"seed": seed,
            "accuracy_vs_markers_per_type(depth_200)": by_markers,
            "accuracy_vs_counts_per_cell(5_markers)": by_depth,
            "threshold_tradeoff(5_markers,depth_200)": thr}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
