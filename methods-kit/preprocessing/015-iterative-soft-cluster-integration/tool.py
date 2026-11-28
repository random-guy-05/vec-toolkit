#!/usr/bin/env python3
"""Methods Kit 015: iterative soft-cluster batch integration (the Harmony idea).

Work in a low-dimensional embedding (PCs). Alternate two steps:
  1. Soft k-means on unit-normalised cells, with a diversity penalty that lowers a
     cell's assignment to clusters already over-full of its own batch.
  2. In every cluster, a ridge regression of the embedding on batch indicators,
     weighted by the soft assignments; the batch part of each cluster's fit is
     subtracted from the original embedding in proportion to membership.
Because the correction is estimated per cluster, it does not need equal cell-type
composition across batches, and different cell types can get different batch vectors.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def _unit(Z):
    return Z / np.linalg.norm(Z, axis=1, keepdims=True)


def _onehot(batch, n_batches=None):
    batch = np.asarray(batch)
    B = n_batches or int(batch.max()) + 1
    return (batch[None, :] == np.arange(B)[:, None]).astype(float)       # (B, N)


def kmeans_init(Zc, K, rng, n_iter=10):
    """k-means++ seeding and a few Lloyd steps on unit vectors; returns unit centroids (K, d)."""
    Y = [Zc[rng.integers(len(Zc))]]
    for _ in range(K - 1):
        d2 = np.min(((Zc[:, None, :] - np.array(Y)[None]) ** 2).sum(2), 1)
        Y.append(Zc[rng.choice(len(Zc), p=d2 / d2.sum())])
    Y = np.array(Y)
    for _ in range(n_iter):
        lab = np.argmax(Zc @ Y.T, 1)
        Y = np.array([Zc[lab == k].mean(0) if np.any(lab == k) else Y[k] for k in range(K)])
        Y = _unit(Y)
    return Y


def soft_cluster(Zc, Y, Phi, R=None, theta=2.0, sigma=0.1, n_iter=5, block=0.05, rng=None):
    """Soft k-means with the diversity penalty. Zc: (N, d) unit rows; Y: (K, d) unit; Phi: (B, N).

    R[k, i] ∝ exp(-2 (1 - y_k . z_i) / sigma) * ((E[k, b_i] + 1) / (O[k, b_i] + 1)) ** theta,
    with O[k, b] = sum of R over cells of batch b and E[k, b] = (sum_i R[k, i]) * Pr(b).
    As in Harmony, cells are updated in random blocks (a `block` fraction at a time); a block's
    own assignments are removed from O and E before it is updated, so the counts stay consistent.
    Returns R (K, N) with columns summing to 1, and the updated unit centroids.
    """
    rng = rng or np.random.default_rng(0)
    N = Zc.shape[0]
    pr_b = Phi.sum(1) / N
    if R is None:
        logd = -2.0 * (1.0 - Zc @ Y.T).T / sigma
        R = np.exp(logd - logd.max(0))
        R /= R.sum(0)
    R = R.copy()
    bsize = max(1, int(block * N))
    for _ in range(n_iter):
        Y = _unit(R @ Zc)
        logd = -2.0 * (1.0 - Zc @ Y.T).T / sigma                            # (K, N)
        O = R @ Phi.T                                                       # (K, B)
        E = R.sum(1, keepdims=True) * pr_b[None, :]
        order = rng.permutation(N)
        for s in range(0, N, bsize):
            idx = order[s:s + bsize]
            O -= R[:, idx] @ Phi[:, idx].T
            E -= R[:, idx].sum(1, keepdims=True) * pr_b[None, :]
            L = logd[:, idx] + theta * (np.log(E + 1.0) - np.log(O + 1.0)) @ Phi[:, idx]
            Rb = np.exp(L - L.max(0))
            R[:, idx] = Rb / Rb.sum(0)
            O += R[:, idx] @ Phi[:, idx].T
            E += R[:, idx].sum(1, keepdims=True) * pr_b[None, :]
    return R, _unit(R @ Zc)


def moe_correct(Z, R, Phi, lam=1.0):
    """Mixture-of-experts linear correction.

    For each cluster k, with design Phi1 = [1; Phi] (B+1, N) and weights R[k]:
        W_k = (Phi1 diag(R_k) Phi1^T + diag(0, lam, ..., lam))^-1 Phi1 diag(R_k) Z
    The intercept row is kept (it is the biology); the batch rows are removed:
        Z_corr = Z - sum_k (W_k[1:]^T Phi * R_k)^T
    """
    N = Z.shape[0]
    Phi1 = np.vstack([np.ones((1, N)), Phi])
    ridge = np.diag(np.r_[0.0, np.full(Phi.shape[0], lam)])
    Zc = Z.copy()
    for k in range(R.shape[0]):
        PR = Phi1 * R[k][None, :]
        W = np.linalg.solve(PR @ Phi1.T + ridge, PR @ Z)
        W[0] = 0.0
        Zc -= (PR.T @ W)
    return Zc


def harmony(Z, batch, K=None, theta=2.0, sigma=0.1, lam=1.0, n_rounds=10, seed=0, tol=1e-4):
    """Integrate an embedding Z (N, d) over batch labels. Returns the corrected embedding (N, d)."""
    Z = np.asarray(Z, float)
    Phi = _onehot(batch)
    N = len(Z)
    K = K or int(min(round(N / 30), 100))
    rng = np.random.default_rng(seed)
    Zcorr = Z.copy()
    Y = kmeans_init(_unit(Zcorr), K, rng)
    R = None
    for _ in range(n_rounds):
        R, Y = soft_cluster(_unit(Zcorr), Y, Phi, R, theta, sigma, rng=rng)
        new = moe_correct(Z, R, Phi, lam)                                  # always correct the ORIGINAL embedding
        step = np.linalg.norm(new - Zcorr) / np.linalg.norm(Zcorr)
        Zcorr = new
        if step < tol:
            break
    return Zcorr


def mean_centre_batches(Z, batch):
    """Baseline: move every batch to the overall mean (one shift per batch)."""
    Zc = Z.copy()
    for b in np.unique(batch):
        Zc[batch == b] += Z.mean(0) - Z[batch == b].mean(0)
    return Zc


def simulate(seed, n_per_batch=(400, 400, 400), d=10, shift_size=5.0, type_specific=0.6):
    """Embedding of 4 cell types in 3 batches with different compositions.

    Each batch adds a shift (norm about `shift_size`) plus a type-specific part with sd `type_specific`,
    so the batch vector is not the same for every type. Returns Z, batch, typ, truth.
    """
    rng = np.random.default_rng(seed)
    comps = np.array([[0.55, 0.25, 0.15, 0.05], [0.10, 0.30, 0.30, 0.30], [0.25, 0.10, 0.25, 0.40]])
    centres = rng.normal(0, 1, (4, d))
    centres = 6.0 * _unit(centres - centres.mean(0))
    shift = rng.normal(0, shift_size / np.sqrt(d), (3, d))
    tshift = rng.normal(0, type_specific / np.sqrt(d), (3, 4, d))
    batch = np.repeat(np.arange(3), n_per_batch)
    typ = np.concatenate([rng.choice(4, n, p=comps[b]) for b, n in enumerate(n_per_batch)])
    truth = centres[typ] + rng.normal(0, 0.7, (len(typ), d))
    Z = truth + shift[batch] + tshift[batch, typ]
    return Z, batch, typ, truth


def batch_gap(Z, batch, typ):
    """Mean over types of the mean pairwise distance between that type's batch centroids."""
    gaps = []
    for t in np.unique(typ):
        cen = [Z[(typ == t) & (batch == b)].mean(0) for b in np.unique(batch) if np.any((typ == t) & (batch == b))]
        cen = np.array(cen)
        gaps.append(np.mean([np.linalg.norm(cen[i] - cen[j]) for i in range(len(cen)) for j in range(i + 1, len(cen))]))
    return float(np.mean(gaps))


