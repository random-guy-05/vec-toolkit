#!/usr/bin/env python3
"""Toolkit 029: radius-neighbourhood composition similarity between cell-type maps.

Illustrative reimplementation; check veckit for the official definition.
For each cell, the cell-type fractions among neighbours within radius r.
C[a, b] = mean fraction of type b around cells of type a. Two maps are compared
by 1 - 0.5 * sum_a w_a * L1(C_pred[a], C_truth[a]). Fractions (not counts)
make it insensitive to cell density, but not to arrangement.
"""
import argparse
import json

import numpy as np


def neighbour_matrix(xyz, labels, k_types, radius):
    """Return (C, mean neighbour count, fraction of cells with no neighbours)."""
    diff = xyz[:, None, :] - xyz[None, :, :]
    adj = (np.einsum("ijk,ijk->ij", diff, diff) <= radius * radius)
    np.fill_diagonal(adj, False)
    onehot = np.eye(k_types)[labels]
    counts = adj.astype(float) @ onehot
    tot = counts.sum(1)
    has = tot > 0
    frac = counts[has] / tot[has, None]
    C = np.zeros((k_types, k_types))
    for a in range(k_types):
        m = labels[has] == a
        if m.any():
            C[a] = frac[m].mean(0)
    return C, float(tot.mean()), float(1 - has.mean())


def neighbourhood_similarity(C_pred, C_truth, weights):
    w = np.asarray(weights, float)
    w = w / w.sum()
    return float(1 - 0.5 * np.sum(w * np.abs(C_pred - C_truth).sum(1)))


def banded_tissue(rng, n=800, order=(0, 1, 2), mix=0.1, width=0.35):
    """Cells in a (3*width) x 1 x 1 slab; type set by x band (in `order`), `mix` random relabelling."""
    xyz = rng.random((n, 3)) * np.array([3.0 * width, 1.0, 1.0])
    lab = np.array(order)[np.minimum((xyz[:, 0] / width).astype(int), 2)]
    flip = rng.random(n) < mix
    lab[flip] = rng.integers(0, 3, flip.sum())
    return xyz, lab


def run(seed=7, radius=0.18):
    rng = np.random.default_rng(seed)
    K = 3
    xt, lt = banded_tissue(rng)
    Ct, nt, it = neighbour_matrix(xt, lt, K, radius)
    w = np.bincount(lt, minlength=K)
    xr, lr = banded_tissue(rng)
    xs, ls = banded_tissue(rng)
    keep = rng.random(len(xs)) < 0.3
    xo, lo = banded_tissue(rng, order=(0, 2, 1))
    preds = {
        "replicate": (xr, lr),
        "labels_shuffled": (xt, rng.permutation(lt)),
        "band_order_0_2_1": (xo, lo),
        "subsampled_30pct": (xs[keep], ls[keep]),
    }
    res = {}
    for k, (x, l) in preds.items():
        C, nn, iso = neighbour_matrix(x, l, K, radius)
        res[k] = {"similarity": round(neighbourhood_similarity(C, Ct, w), 4),
                  "mean_neighbour_count": round(nn, 2), "isolated_fraction": round(iso, 3)}
    comp = np.bincount(lt, minlength=K) / len(lt)
    Cs, _, _ = neighbour_matrix(xt, preds["labels_shuffled"][1], K, radius)
    return {
        "item": "029-radius-neighbourhood-composition",
        "seed": seed, "radius": radius,
        "truth": {"C": np.round(Ct, 3).tolist(), "mean_neighbour_count": round(nt, 2),
                  "isolated_fraction": round(it, 3)},
        "predictions": res,
        "shuffled_rows_vs_global_composition_max_abs": round(float(np.abs(Cs - comp).max()), 4),
        "note": "illustrative reimplementation; check veckit for the official definition",
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
