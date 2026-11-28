#!/usr/bin/env python3
"""Methods Kit 066 (teach): projecting velocity onto an embedding, and what the arrows can mislead about.

RNA velocity lives in gene space. To draw it on a 2D embedding, the usual
recipe compares each cell's velocity vector with the displacement to every
neighbour, turns the cosines into transition probabilities, and draws the
probability-weighted (mean-centred) neighbour displacement as the arrow. That
recipe is useful and has built-in artefacts. This item implements it and
measures four of them on a synthetic trajectory with a known tangent:
arrow length is not speed; arrows keep their length at the last cells of a
trajectory although no cell lies ahead; arrows stay long and tidy-looking when
the velocity carries no information; and smoothing the velocity over
neighbours removes noise but blurs a sink where flows converge.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def make_trajectory(n, G, rng, noise_x=0.02):
    """Cells along a smooth path in G-dim gene space: x_g(t) = A_g sin(2 pi f_g t + phi_g), t sorted in [0, 1].
    Returns x (n, G), exact velocity dx/dt (n, G), t, and a 2D PCA embedding with its loading matrix."""
    t = np.sort(rng.random(n))
    A = rng.uniform(0.5, 1.5, G)
    f = rng.uniform(0.3, 1.2, G)
    ph = rng.uniform(0, 2 * np.pi, G)
    arg = 2 * np.pi * np.outer(t, f) + ph
    x = A * np.sin(arg) + rng.normal(0, noise_x, (n, G))
    v = A * 2 * np.pi * f * np.cos(arg)
    xc = x - x.mean(0)
    W = np.linalg.svd(xc, full_matrices=False)[2][:2].T
    return x, v, t, xc @ W, W


def knn_indices(x, k):
    s = (x * x).sum(1)
    D = s[:, None] + s[None, :] - 2 * x @ x.T
    np.fill_diagonal(D, np.inf)
    return np.argsort(D, axis=1)[:, :k]


def sink_velocity(v, t, centre=0.5):
    """Velocity of a trajectory whose two halves flow towards t = centre (a sink): the sign flips at the centre."""
    return v * np.where(t < centre, 1.0, -1.0)[:, None]


def smooth_velocity(v, nn):
    """Average each cell's velocity with its neighbours' (as in a moments/kNN smoothing step)."""
    return (v + v[nn].sum(1)) / (nn.shape[1] + 1)


def embedding_arrows(x, v, E, nn, scale=10.0):
    """Velocity arrows on an embedding E.
    cos_ij = cosine(v_i, x_j - x_i) over neighbours j; P_ij = softmax_j(scale * cos_ij);
    arrow_i = sum_j P_ij d_ij - (1/k) sum_j d_ij with d_ij the unit embedding displacement e_j - e_i.
    Subtracting the uniform average removes the pull of uneven neighbour layout."""
    n, k = nn.shape
    dx = x[nn] - x[:, None, :]
    cos = (dx * v[:, None, :]).sum(2) / (np.linalg.norm(dx, axis=2) * np.linalg.norm(v, axis=1)[:, None] + 1e-12)
    P = np.exp(scale * (cos - cos.max(1, keepdims=True)))
    P /= P.sum(1, keepdims=True)
    de = E[nn] - E[:, None, :]
    de = de / (np.linalg.norm(de, axis=2, keepdims=True) + 1e-12)
    return (P[:, :, None] * de).sum(1) - de.mean(1)


def alignment(arrows, truth):
    """Cosine between each arrow and the true embedded tangent (0 where the arrow is ~0)."""
    na = np.linalg.norm(arrows, axis=1)
    nt = np.linalg.norm(truth, axis=1)
    return np.where(na > 1e-12, (arrows * truth).sum(1) / (na * nt + 1e-12), 0.0)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n, G, k = 500, 30, 15
    x, v, t, E, W = make_trajectory(n, G, rng)
    truth = v @ W
    nn = knn_indices(x, k)
    end = (t < 0.04) | (t > 0.96)
    inner = (t > 0.15) & (t < 0.85)
    rms = float(np.sqrt((v ** 2).mean()))
    out = {"item": "066-velocity-embedding-artefacts", "seed": seed, "n_cells": n, "k": k}

    clean = embedding_arrows(x, v, E, nn)
    al = alignment(clean, truth)
    ln = np.linalg.norm(clean, axis=1)
    out["noise_free_velocity"] = {
        "mean_cos_with_true_tangent_inner": _r(al[inner].mean()),
        "mean_cos_with_true_tangent_at_both_ends": _r(al[end].mean()),
        "mean_arrow_length_inner": _r(ln[inner].mean()),
        "mean_arrow_length_at_both_ends": _r(ln[end].mean()),
    }
    fast = embedding_arrows(x, 25.0 * v, E, nn)
    out["arrow_length_is_not_speed"] = {"max_abs_arrow_difference_when_velocity_x25": _r(np.max(np.abs(fast - clean)), 12)}

    rows = {}
    for lev in (1.0, 3.0, 6.0):
        vn = v + rng.normal(0, lev * rms, v.shape)
        a_raw = embedding_arrows(x, vn, E, nn)
        a_sm = embedding_arrows(x, smooth_velocity(vn, nn), E, nn)
        rows["noise_sd_%gx_signal_rms" % lev] = {
            "cos_inner_raw": _r(alignment(a_raw, truth)[inner].mean()),
            "cos_inner_smoothed": _r(alignment(a_sm, truth)[inner].mean()),
            "arrow_length_inner_raw": _r(np.linalg.norm(a_raw, axis=1)[inner].mean()),
        }
    out["noisy_velocity"] = rows
    noise_only = rng.normal(0, rms, v.shape)
    a_n = embedding_arrows(x, noise_only, E, nn)
    out["pure_noise_velocity_control"] = {
        "mean_cos_inner": _r(alignment(a_n, truth)[inner].mean()),
        "mean_abs_cos_inner": _r(np.abs(alignment(a_n, truth)[inner]).mean()),
        "mean_arrow_length_inner": _r(np.linalg.norm(a_n, axis=1)[inner].mean()),
    }

    vs = sink_velocity(v, t)
    ts = truth * np.where(t < 0.5, 1.0, -1.0)[:, None]
    near = np.abs(t - 0.5) < 0.04
    vsn = vs + rng.normal(0, 1.0 * rms, v.shape)
    out["sink_in_the_middle_noise_1x"] = {
        "cells_near_sink": int(near.sum()),
        "cos_near_sink_raw": _r(alignment(embedding_arrows(x, vsn, E, nn), ts)[near].mean()),
        "cos_near_sink_smoothed": _r(alignment(embedding_arrows(x, smooth_velocity(vsn, nn), E, nn), ts)[near].mean()),
        "cos_elsewhere_smoothed": _r(alignment(embedding_arrows(x, smooth_velocity(vsn, nn), E, nn), ts)[~near & inner].mean()),
    }
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
