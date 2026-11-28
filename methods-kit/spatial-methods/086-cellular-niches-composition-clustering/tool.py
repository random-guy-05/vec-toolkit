#!/usr/bin/env python3
"""Methods Kit 086: cellular niches by clustering neighbourhood-composition vectors.

A niche is a recurring local mixture of cell types. To find them, describe
every cell by the cell-type composition of its k nearest neighbours (a vector
on the simplex) and cluster these vectors. Cells of the same type can sit in
different niches, and cells of different types in the same niche, so niche
labels are not cell-type labels. This item builds the composition vectors,
implements k-means with k-means++ seeding, silhouette-based choice of the
number of niches and the adjusted Rand index, and checks recovery of planted
niches.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def knn_indices(coords, k, chunk=512):
    """Indices (n, k) of the k nearest other cells (brute force, chunked)."""
    n = len(coords)
    out = np.empty((n, k), np.int64)
    for s in range(0, n, chunk):
        d = ((coords[s:s + chunk, None, :] - coords[None, :, :]) ** 2).sum(2)
        d[np.arange(d.shape[0]), np.arange(s, s + d.shape[0])] = np.inf
        part = np.argpartition(d, k - 1, axis=1)[:, :k]
        o = np.argsort(np.take_along_axis(d, part, 1), axis=1)
        out[s:s + chunk] = np.take_along_axis(part, o, 1)
    return out


def neighbourhood_composition(coords, types, n_types, k, include_self=False):
    """(n, n_types) fractions of each type among a cell's k nearest neighbours."""
    nb = knn_indices(coords, k)
    onehot = np.eye(n_types)[types]
    comp = onehot[nb].sum(1)
    if include_self:
        comp = comp + onehot
    return comp / comp.sum(1, keepdims=True)


def transform(comp, how="sqrt", pseudo=0.02):
    """'sqrt' (Hellinger embedding), 'clr' (centred log-ratio with a pseudo-fraction) or 'none'."""
    if how == "none":
        return comp
    if how == "sqrt":
        return np.sqrt(comp)
    if how == "clr":
        z = np.log(comp + pseudo)
        return z - z.mean(1, keepdims=True)
    raise ValueError("how must be 'none', 'sqrt' or 'clr'")


def kmeans(X, k, rng, n_init=8, n_iter=100):
    """Lloyd's algorithm with k-means++ seeding; returns (labels, centres, inertia) of the best run."""
    best = None
    for _ in range(n_init):
        C = X[[rng.integers(len(X))]]
        for _ in range(1, k):
            d2 = ((X[:, None, :] - C[None]) ** 2).sum(2).min(1)
            C = np.vstack([C, X[rng.choice(len(X), p=d2 / d2.sum())]]) if d2.sum() > 0 else np.vstack([C, X[rng.integers(len(X))]])
        for _ in range(n_iter):
            lab = ((X[:, None, :] - C[None]) ** 2).sum(2).argmin(1)
            C2 = np.array([X[lab == j].mean(0) if np.any(lab == j) else C[j] for j in range(k)])
            if np.allclose(C2, C):
                break
            C = C2
        lab = ((X[:, None, :] - C[None]) ** 2).sum(2).argmin(1)
        inertia = float(((X - C[lab]) ** 2).sum())
        if best is None or inertia < best[2]:
            best = (lab, C, inertia)
    return best


def silhouette(X, labels):
    """Mean silhouette width (full pairwise distances)."""
    D = np.sqrt(((X[:, None, :] - X[None]) ** 2).sum(2))
    ks = np.unique(labels)
    if len(ks) < 2:
        return 0.0
    mean_d = np.stack([D[:, labels == j].mean(1) for j in ks], 1)
    own = np.searchsorted(ks, labels)
    sizes = np.array([np.sum(labels == j) for j in ks])
    a = mean_d[np.arange(len(X)), own] * sizes[own] / np.maximum(sizes[own] - 1, 1)
    mean_d[np.arange(len(X)), own] = np.inf
    b = mean_d.min(1)
    s = (b - a) / np.maximum(a, b)
    s[sizes[own] == 1] = 0.0
    return float(np.nanmean(s))


