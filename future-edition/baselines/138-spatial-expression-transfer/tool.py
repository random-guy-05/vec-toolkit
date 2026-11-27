"""Toolkit 138: transferring labels and expression from a reference 3D stage onto a new geometry.

T2-style building block: you have (or predicted) the cell positions of a target stage and
a measured spatial reference at a nearby stage. Fill the target positions with types and
expression by kNN in normalised coordinates, then optionally add a temporal shift per type.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import devsim as ds  # noqa: E402


def normalise(pos, mode="rms"):
    """Centre on the centroid; 'rms' divides by the RMS radius, 'axis' by per-axis sd,
    'raw' returns the coordinates unchanged."""
    pos = np.asarray(pos, float)
    if mode == "raw":
        return pos
    c = pos - pos.mean(0)
    if mode == "rms":
        return c / np.sqrt((c ** 2).sum(1).mean())
    if mode == "axis":
        return c / c.std(0)
    raise ValueError(mode)


def knn_transfer(ref_pos, ref_labels, ref_X, tgt_pos, k=10, mode="rms", K=None, shift=None):
    """Return (labels, X) for the target positions.

    labels: majority vote of the k nearest reference cells (ties -> lowest label).
    X: mean of the neighbours' expression, plus shift[label] if a (K, G) shift is given."""
    K = int(ref_labels.max()) + 1 if K is None else K
    R, T = normalise(ref_pos, mode), normalise(tgt_pos, mode)
    D = ds.sqdist(T, R)
    nn = np.argpartition(D, k - 1, axis=1)[:, :k] if k < D.shape[1] else np.argsort(D, axis=1)
    votes = np.zeros((len(T), K))
    np.add.at(votes, (np.repeat(np.arange(len(T)), k), ref_labels[nn].ravel()), 1)
    labels = votes.argmax(1)
    X = ref_X[nn].mean(1)
    if shift is not None:
        X = X + shift[labels]
    return labels, X


def random_transfer(ref_labels, ref_X, n, rng):
    idx = rng.integers(0, len(ref_labels), n)
    return ref_labels[idx], ref_X[idx]


def evaluate(labels, X, truth_labels, truth_X, truth_mean):
    return {
        "label_accuracy": round(float((labels == truth_labels).mean()), 4),
        "expr_rmse_vs_cells": round(float(np.sqrt(((X - truth_X) ** 2).mean())), 4),
        "expr_rmse_vs_noise_free_mean": round(float(np.sqrt(((X - truth_mean) ** 2).mean())), 4),
    }


def scenario(seed, growth=0.25, t0=1.0, t1=2.0, n_ref=1500, n_tgt=1000, ks=(1, 10, 300)):
    rng = np.random.default_rng(seed)
    w = ds.make_world(seed, growth=growth)
    rp, rl, rX = ds.sample_spatial(w, t0, n_ref, rng)
    tp, tl, tX = ds.sample_spatial(w, t1, n_tgt, rng)
    ap = tp[:, 0] / (2 * np.exp(w.growth * t1))
    t_mean = ds.type_means(w, t1)[tl] + w.grad[None, :] * ap[:, None]
    shift = ds.type_means(w, t1) - ds.type_means(w, t0)  # e.g. from a scRNA type-mean trend
    res = {}
    for k in ks:
        res[f"rms_k{k}"] = evaluate(*knn_transfer(rp, rl, rX, tp, k, "rms", w.K), tl, tX, t_mean)
    res["raw_k10"] = evaluate(*knn_transfer(rp, rl, rX, tp, 10, "raw", w.K), tl, tX, t_mean)
    res["rms_k10_plus_type_shift"] = evaluate(*knn_transfer(rp, rl, rX, tp, 10, "rms", w.K, shift), tl, tX, t_mean)
    res["random_type_blind"] = evaluate(*random_transfer(rl, rX, n_tgt, rng), tl, tX, t_mean)
    return res


def run(seed=7):
    main = scenario(seed)
    growth_sweep = {}
    for g in (0.0, 0.25, 0.5, 1.0):
        r = scenario(seed, growth=g, ks=(10,))
        growth_sweep[f"growth={g}"] = {
            "size_ratio_t1_over_t0": round(float(np.exp(g)), 3),
            "rms_k10_accuracy": r["rms_k10"]["label_accuracy"],
            "raw_k10_accuracy": r["raw_k10"]["label_accuracy"],
        }
    return {"item": "138-spatial-expression-transfer", "seed": seed,
            "main_scenario_growth_0.25": main, "growth_sweep": growth_sweep}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    print(json.dumps(run(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
