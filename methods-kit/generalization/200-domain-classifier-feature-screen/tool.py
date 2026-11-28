#!/usr/bin/env python3
"""Audit whether individual features reveal a binary acquisition batch."""

import argparse
import json

import numpy as np


def _class_means(x, labels):
    classes, code = np.unique(labels, return_inverse=True)
    if len(classes) != 2:
        raise ValueError("exactly two labels are required")
    return classes, np.vstack([x[code == i].mean(axis=0) for i in range(2)])


def _balanced_accuracy(positive, labels, classes):
    keep_negative, keep_positive = (labels == label for label in classes)
    if not (keep_negative.any() and keep_positive.any()):
        raise ValueError("holdout data must contain both labels")
    return 0.5 * ((~positive[keep_negative]).mean(axis=0) + positive[keep_positive].mean(axis=0))


def feature_screen(train, batch_train, validation, batch_validation, cutoff=0.7):
    """Fit a one-feature nearest-centroid batch classifier per feature."""
    train, validation = np.asarray(train, dtype=float), np.asarray(validation, dtype=float)
    batch_train, batch_validation = np.asarray(batch_train), np.asarray(batch_validation)
    if not 0.5 < cutoff <= 1:
        raise ValueError("cutoff must be above chance and at most one")
    classes, centers = _class_means(train, batch_train)
    deltas = centers[1] - centers[0]
    # The second batch is predicted on its side of the midpoint.
    positive = (validation - centers.mean(axis=0)) * deltas > 0
    accuracy = _balanced_accuracy(positive, batch_validation, classes)
    return accuracy, accuracy >= cutoff


def joint_accuracy(train, labels_train, query, labels_query):
    """Measure balanced accuracy of a simple multivariable audit classifier."""
    if train.shape[1] == 0:
        return 0.5
    classes, centers = _class_means(train, labels_train)
    variance = np.maximum(train.var(axis=0), 1e-12)
    direction = (centers[1] - centers[0]) / variance
    positive = (query - centers.mean(axis=0)) @ direction > 0
    return float(_balanced_accuracy(positive, labels_query, classes))


def _sample(rng, size, confounded):
    batch = rng.integers(0, 2, size)
    state = (rng.random(size) < (0.15 + 0.7 * batch)).astype(int) if confounded else rng.integers(0, 2, size)
    features = rng.normal(size=(size, 10))
    features[:, :3] += 2.6 * batch[:, None]
    features[:, 3:6] += 2.6 * state[:, None]
    return features, batch, state


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    results = {}
    for name, confounded in (("balanced_design", False), ("confounded_design", True)):
        train, bt, st = _sample(rng, 480, confounded)
        val, bv, _ = _sample(rng, 380, confounded)
        test, bq, sq = _sample(rng, 550, confounded)
        acc, drop = feature_screen(train, bt, val, bv)
        results[name] = {"batch_accuracy_by_feature": np.round(acc, 3).tolist(),
                         "flagged_features": np.flatnonzero(drop).tolist(),
                         "batch_accuracy_before": round(joint_accuracy(train, bt, test, bq), 3),
                         "batch_accuracy_after": round(joint_accuracy(train[:, ~drop], bt, test[:, ~drop], bq), 3),
                         "cell_state_accuracy_before": round(joint_accuracy(train, st, test, sq), 3),
                         "cell_state_accuracy_after": round(joint_accuracy(train[:, ~drop], st, test[:, ~drop], sq), 3)}
    return {"item": "200-domain-classifier-feature-screen", "seed": seed, "cutoff": 0.7,
            "technical_features": [0, 1, 2], "biological_features": [3, 4, 5], "results": results}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
