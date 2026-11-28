#!/usr/bin/env python3
"""Methods Kit 014: mutual-nearest-neighbour (MNN) batch correction.

Two batches measure the same kinds of cells, but every cell in batch 2 is shifted
by a batch vector that changes slowly across expression space. A pair of cells,
one per batch, that are each among the other's k nearest neighbours across the
batch boundary (a mutual nearest neighbour pair) is taken to be the same state;
the difference between them estimates the local batch vector. Pair vectors are
smoothed with a Gaussian kernel and applied to every batch-2 cell.

The item compares MNN with subtracting the global batch mean, which is biased by
exactly the difference in cell-type composition between the batches, and shows
that a type present in only one batch rarely forms MNN pairs.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def cosine_normalise(Y):
    """Scale every cell (row) to unit L2 norm, as Haghverdi et al. do before matching."""
    n = np.linalg.norm(Y, axis=1, keepdims=True)
    return Y / np.where(n > 0, n, 1.0)


def _sqdist(A, B):
    d = (A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2.0 * A @ B.T
    return np.maximum(d, 0.0)


def find_mnn_pairs(A, B, k=20):
    """Index pairs (i in A, j in B) that are mutual k-nearest neighbours across batches.

    A: (n1, d) reference batch, B: (n2, d) batch to correct. Returns an (m, 2) int array.
    """
    D = _sqdist(A, B)
    k1, k2 = min(k, len(B)), min(k, len(A))
    nn_ab = np.argpartition(D, k1 - 1, axis=1)[:, :k1]            # for each A cell, its k nearest B cells
    nn_ba = np.argpartition(D, k2 - 1, axis=0)[:k2, :].T          # for each B cell, its k nearest A cells
    in_ab = np.zeros(D.shape, bool)
    in_ab[np.repeat(np.arange(len(A)), k1), nn_ab.ravel()] = True
    in_ba = np.zeros(D.shape, bool)
    in_ba[nn_ba.ravel(), np.repeat(np.arange(len(B)), k2)] = True
    return np.argwhere(in_ab & in_ba)


def mnn_correct(A, B, k=20, sigma=1.0, pairs=None):
    """Correct batch B onto reference batch A.

    1. Find MNN pairs (i, j). Each pair gives a vector A[i] - B[j].
    2. Average the vectors of each B cell that is in at least one pair.
    3. Every B cell gets a Gaussian-kernel weighted mean of those per-cell vectors,
       with weights exp(-||B[c] - B[j]||^2 / (2 sigma^2)) over the paired cells j.
    Returns (B_corrected, pairs, correction_vectors).
    """
    if pairs is None:
        pairs = find_mnn_pairs(A, B, k)
    if len(pairs) == 0:
        raise ValueError("no mutual nearest neighbour pairs: are any cell states shared?")
    vec = A[pairs[:, 0]] - B[pairs[:, 1]]
    cells = np.unique(pairs[:, 1])
    cnt = np.bincount(pairs[:, 1], minlength=len(B))[cells]
    v_cell = np.stack([np.bincount(pairs[:, 1], weights=vec[:, g], minlength=len(B))[cells]
                       for g in range(B.shape[1])], 1) / cnt[:, None]
    logw = -_sqdist(B, B[cells]) / (2.0 * sigma ** 2)
    w = np.exp(logw - logw.max(1, keepdims=True))                  # stable for cells far from every pair
    corr = (w @ v_cell) / w.sum(1, keepdims=True)
    return B + corr, pairs, corr


def mean_centre_correct(A, B):
    """Baseline: shift B by the difference of batch means."""
    return B + (A.mean(0) - B.mean(0))


def simulate(seed, n_genes=30, n1=600, n2=600, unique_type=True, effect_slope=0.15):
    """Batch 1 is the batch-free truth; batch 2 is truth + b(x), a slowly varying shift.

    Types 0, 1, 2 are shared with compositions (0.6, 0.3, 0.1) and (0.1, 0.3, 0.6); with
    `unique_type`, batch 2 also has a type 3 seen in no batch-1 cell. b(x) = b0 + W x with
    small W, so the batch vector differs between types (not one global shift).
    Returns A, B_obs, B_true, type_A, type_B, centres.
    """
    rng = np.random.default_rng(seed)
    centres = rng.normal(0, 3.0, (4, n_genes))
    p1, p2 = np.array([0.6, 0.3, 0.1, 0.0]), np.array([0.1, 0.3, 0.6, 0.0])
    if unique_type:
        p2 = np.array([0.1, 0.25, 0.5, 0.15])
    t1 = rng.choice(4, n1, p=p1)
    t2 = rng.choice(4, n2, p=p2)
    A = centres[t1] + rng.normal(0, 0.6, (n1, n_genes))
    B_true = centres[t2] + rng.normal(0, 0.6, (n2, n_genes))
    b0 = rng.normal(0, 1.5, n_genes)
    W = rng.normal(0, effect_slope / np.sqrt(n_genes), (n_genes, n_genes))
    B_obs = B_true + b0 + B_true @ W
    return A, B_obs, B_true, t1, t2, centres


def rms_error(B_corr, B_true, mask=None):
    e = ((B_corr - B_true) ** 2).sum(1)
    return float(np.sqrt(e if mask is None else e[mask]).mean())


def shift_recovered(seed, k, sigma=5.0):
    """Constant-shift case: the fraction of the true batch shift that the mean MNN correction recovers."""
    A, B, B_true, *_ = simulate(seed, unique_type=False, effect_slope=0.0)
    b0 = (B - B_true)[0]
    _, _, corr = mnn_correct(A, B, k=k, sigma=sigma)
    return float(-corr.mean(0) @ b0 / (b0 @ b0))


def run_demo(seed=7):
    A, B, B_true, t1, t2, centres = simulate(seed)
    Bc, pairs, _ = mnn_correct(A, B, k=20, sigma=1.0 * np.sqrt(A.shape[1]))
    Bm = mean_centre_correct(A, B)
    shared = t2 < 3
    same_type = float((t1[pairs[:, 0]] == t2[pairs[:, 1]]).mean())
    # closed form for the mean-centring error with a constant shift: the composition-weighted centre difference
    p1 = np.bincount(t1, minlength=4) / len(t1)
    p2 = np.bincount(t2, minlength=4) / len(t2)
    comp_bias = float(np.linalg.norm((p1 - p2) @ centres))

    def res(Z):
        return {"shared_types": _r(rms_error(Z, B_true, shared), 3),
                "unique_type": _r(rms_error(Z, B_true, ~shared), 3)}
    return {"item": "014-mutual-nearest-neighbour-correction", "seed": seed,
            "cells": {"batch1": int(len(A)), "batch2": int(len(B)), "batch2_unique_type": int((~shared).sum())},
            "mnn_pairs": int(len(pairs)),
            "pairs_joining_same_type": _r(same_type, 3),
            "pairs_touching_unique_type": int((t2[pairs[:, 1]] == 3).sum()),
            "mean_distance_to_true_position": {"uncorrected": res(B), "global_mean_shift": res(Bm), "mnn": res(Bc)},
            "composition_term_of_mean_shift_error": _r(comp_bias, 3),
            "unique_type_distance_to_nearest_shared_centre_after_mnn": _r(
                np.sqrt(_sqdist(Bc[~shared].mean(0, keepdims=True), centres[:3])).min(), 2),
            "constant_shift_fraction_recovered_by_k": {str(k): _r(shift_recovered(seed, k), 3) for k in (5, 20, 50)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
