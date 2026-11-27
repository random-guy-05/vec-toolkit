#!/usr/bin/env python3
"""Toolkit 117: is the prediction a mirror image? A frame-free chirality test.

A mirrored embryo has exactly the same pairwise cell distances as the
original, so every metric built only from distances (D2 shape distribution,
radius-neighbourhood composition, variograms, Moran's I) gives the same value
for a prediction and for its mirror image. Left-right asymmetry is real
biology (for example the direction of heart looping), so you need a separate
check. This item uses a pseudoscalar: take the centroids of three labelled
populations (cell types, or cells weighted by three genes) relative to the
overall centroid, and compute

    chi = det[a, b, c] / (|a| |b| |c|),   in [-1, 1].

chi does not change under rotation, translation, uniform scaling or cell
reordering, and it changes sign under any reflection. No alignment and no
cell correspondence are needed. A cell bootstrap gives a confidence interval;
when it contains 0 the configuration is too close to planar (or the sample
too small) to decide, and the tool says so instead of guessing.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def random_rotation(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q * np.sign(np.diag(r))
    if np.linalg.det(q) < 0:
        q[:, 0] = -q[:, 0]
    return q


def ellipsoid_cloud(rng, n, axes=(300.0, 200.0, 150.0)):
    u = rng.normal(size=(n, 3))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    r = rng.random(n) ** (1 / 3)
    return u * r[:, None] * np.asarray(axes)


def one_hot(labels, fields):
    """(n, len(fields)) weights from integer labels, one column per field."""
    labels = np.asarray(labels)
    return np.column_stack([(labels == f).astype(float) for f in fields])


def chirality_index(X, W):
    """chi = det[a, b, c] / (|a||b||c|) with a, b, c the W-weighted centroids
    of three fields minus the overall centroid. X: (n, 3); W: (n, 3)
    non-negative weights (one-hot cell types or expression). Field order
    matters: swapping two fields flips the sign, so use the same order for
    reference and prediction."""
    X = np.asarray(X, float)
    W = np.asarray(W, float)
    c0 = X.mean(0)
    C = (W.T @ X) / W.sum(0)[:, None] - c0
    return float(np.linalg.det(C) / np.prod(np.linalg.norm(C, axis=1)))


def bootstrap_chirality(X, W, n_boot=300, seed=0, level=0.95):
    """Cell bootstrap of chi. Returns (chi, lo, hi)."""
    X = np.asarray(X, float)
    W = np.asarray(W, float)
    rng = np.random.default_rng(seed)
    n = len(X)
    vals = np.empty(n_boot)
    for b in range(n_boot):
        idx = rng.integers(0, n, n)
        vals[b] = chirality_index(X[idx], W[idx])
    a = (1 - level) / 2
    return chirality_index(X, W), float(np.quantile(vals, a)), float(np.quantile(vals, 1 - a))


def handedness_call(ref, pred):
    """ref, pred: (chi, lo, hi) tuples. Returns 'same', 'mirrored' or
    'undecided' (either interval contains 0)."""
    if ref[1] <= 0 <= ref[2] or pred[1] <= 0 <= pred[2]:
        return "undecided"
    return "same" if np.sign(ref[0]) == np.sign(pred[0]) else "mirrored"


def asymmetric_organ(rng, n, centres, spread=60.0):
    """Toy organ: cells in an ellipsoid; cell type = nearest of the given type
    centres (after jittering positions by `spread`), type 0 = background
    for cells far from every centre."""
    X = ellipsoid_cloud(rng, n)
    C = np.asarray(centres, float)
    Xj = X + rng.normal(0, spread, X.shape)
    d = np.linalg.norm(Xj[:, None, :] - C[None], axis=2)
    lab = np.argmin(d, axis=1) + 1
    lab[d.min(1) > 140.0] = 0
    return X, lab


def d2_w1(A, B, seed=0, n_pairs=30000, q=200):
    """W1 between sampled pair-distance distributions (illustrative D2-style)."""
    out = []
    for Z in (A, B):
        rng = np.random.default_rng(seed)
        i, j = rng.integers(0, len(Z), n_pairs), rng.integers(0, len(Z), n_pairs)
        m = i != j
        out.append(np.quantile(np.linalg.norm(Z[i[m]] - Z[j[m]], axis=1), (np.arange(q) + 0.5) / q))
    return float(np.mean(np.abs(out[0] - out[1])))


def neighbourhood_composition(X, labels, n_types, r):
    """Mean type fractions among neighbours within r, per centre type (K, K).
    Distance-only, so it is mirror-invariant."""
    X = np.asarray(X, float)
    sq = (X ** 2).sum(1)
    K = np.zeros((n_types, n_types))
    cnt = np.zeros(n_types)
    for s in range(0, len(X), 1024):
        d2 = sq[s:s + 1024, None] + sq[None, :] - 2 * X[s:s + 1024] @ X.T
        A = (d2 <= r * r).astype(float)
        A[np.arange(len(A)), np.arange(s, s + len(A))] = 0
        F = A @ one_hot(labels, range(n_types))
        tot = F.sum(1, keepdims=True)
        ok = tot[:, 0] > 0
        F = F[ok] / tot[ok]
        lab = labels[s:s + 1024][ok]
        np.add.at(K, lab, F)
        np.add.at(cnt, lab, 1)
    return K / np.maximum(cnt, 1)[:, None]


MIRROR = np.diag([1.0, -1.0, 1.0])
STRONG = [(170.0, 0.0, 0.0), (-60.0, 140.0, 0.0), (0.0, -40.0, 110.0)]
WEAK = [(170.0, 0.0, 0.0), (-60.0, 140.0, 0.0), (0.0, -40.0, 12.0)]


def graded_genes(X, directions, length=15000.0):
    """Three non-negative genes, each rising along one anatomical direction."""
    return np.column_stack([np.exp((X @ np.asarray(v)) / length) for v in directions])


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n = 6000
    X, lab = asymmetric_organ(rng, n, STRONG)
    W = one_hot(lab, (1, 2, 3))
    ref = bootstrap_chirality(X, W, seed=seed)

    # prediction: new cells, same anatomy, arbitrary proper frame
    Xp0, labp = asymmetric_organ(rng, n, STRONG)
    Xp = Xp0 @ random_rotation(rng).T * 1.07 + np.array([300.0, -80.0, 25.0])
    Xm = Xp @ MIRROR.T
    Wp = one_hot(labp, (1, 2, 3))
    same = bootstrap_chirality(Xp, Wp, seed=seed)
    mirr = bootstrap_chirality(Xm, Wp, seed=seed)
    Kt = neighbourhood_composition(X, lab, 4, 30.0)
    Kp = neighbourhood_composition(Xp / 1.07, labp, 4, 30.0)
    Km = neighbourhood_composition(Xm / 1.07, labp, 4, 30.0)
    strong = {
        "reference": {"chi": _r(ref[0]), "ci95": [_r(ref[1]), _r(ref[2])]},
        "prediction_same_hand": {"chi": _r(same[0]), "ci95": [_r(same[1]), _r(same[2])],
                                 "call": handedness_call(ref, same)},
        "prediction_mirrored": {"chi": _r(mirr[0]), "ci95": [_r(mirr[1]), _r(mirr[2])],
                                "call": handedness_call(ref, mirr)},
        "distance_only_metrics_cannot_tell": {
            "d2_w1_truth_vs_same_um": _r(d2_w1(X, Xp / 1.07, seed), 4),
            "d2_w1_truth_vs_mirrored_um": _r(d2_w1(X, Xm / 1.07, seed), 4),
            "nbhd_L1_truth_vs_same": _r(np.abs(Kt - Kp).sum(), 6),
            "nbhd_L1_truth_vs_mirrored": _r(np.abs(Kt - Km).sum(), 6),
        },
    }

    # gene-weighted version: three graded genes instead of cell-type labels
    G, Gp = graded_genes(X, STRONG), graded_genes(Xp0, STRONG)
    gref = bootstrap_chirality(X, G, seed=seed)
    gs = bootstrap_chirality(Xp, Gp, seed=seed)
    gm = bootstrap_chirality(Xm, Gp, seed=seed)
    genes = {"reference_chi": _r(gref[0]),
             "same_hand": {"chi": _r(gs[0]), "call": handedness_call(gref, gs)},
             "mirrored": {"chi": _r(gm[0]), "call": handedness_call(gref, gm)}}

    # calls vs sample size for a weak (nearly planar) anatomy; half the
    # predictions are mirrored
    rates = {}
    for m in (300, 1000, 3000, 10000):
        rrng = np.random.default_rng(seed * 1000 + m)
        Xr, lr = asymmetric_organ(rrng, 20000, WEAK)
        rr = bootstrap_chirality(Xr, one_hot(lr, (1, 2, 3)), n_boot=200, seed=seed)
        tally = {"correct": 0, "wrong": 0, "undecided": 0}
        for t in range(12):
            Xq, lq = asymmetric_organ(rrng, m, WEAK)
            truth = "mirrored" if t % 2 else "same"
            if t % 2:
                Xq = Xq @ MIRROR.T
            pq = bootstrap_chirality(Xq @ random_rotation(rrng).T, one_hot(lq, (1, 2, 3)), n_boot=200, seed=t)
            c = handedness_call(rr, pq)
            tally["undecided" if c == "undecided" else ("correct" if c == truth else "wrong")] += 1
        tally["reference_chi"] = _r(rr[0])
        rates[str(m)] = tally
    return {"item": "117-chirality-check", "seed": seed, "n_cells": n,
            "strong_asymmetry": strong, "gene_weighted": genes,
            "weak_asymmetry_calls_out_of_12": rates}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
