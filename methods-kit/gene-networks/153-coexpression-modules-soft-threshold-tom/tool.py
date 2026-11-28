#!/usr/bin/env python3
"""Methods Kit 153: co-expression modules with a soft threshold and topological overlap.

Weighted gene co-expression network analysis in five steps:
  1. correlation between genes across cells or samples;
  2. soft-threshold adjacency a_ij = |r_ij|^beta (unsigned) or ((1 + r_ij)/2)^beta (signed), with
     beta chosen as the smallest power whose connectivity distribution is close to scale-free;
  3. topological overlap TOM_ij = (sum_u a_iu a_uj + a_ij) / (min(k_i, k_j) + 1 - a_ij), which
     rewards pairs that share neighbours and damps isolated, noisy correlations;
  4. average-linkage hierarchical clustering of 1 - TOM and a static height cut into modules
     (modules smaller than a minimum size go to the unassigned group, label 0);
  5. module eigengenes (first principal component of each module) and hub genes (highest
     within-module connectivity).

All data are synthetic, with invented gene names. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=3):
    return float(round(float(x), d))


# --------------------------------------------------------------------------- network
def correlation(X):
    """Pearson correlation between columns (genes) of a (cells, genes) array."""
    scale = X.std(0)
    if np.any(scale == 0):
        raise ValueError("remove constant columns before constructing the network")
    Z = (X - X.mean(0)) / scale
    return np.clip(Z.T @ Z / len(X), -1.0, 1.0)


def soft_adjacency(R, beta, signed=False):
    A = ((1.0 + R) / 2.0) ** beta if signed else np.abs(R) ** beta
    A = A.copy()
    np.fill_diagonal(A, 0.0)
    return A


def scale_free_fit(k, n_bins=10):
    """Signed R^2 of log10 p(k) against log10 mean k in equal-width bins of k.

    Returns (signed R^2, slope). The sign is -sign(slope), so a decreasing power law gives a
    positive value, as in WGCNA's scale-free topology criterion.
    """
    k = k[k > 0]
    if len(k) < 2 or k.min() == k.max():
        return 0.0, 0.0
    edges = np.linspace(k.min(), k.max(), n_bins + 1)
    idx = np.clip(np.searchsorted(edges, k, side="right") - 1, 0, n_bins - 1)
    counts = np.bincount(idx, minlength=n_bins)
    keep = counts > 0
    mk = np.array([k[idx == b].mean() for b in range(n_bins) if counts[b] > 0])
    if len(mk) < 2:
        return 0.0, 0.0
    x, y = np.log10(mk), np.log10(counts[keep] / len(k))
    slope, icpt = np.polyfit(x, y, 1)
    resid = y - (slope * x + icpt)
    r2 = 1.0 - resid.var() / y.var() if y.var() > 0 else 0.0
    return float(-np.sign(slope) * r2), float(slope)


def pick_soft_power(R, powers=range(1, 21), target=0.8, signed=False):
    """Smallest power whose signed scale-free R^2 reaches target (else the best one)."""
    fits = {}
    for b in powers:
        fits[b] = scale_free_fit(soft_adjacency(R, b, signed).sum(1))[0]
        if fits[b] >= target:
            return b, fits
    return max(fits, key=fits.get), fits


def topological_overlap(A):
    """TOM for a symmetric adjacency with zero diagonal and entries in [0, 1]; diagonal set to 1."""
    k = A.sum(1)
    shared = A @ A
    T = (shared + A) / (np.minimum.outer(k, k) + 1.0 - A)
    np.fill_diagonal(T, 1.0)
    return T


# --------------------------------------------------------------------------- clustering
def average_linkage(D):
    """Agglomerative clustering with average linkage (UPGMA) on a distance matrix.

    Returns a list of merges (cluster_a, cluster_b, height); clusters 0..n-1 are the genes and the
    m-th merge creates cluster n + m. Uses the Lance-Williams update
    d(k, a+b) = (n_a d(k, a) + n_b d(k, b)) / (n_a + n_b).
    """
    n = len(D)
    D = np.array(D, float)
    np.fill_diagonal(D, np.inf)
    ids = list(range(n))
    size = np.ones(n)
    active = np.ones(n, bool)
    merges = []
    for m in range(n - 1):
        sub = np.where(active[:, None] & active[None, :], D, np.inf)
        i, j = np.unravel_index(np.argmin(sub), sub.shape)
        merges.append((ids[i], ids[j], float(D[i, j])))
        new = (size[i] * D[i] + size[j] * D[j]) / (size[i] + size[j])
        D[i], D[:, i] = new, new
        D[i, i] = np.inf
        size[i] += size[j]
        active[j] = False
        D[j], D[:, j] = np.inf, np.inf
        ids[i] = n + m
    return merges


def cut_tree(merges, n, height, min_size=1):
    """Static cut: join merges at or below height; clusters below min_size get label 0."""
    parent = list(range(2 * n - 1))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for m, (a, b, h) in enumerate(merges):
        if h <= height:
            parent[find(a)] = n + m
            parent[find(b)] = n + m
    roots = np.array([find(i) for i in range(n)])
    labels = np.zeros(n, int)
    uniq, counts = np.unique(roots, return_counts=True)
    order = np.argsort(-counts, kind="stable")
    lab = 1
    for u, c in zip(uniq[order], counts[order]):
        if c >= min_size:
            labels[roots == u] = lab
            lab += 1
    return labels


def adjusted_rand_index(a, b):
    """ARI between two labelings (Hubert & Arabie 1985), from the contingency table."""
    _, ai = np.unique(a, return_inverse=True)
    _, bi = np.unique(b, return_inverse=True)
    C = np.zeros((ai.max() + 1, bi.max() + 1))
    np.add.at(C, (ai, bi), 1)
    comb = lambda x: x * (x - 1) / 2.0
    s_ij, s_a, s_b = comb(C).sum(), comb(C.sum(1)).sum(), comb(C.sum(0)).sum()
    expected = s_a * s_b / comb(len(a))
    top = 0.5 * (s_a + s_b) - expected
    return float((s_ij - expected) / top) if top > 0 else 1.0


def eigengene(X):
    """First principal component scores of standardised (cells, genes), sign set to agree with the mean."""
    Z = (X - X.mean(0)) / X.std(0)
    U, S, Vt = np.linalg.svd(Z, full_matrices=False)
    e = U[:, 0] * S[0]
    return e if np.corrcoef(e, Z.mean(1))[0, 1] >= 0 else -e


def find_modules(X, beta=None, height=0.9, min_size=10, signed=False):
    """Full pipeline. Returns dict with beta, TOM, labels, eigengenes and hub index per module."""
    R = correlation(X)
    if beta is None:
        beta, _ = pick_soft_power(R, signed=signed)
    A = soft_adjacency(R, beta, signed)
    T = topological_overlap(A)
    labels = cut_tree(average_linkage(1.0 - T), len(T), height, min_size)
    eig, hubs = {}, {}
    for m in range(1, labels.max() + 1):
        idx = np.nonzero(labels == m)[0]
        eig[m] = eigengene(X[:, idx])
        hubs[m] = int(idx[np.argmax(A[np.ix_(idx, idx)].sum(1))])
    return {"beta": beta, "adjacency": A, "tom": T, "labels": labels, "eigengenes": eig, "hubs": hubs}


# --------------------------------------------------------------------------- synthetic data
def gene_names(n, rng):
    cons, vow = "bdfgklmnprstvz", "aeiou"
    names = set()
    while len(names) < n:
        names.add("".join(rng.choice(list(cons))) .upper() + rng.choice(list(vow)) +
                  rng.choice(list(cons)) + str(int(rng.integers(1, 10))))
    return sorted(names)


def simulate(rng, n_cells=300, module_sizes=(30, 25, 20, 15), n_noise=40, noise=1.0):
    """Each module follows one latent program; loadings vary so each module has a clear hub.

    Returns X (cells, genes), true labels (0 = no module), latent programs and loadings.
    """
    p = sum(module_sizes) + n_noise
    F = rng.normal(size=(n_cells, len(module_sizes)))
    X = rng.normal(scale=noise, size=(n_cells, p))
    truth = np.zeros(p, int)
    load = np.zeros(p)
    start = 0
    for m, s in enumerate(module_sizes):
        w = rng.uniform(0.6, 1.6, s) * rng.choice([-1, 1], s, p=[0.2, 0.8])
        X[:, start:start + s] += np.outer(F[:, m], w)
        truth[start:start + s] = m + 1
        load[start:start + s] = w
        start += s
    perm = rng.permutation(p)
    return X[:, perm], truth[perm], F, load[perm]


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, truth, F, load = simulate(rng)
    names = gene_names(X.shape[1], rng)
    R = correlation(X)
    beta, fits = pick_soft_power(R)
    automatic = find_modules(X, beta=beta)
    res = find_modules(X, beta=2)
    lab = res["labels"]
    # baseline: same clustering on 1 - |r| (no soft threshold, no TOM)
    base = cut_tree(average_linkage(1.0 - np.abs(R)), len(R), 0.9, 10)
    shuffled = rng.permutation(truth)
    mods = {}
    for m, e in res["eigengenes"].items():
        idx = np.nonzero(lab == m)[0]
        true_m = np.bincount(truth[idx]).argmax()
        mods["module_%d" % m] = {
            "size": int(len(idx)), "majority_true_module": int(true_m),
            "purity": _r(np.mean(truth[idx] == true_m)),
            "abs_corr_eigengene_vs_true_program": _r(abs(np.corrcoef(e, F[:, true_m - 1])[0, 1]) if true_m else 0.0),
            "hub_gene": names[res["hubs"][m]],
            "hub_is_top_loading_gene": bool(res["hubs"][m] == idx[np.argmax(np.abs(load[idx]))]),
        }
    return {"item": "153-coexpression-modules-soft-threshold-tom", "seed": seed,
            "cells": int(X.shape[0]), "genes": int(X.shape[1]), "true_modules": int(truth.max()),
            "scale_free_r2_by_power": {str(b): _r(v) for b, v in fits.items()},
            "scale_free_soft_power": int(beta),
            "modules_at_scale_free_power": int(automatic["labels"].max()),
            "illustrated_soft_power": 2,
            "modules_found": int(lab.max()), "modules": mods,
            "noise_genes_left_unassigned": _r(np.mean(lab[truth == 0] == 0)),
            "ari_tom_modules_vs_truth": _r(adjusted_rand_index(lab, truth)),
            "ari_plain_abs_correlation_vs_truth": _r(adjusted_rand_index(base, truth)),
            "ari_shuffled_truth_vs_truth": _r(adjusted_rand_index(shuffled, truth))}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