def adjusted_rand(a, b):
    """Adjusted Rand index (Hubert & Arabie) from the contingency table."""
    a, b = np.unique(a, return_inverse=True)[1], np.unique(b, return_inverse=True)[1]
    T = np.zeros((a.max() + 1, b.max() + 1))
    np.add.at(T, (a, b), 1)
    c2 = lambda x: x * (x - 1) / 2
    sum_ij, sum_a, sum_b = c2(T).sum(), c2(T.sum(1)).sum(), c2(T.sum(0)).sum()
    expected = sum_a * sum_b / c2(len(a))
    mx = 0.5 * (sum_a + sum_b)
    return 1.0 if mx == expected else float((sum_ij - expected) / (mx - expected))


def find_niches(coords, types, n_types, k_nn=15, n_niches=None, k_range=range(2, 8), how="sqrt", seed=0):
    """Composition -> transform -> k-means. If n_niches is None, take the k with the best silhouette."""
    rng = np.random.default_rng(seed)
    X = transform(neighbourhood_composition(coords, types, n_types, k_nn), how)
    if n_niches is None:
        sil = {k: silhouette(X, kmeans(X, k, rng, n_init=4)[0]) for k in k_range}
        n_niches = max(sil, key=sil.get)
    else:
        sil = {}
    lab, C, inertia = kmeans(X, n_niches, rng)
    return {"labels": lab, "n_niches": int(n_niches), "silhouette_by_k": sil, "features": X}


NICHE_MIX = np.array([[.60, .20, .10, .05, .05],
                      [.10, .55, .20, .10, .05],
                      [.10, .10, .20, .50, .10],
                      [.05, .05, .10, .20, .60]])


def synthetic_tissue(n, rng, mix=NICHE_MIX):
    """Cells in the unit square with four niches (left strip, lower right, upper right, central disc)."""
    xy = rng.random((n, 2))
    niche = np.where(xy[:, 0] < 0.3, 0, np.where(xy[:, 1] < 0.5, 1, 2))
    niche[((xy[:, 0] - 0.65) ** 2 + (xy[:, 1] - 0.5) ** 2) < 0.15 ** 2] = 3
    cum = mix.cumsum(1)
    types = (rng.random(n)[:, None] > cum[niche]).sum(1)
    return xy, types, niche


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    xy, types, niche = synthetic_tissue(1400, rng)
    T = NICHE_MIX.shape[1]
    out = {"n_cells": len(xy), "n_types": T, "true_niches": 4,
           "ARI_cell_type_vs_niche": _r(adjusted_rand(types, niche), 3)}
    res_k = {}
    for k_nn in (5, 15, 30):
        res_k["k_nn=%d" % k_nn] = _r(adjusted_rand(find_niches(xy, types, T, k_nn, 4, seed=seed)["labels"], niche), 3)
    out["ARI_vs_planted_by_neighbours"] = res_k
    out["ARI_by_transform_k_nn=15"] = {h: _r(adjusted_rand(find_niches(xy, types, T, 15, 4, how=h, seed=seed)["labels"], niche), 3)
                                       for h in ("none", "sqrt", "clr")}
    auto = find_niches(xy, types, T, 15, None, seed=seed)
    out["silhouette_choice"] = {"silhouette_by_k": {str(k): _r(v, 3) for k, v in auto["silhouette_by_k"].items()},
                                "chosen_k": auto["n_niches"],
                                "ARI_vs_planted": _r(adjusted_rand(auto["labels"], niche), 3)}
    shuffled = rng.permutation(types)                      # same composition of types, no spatial niches
    null = find_niches(xy, shuffled, T, 15, None, seed=seed)
    out["no_niche_control_max_silhouette"] = _r(max(null["silhouette_by_k"].values()), 3)
    out["planted_data_max_silhouette"] = _r(max(auto["silhouette_by_k"].values()), 3)
    return {"item": "086-cellular-niches-composition-clustering", "seed": seed, **out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
