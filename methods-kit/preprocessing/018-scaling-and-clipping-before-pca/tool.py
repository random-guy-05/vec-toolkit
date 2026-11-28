#!/usr/bin/env python3
"""Methods Kit 018: scaling and clipping genes before PCA, and what it does to rare-cell genes.

Before PCA, log-normalised expression is usually centred, often scaled to unit variance per
gene, and sometimes clipped (Seurat's ScaleData clips scaled values at 10 by default). Each
step changes which genes PCA listens to. A marker gene of a rare cell type has a tiny variance,
so without scaling it is ignored; with scaling it gets the same weight as any other gene; with
clipping its few large values are cut, which removes most of that weight again when the type
is rarer than 1 / (1 + c^2) of the cells. This item shows all three on a planted rare type and
gives the closed forms.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=3):
    return float(round(float(x), d))


def scale_genes(Y, clip=None):
    """Centre each gene and divide by its standard deviation (ddof=0); optionally clip from above.

    Constant genes are left at zero. `clip=None` means no clipping. As in common pipelines the
    clipped matrix is not re-centred here; `pca` centres again.
    """
    Z = Y - Y.mean(0)
    sd = Y.std(0)
    Z = Z / np.where(sd > 0, sd, 1.0)
    if clip is not None:
        Z = np.minimum(Z, clip)
    return Z


def prepare(Y, mode, clip=10.0):
    """'center' = centring only; 'scale' = unit variance; 'clip' = unit variance then clip at `clip`."""
    if mode == "center":
        return Y - Y.mean(0)
    if mode == "scale":
        return scale_genes(Y)
    if mode == "clip":
        return scale_genes(Y, clip=clip)
    raise ValueError(mode)


def pca(Z, k=10):
    """Top-k PCA by SVD of the column-centred matrix. Returns (scores (cells, k), loadings (k, genes))."""
    Zc = Z - Z.mean(0)
    U, S, Vt = np.linalg.svd(Zc, full_matrices=False)
    return U[:, :k] * S[:k], Vt[:k]


def binary_gene_z(p):
    """Scaled value of the expressing cells of an on/off gene expressed in a fraction p of cells.

    With values a (fraction p) and 0 (fraction 1-p), the z-score of the expressing cells is
    sqrt((1-p)/p), whatever a is; the others sit at -sqrt(p/(1-p)).
    """
    p = np.asarray(p, float)
    return np.sqrt((1 - p) / p)


def clip_fraction_threshold(c):
    """An on/off gene is clipped at c exactly when its expressing fraction p < 1/(1+c^2)."""
    return 1.0 / (1.0 + c * c)


def clipped_binary_variance(p, c):
    """Variance of the scaled on/off gene after clipping at c (it is 1 without clipping).

    A two-point distribution with values u (prob p) and v (prob 1-p) has variance p(1-p)(u-v)^2;
    clipping replaces u = sqrt((1-p)/p) with min(u, c).
    """
    p = np.asarray(p, float)
    u = np.minimum(binary_gene_z(p), c)
    v = -np.sqrt(p / (1 - p))
    return p * (1 - p) * (u - v) ** 2


def rare_neighbour_purity(scores, is_rare, k=5):
    """Mean fraction of each rare cell's k nearest neighbours (in PC space) that are rare too."""
    k = int(min(k, is_rare.sum() - 1))
    R = scores[is_rare]
    D = (R ** 2).sum(1)[:, None] + (scores ** 2).sum(1)[None, :] - 2 * R @ scores.T
    D[np.arange(len(R)), np.nonzero(is_rare)[0]] = np.inf
    nn = np.argpartition(D, k, axis=1)[:, :k]
    return float(is_rare[nn].mean())


def direction_capture(loadings, genes):
    """Squared norm of the projection of the unit 'rare marker' direction onto the PC subspace.

    1 means the top PCs contain the direction that raises all marker genes together; 0 means
    they are orthogonal to it.
    """
    u = np.zeros(loadings.shape[1])
    u[genes] = 1 / np.sqrt(len(genes))
    return float(((loadings @ u) ** 2).sum())


def simulate(seed, n_cells=2000, n_genes=800, n_rare=10, n_markers=4, marker_mean=4.0):
    """Poisson counts, log-normalised. Three abundant types (blocks of 100 genes raised 3-fold).

    The rare type is a sub-type of type 0 that additionally expresses `n_markers` marker genes
    (genes 0..n_markers-1) at mean `marker_mean`; elsewhere those genes have mean 0.01. Genes
    400.. carry no type signal. Returns (Y, is_rare, markers, typ).
    """
    rng = np.random.default_rng(seed)
    typ = rng.choice(3, n_cells, p=[0.5, 0.3, 0.2])
    typ[:n_rare] = 3
    base = np.exp(rng.normal(-0.5, 1.3, n_genes))
    mu = np.tile(base, (4, 1))
    for t in range(3):
        mu[t, 100 + 100 * t:200 + 100 * t] *= 3
    mu[3, 100:200] *= 3                                   # rare cells look like type 0 ...
    markers = np.arange(n_markers)
    mu[:, markers] = 0.01
    mu[3, markers] = marker_mean                          # ... plus a few marker genes
    sf = np.exp(rng.normal(0, 0.3, n_cells))
    X = rng.poisson(sf[:, None] * mu[typ])
    lib = X.sum(1)
    Y = np.log1p(X / lib[:, None] * np.median(lib))
    return Y, typ == 3, markers, typ


def compare(Y, is_rare, markers, k_pcs=10, clip=10.0):
    """PCA after four preparations; rare-cell visibility and marker weight for each."""
    out = {}
    clip_big = float(np.sqrt(len(Y) - 1))                 # never clips anything (Samuelson's inequality)
    for name, mode, c in (("center_only", "center", None), ("scaled", "scale", None),
                          ("scaled_clip_10", "clip", clip), ("scaled_clip_sqrt_n", "clip", clip_big)):
        Z = prepare(Y, mode, c)
        scores, load = pca(Z, k_pcs)
        var = Z.var(0)
        out[name] = {"rare_neighbour_purity": _r(rare_neighbour_purity(scores, is_rare)),
                     "marker_direction_capture": _r(direction_capture(load, markers)),
                     "mean_marker_variance": _r(var[markers].mean())}
    return out


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    sizes = (5, 10, 20, 40)
    sweep = {}
    for n_rare in sizes:
        Y, is_rare, markers, _ = simulate(int(rng.integers(1 << 31)), n_rare=n_rare)
        sweep[f"n_rare_{n_rare}"] = {"rare_fraction": _r(n_rare / len(Y), 4), **compare(Y, is_rare, markers)}
    closed = {f"p_{p}": {"z_of_expressing_cells": _r(binary_gene_z(p), 2),
                         "variance_after_clip_10": _r(clipped_binary_variance(p, 10.0))}
              for p in (0.0025, 0.005, 0.01, 0.02)}
    return {"item": "018-scaling-and-clipping-before-pca", "seed": seed,
            "cells": 2000, "genes": 800, "markers": 4, "pcs": 10,
            "clip_bites_below_fraction": _r(clip_fraction_threshold(10.0), 5),
            "on_off_gene_closed_form": closed,
            "sweep": sweep}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