def knn_stats(Z, batch, typ, k=15):
    """kNN type purity and normalised batch entropy of the neighbourhoods (1 = perfectly mixed)."""
    D = ((Z[:, None, :] - Z[None, :, :]) ** 2).sum(2)
    np.fill_diagonal(D, np.inf)
    nn = np.argpartition(D, k, 1)[:, :k]
    purity = float((typ[nn] == typ[:, None]).mean())
    B = int(batch.max()) + 1
    ents = []
    for t in np.unique(typ):
        m = typ == t
        expected = np.bincount(batch[m], minlength=B) / m.sum()           # the type's own batch mix
        p = np.stack([(batch[nn[m]] == b).mean(1) for b in range(B)], 1)
        h = -(np.where(p > 0, p * np.log(np.where(p > 0, p, 1)), 0)).sum(1)
        hmax = -(expected[expected > 0] * np.log(expected[expected > 0])).sum()
        ents.append(h.mean() / hmax)
    return purity, float(np.mean(ents))


def _summ(V, batch, typ):
    pur, ent = knn_stats(V, batch, typ)
    return {"type_batch_gap": _r(batch_gap(V, batch, typ), 3), "knn_type_purity": _r(pur, 3),
            "knn_batch_entropy": _r(ent, 3)}


def run_demo(seed=7):
    Z, batch, typ, truth = simulate(seed)
    out = {"item": "015-iterative-soft-cluster-integration", "seed": seed,
           "cells": int(len(Z)), "batches": 3, "types": 4,
           "batch_free_truth_type_batch_gap": _r(batch_gap(truth, batch, typ), 3)}
    variants = {"uncorrected": Z, "batch_mean_centring": mean_centre_batches(Z, batch),
                "harmony_theta0": harmony(Z, batch, theta=0.0, seed=seed),
                "harmony_theta2": harmony(Z, batch, theta=2.0, seed=seed)}
    out["moderate_batch_effect"] = {name: _summ(V, batch, typ) for name, V in variants.items()}
    Z8, b8, t8, _ = simulate(seed, shift_size=8.0)
    out["large_batch_effect"] = {"uncorrected": _summ(Z8, b8, t8),
                                 "harmony_theta2": _summ(harmony(Z8, b8, theta=2.0, seed=seed), b8, t8)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
