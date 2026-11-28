#!/usr/bin/env python3
"""Methods Kit 020: transcript spillover between neighbouring cells in imaging data.

In imaging-based spatial transcriptomics, transcripts are assigned to cells by segmentation.
Imperfect boundaries and out-of-focus signal put some of a cell's transcripts into its
neighbours, so a cell next to a different type appears to co-express that type's markers. This
item simulates that spillover on a tissue of segmented cells, estimates its rate from markers
that should be exclusive to one type, and removes it by non-negative linear unmixing:

    observed = M^T true,   M[i, j] = share of cell i's transcripts assigned to cell j,
    true_hat = argmin_{T >= 0} || M^T T - observed ||^2   (solved by accelerated projected gradient).

All data are synthetic. NumPy + stdlib only. Coordinates can be 2D or 3D.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def contact_weights(coords, radius=1.6, length=0.6):
    """Neighbour weights w_ij = exp(-d_ij^2 / (2 length^2)) for 0 < d_ij < radius, else 0.

    A stand-in for shared boundary length: close neighbours exchange more transcripts. Works for
    any number of coordinate dimensions. Returns a dense symmetric (cells, cells) array.
    """
    d2 = ((coords[:, None, :] - coords[None, :, :]) ** 2).sum(-1)
    W = np.exp(-d2 / (2 * length ** 2))
    W[(d2 >= radius ** 2) | (d2 == 0)] = 0.0
    return W


def spillover_matrix(W, rate):
    """M[i, j] = rate * W[i, j] for i != j and M[i, i] = 1 - sum_j M[i, j]. Rows sum to 1."""
    if not np.isfinite(rate) or rate < 0:
        raise ValueError("spillover rate must be finite and nonnegative")
    M = rate * W
    np.fill_diagonal(M, 0.0)
    if (M.sum(1) >= 1).any():
        raise ValueError("rate too large: a cell would lose all its transcripts")
    np.fill_diagonal(M, 1.0 - M.sum(1))
    return M


def apply_spillover(T, M, rng):
    """Move each transcript of cell i to cell j with probability M[i, j] (multinomial per cell and gene)."""
    n = len(T)
    O = np.zeros_like(T)
    for i in range(n):
        nbr = np.nonzero(M[i])[0]
        nbr = np.r_[nbr[nbr != i], i]                   # neighbours first, the cell itself takes the rest
        rest = T[i].copy()
        p_rest = 1.0
        for j in nbr[:-1]:
            k = rng.binomial(rest, min(1.0, M[i, j] / p_rest))
            O[j] += k
            rest -= k
            p_rest -= M[i, j]
        O[i] += rest
    return O


def unmix_nonnegative(O, M, n_iter=300):
    """Solve min_{T >= 0} 0.5 * ||M^T T - O||_F^2 by FISTA (accelerated projected gradient).

    Each gene is an independent non-negative least-squares problem sharing the same matrix, so
    all genes are updated together. The step uses the bound ||M||_1 ||M||_inf on ||M||_2^2.
    """
    A = M.T
    L = np.linalg.norm(A, 1) * np.linalg.norm(A, np.inf)
    if not np.isfinite(L) or L <= 0:
        raise ValueError("the mixing matrix must have finite nonzero norm")
    T = np.maximum(O.astype(float), 0.0)
    Y, t = T.copy(), 1.0
    for _ in range(n_iter):
        grad = A.T @ (A @ Y - O)
        T_new = np.maximum(Y - grad / L, 0.0)
        t_new = 0.5 * (1 + np.sqrt(1 + 4 * t * t))
        Y = T_new + (t - 1) / t_new * (T_new - T)
        T, t = T_new, t_new
    return T


def estimate_rate(O, W, labels, markers, n_rounds=3, n_iter=300):
    """Spillover rate from markers that should be exclusive to one type.

    For a cell j outside type t, the expected count of a type-t marker g is
    rate * sum_i W[i, j] * T[i, g]. The Poisson maximum-likelihood estimate of `rate` is
    sum(observed foreign marker counts) / sum(predictor), with T approximated by the observed
    counts in the first round and by the unmixed counts afterwards.
    `markers` maps type -> list of exclusive gene indices.
    """
    T_hat = O.astype(float)
    rate = 0.0
    for _ in range(n_rounds):
        num = den = 0.0
        for t, genes in markers.items():
            own = (labels == t).astype(float)
            src = T_hat[:, genes] * own[:, None]        # marker counts held by type-t cells
            pred = W.T @ src                            # what would spill into each cell per unit rate
            out = labels != t
            num += O[out][:, genes].sum()
            den += pred[out].sum()
        if den <= 0:
            raise ValueError("no nonzero marker signal can spill between labeled cell types")
        rate = num / den
        T_hat = unmix_nonnegative(O, spillover_matrix(W, rate), n_iter)
    return float(rate), T_hat


def simulate(seed, side=24, n_types=3, n_markers=8, n_shared=20, rate=0.03, dim=2):
    """Jittered lattice of cells, types in wavy stripes, Poisson counts, then spillover.

    Genes 0 .. n_types*n_markers-1 are exclusive markers (mean 20 in the owner type, 0 elsewhere);
    the rest are shared genes whose means differ by type. Returns dict with coords, labels,
    W, M, T (true counts), O (observed counts) and markers.
    """
    rng = np.random.default_rng(seed)
    grid = np.stack(np.meshgrid(*[np.arange(side)] * dim, indexing="ij"), -1).reshape(-1, dim).astype(float)
    coords = grid + rng.uniform(-0.25, 0.25, grid.shape)
    width = side / (2 * n_types)
    labels = (np.floor((coords[:, 0] + 1.5 * np.sin(coords[:, 1] / 3.0)) / width) % n_types).astype(int)
    G = n_types * n_markers + n_shared
    mu = np.zeros((n_types, G))
    markers = {t: list(range(t * n_markers, (t + 1) * n_markers)) for t in range(n_types)}
    for t, genes in markers.items():
        mu[t, genes] = 20.0
    mu[:, n_types * n_markers:] = np.exp(rng.normal(np.log(5.0), 0.8, (n_types, n_shared)))
    T = rng.poisson(mu[labels])
    W = contact_weights(coords)
    M = spillover_matrix(W, rate)
    O = apply_spillover(T, M, rng)
    return {"coords": coords, "labels": labels, "W": W, "M": M, "T": T, "O": O, "markers": markers,
            "shared": np.arange(n_types * n_markers, G)}


def foreign_marker_stats(C, labels, markers, threshold=5):
    """Foreign-marker contamination of a count matrix C.

    fraction: marker counts found outside the owner type / marker counts inside it.
    cells_mixed: share of cells with >= `threshold` counts of some other type's markers
    (these would look like mixed or doublet-like states).
    """
    inside = outside = 0.0
    foreign = np.zeros(len(C))
    for t, genes in markers.items():
        s = C[:, genes].sum(1)
        inside += s[labels == t].sum()
        outside += s[labels != t].sum()
        foreign = np.maximum(foreign, np.where(labels != t, s, 0))
    return {"fraction": outside / inside, "cells_mixed": float((foreign >= threshold).mean())}


def run_demo(seed=7):
    sim = simulate(seed)
    O, T, W, lab, mk, sh = sim["O"], sim["T"], sim["W"], sim["labels"], sim["markers"], sim["shared"]
    rate_hat, T_hat = estimate_rate(O, W, lab, mk)
    T_true_rate = unmix_nonnegative(O, sim["M"])
    T_over = unmix_nonnegative(O, spillover_matrix(W, 2 * rate_hat))
    leak = 1 - np.diag(sim["M"])
    foreign_nbr = np.array([(W[i] * (lab != lab[i])).sum() for i in range(len(lab))])
    boundary = foreign_nbr > 0

    def rel_err(C):
        return _r(np.abs(C[:, sh] - T[:, sh]).sum() / T[:, sh].sum())

    def stats(C):
        s = foreign_marker_stats(C, lab, mk)
        return {"foreign_marker_fraction": _r(s["fraction"]), "cells_looking_mixed": _r(s["cells_mixed"], 3)}

    fm_obs = np.array([sum(O[i, g] for t, gs in mk.items() if t != lab[i] for g in gs) for i in range(len(lab))])
    return {"item": "020-transcript-spillover-correction", "seed": seed,
            "cells": int(len(lab)), "genes": int(O.shape[1]), "boundary_cells": int(boundary.sum()),
            "planted_rate": 0.03, "estimated_rate": _r(rate_hat),
            "mean_share_of_transcripts_leaving_a_cell": _r(leak.mean(), 3),
            "transcripts_conserved": bool(O.sum() == T.sum()),
            "true_counts": stats(T),
            "observed": stats(O),
            "corrected": stats(T_hat),
            "foreign_marker_counts_mean": {"boundary_cells_observed": _r(fm_obs[boundary].mean(), 2),
                                            "interior_cells_observed": _r(fm_obs[~boundary].mean(), 2)},
            "shared_gene_relative_error": {"observed": rel_err(O), "corrected_estimated_rate": rel_err(T_hat),
                                           "corrected_true_rate": rel_err(T_true_rate),
                                           "corrected_twice_the_rate": rel_err(T_over)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
