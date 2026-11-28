#!/usr/bin/env python3
"""Methods Kit 090: distance-weighted cell-cell communication scores.

A secreted ligand reaches cells beyond direct contact, with a concentration
that falls off with distance. At steady state a ligand that diffuses with
coefficient D and is removed at rate k decays over a length lambda = sqrt(D/k).
Instead of counting only cells within a fixed contact radius (item 089), every
sender i contributes to receiver j with weight w(d_ij) = exp(-d_ij / lambda).
The signal received by cell j is S_j = sum_i w_ij L_i, and the communication
score from sender type a to receiver type b is the mean of R_j * S_j(a) over
receivers j of type b. If a downstream target gene responds to the signal,
lambda can be estimated by profile least squares. Ligand, receptor and target
names here are invented.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def pairwise_distances(coords):
    diff = coords[:, None, :] - coords[None, :, :]
    return np.sqrt((diff * diff).sum(-1))


def decay_weights(D, length, kernel="exp", cutoff=None, autocrine=False):
    """Weight matrix W[i, j] = w(d_ij) from sender i to receiver j.

    kernel: 'exp' exp(-d / length), 'gauss' exp(-d^2 / (2 length^2)) or
    'step' 1[d <= length] (the contact-radius score of item 089).
    cutoff: set weights beyond this distance to zero (sparsity, speed).
    autocrine: keep the diagonal (a cell signalling to itself).
    """
    if kernel == "exp":
        W = np.exp(-D / length)
    elif kernel == "gauss":
        W = np.exp(-D * D / (2 * length * length))
    elif kernel == "step":
        W = (D <= length).astype(float)
    else:
        raise ValueError("kernel must be 'exp', 'gauss' or 'step'")
    if cutoff is not None:
        W = np.where(D <= cutoff, W, 0.0)
    if not autocrine:
        W = W.copy()
        np.fill_diagonal(W, 0.0)
    return W


def received_signal(W, L, senders=None):
    """S[j, p] = sum_i W[i, j] L[i, p], optionally only over the boolean mask `senders`."""
    if senders is None:
        return W.T @ L
    return W[senders].T @ L[senders]


def communication_scores(W, L, R, types, n_types):
    """(n_types, n_types, n_pairs): score[a, b, p] = mean over receivers j of type b of R[j, p] * S_a[j, p]."""
    P = L.shape[1]
    out = np.zeros((n_types, n_types, P))
    for a in range(n_types):
        Sa = received_signal(W, L, types == a)
        for b in range(n_types):
            m = types == b
            if m.any():
                out[a, b] = (R[m] * Sa[m]).mean(0)
    return out


def permutation_pvalues(W, L, R, types, n_types, n_perm, rng):
    """Permute each cell's (L, R) profile over cells; geometry and types fixed.
    One-sided p = (1 + #{null >= observed}) / (n_perm + 1)."""
    obs = communication_scores(W, L, R, types, n_types)
    ge = np.zeros_like(obs)
    for _ in range(n_perm):
        perm = rng.permutation(len(types))
        ge += communication_scores(W, L[perm], R[perm], types, n_types) >= obs - 1e-12
    return obs, (1 + ge) / (n_perm + 1)


def fit_range(D, ligand, receptor, target, lengths, kernel="exp", senders=None):
    """Profile least squares for the signalling range.

    Model over receiver cells: target = alpha + beta * receptor * S(length) + noise,
    S the signal received from `senders`. Returns (best length, R^2 per length).
    """
    r2 = []
    tc = target - target.mean()
    sst = float(tc @ tc)
    for l in lengths:
        W = decay_weights(D, l, kernel)
        x = receptor * received_signal(W, ligand[:, None], senders)[:, 0]
        X = np.column_stack([np.ones_like(x), x])
        beta = np.linalg.lstsq(X, target, rcond=None)[0]
        res = target - X @ beta
        r2.append(1 - float(res @ res) / sst)
    r2 = np.array(r2)
    return float(lengths[int(np.argmax(r2))]), r2


def synthetic_tissue(n, rng, true_length=0.06, noise=0.3):
    """Unit square; type 0 = sender clusters (two discs), type 1 = receivers, type 2 = bystanders.
    Pair 0 (Lig1-Rec1): ligand in type 0, receptor in type 1; target gene Tgt1 in each cell
    responds to Rec1 * received Lig1 with decay length `true_length`. Pairs 1-3: no structure."""
    xy = rng.random((n, 2))
    d0 = np.minimum(np.hypot(xy[:, 0] - 0.3, xy[:, 1] - 0.35), np.hypot(xy[:, 0] - 0.7, xy[:, 1] - 0.7))
    types = np.where(d0 < 0.08, 0, np.where(rng.random(n) < 0.6, 1, 2))
    P = 4
    L = rng.lognormal(0, 0.4, (n, P))
    R = rng.lognormal(0, 0.4, (n, P))
    L[types == 0, 0] *= 5
    L[types != 0, 0] *= 0.2
    R[types == 1, 0] *= 3
    D = pairwise_distances(xy)
    W = decay_weights(D, true_length)
    S = received_signal(W, L[:, :1], types == 0)[:, 0]
    signal = R[:, 0] * S
    target = 1.0 + signal / signal.std() + rng.normal(0, noise, n)
    return xy, types, L, R, target, D


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    true_length = 0.06
    xy, types, L, R, target, D = synthetic_tissue(1500, rng, true_length)
    senders = types == 0
    lengths = np.round(np.geomspace(0.01, 0.3, 16), 4)
    best_exp, r2_exp = fit_range(D, L[:, 0], R[:, 0], target, lengths, "exp", senders)
    best_step, r2_step = fit_range(D, L[:, 0], R[:, 0], target, lengths, "step", senders)
    out = {"n_cells": len(xy), "n_senders": int(senders.sum()), "n_receivers": int(np.sum(types == 1)),
           "true_decay_length": true_length,
           "range_fit": {"length_grid": [float(v) for v in lengths],
                         "exp_kernel_best_length": best_exp, "exp_kernel_best_R2": _r(r2_exp.max(), 3),
                         "step_kernel_best_radius": best_step, "step_kernel_best_R2": _r(r2_step.max(), 3),
                         "exp_kernel_R2_at_length_0.01": _r(r2_exp[0], 3)}}
    # received Lig1 signal by distance band from the nearest sender
    dmin = D[:, senders].min(1)
    S = received_signal(decay_weights(D, true_length), L[:, :1], senders)[:, 0]
    bands = [(0.0, 0.03), (0.03, 0.06), (0.06, 0.12), (0.12, 0.24), (0.24, 1.5)]
    out["mean_received_Lig1_by_distance_to_nearest_sender"] = {
        "%.2f-%.2f" % b: _r(S[(~senders) & (dmin >= b[0]) & (dmin < b[1])].mean(), 3) for b in bands}
    # scores and permutation tests with the fitted range
    W = decay_weights(D, best_exp)
    obs, p = permutation_pvalues(W, L, R, types, 3, 199, rng)
    names = ["Lig1-Rec1 (planted, type 0 -> type 1)", "Lig2-Rec2", "Lig3-Rec3", "Lig4-Rec4"]
    out["type0_to_type1"] = {nm: {"score": _r(obs[0, 1, k], 3), "p": _r(p[0, 1, k], 4)} for k, nm in enumerate(names)}
    out["Lig1-Rec1_type0_to_type2_bystanders"] = {"score": _r(obs[0, 2, 0], 3), "p": _r(p[0, 2, 0], 4)}
    out["unstructured_pairs_fraction_p_below_0.05"] = _r(np.mean(p[:, :, 1:] < 0.05), 3)
    out["n_permutations"] = 199
    return {"item": "090-distance-weighted-communication", "seed": seed, **out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
