#!/usr/bin/env python3
"""Methods Kit 087: spot deconvolution with non-negative least squares.

A spot in a spot-based spatial assay (tens of microns wide) holds several
cells. If each cell type has a reference expression profile (a column of a
signature matrix S, genes x types), the spot's expression is approximately
S p with p >= 0 the cell-type mixing proportions. Non-negative least squares
(NNLS) finds p with the sign constraint built in, so it needs no ad hoc
clipping of negative coefficients and yields sparse solutions. This item
implements the Lawson-Hanson active-set algorithm from scratch, adds one round
of variance weighting (genes with high expected expression are noisier), and
shows what collinear signatures do to the answer.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def nnls(A, b, tol=1e-10, max_outer=None):
    """Lawson-Hanson active-set solver for min ||A x - b||_2 subject to x >= 0."""
    A, b = np.asarray(A, float), np.asarray(b, float)
    n = A.shape[1]
    P = np.zeros(n, bool)
    x = np.zeros(n)
    w = A.T @ (b - A @ x)
    for _ in range(max_outer or 5 * n + 10):
        if P.all() or w[~P].max() <= tol:
            break
        j = np.argmax(np.where(P, -np.inf, w))
        P[j] = True
        while True:
            s = np.zeros(n)
            s[P] = np.linalg.lstsq(A[:, P], b, rcond=None)[0]
            if np.all(s[P] > tol):
                x = s
                break
            bad = P & (s <= tol)
            alpha = np.min(x[bad] / (x[bad] - s[bad]))
            x = x + alpha * (s - x)
            P &= x > tol
            x[~P] = 0.0
        w = A.T @ (b - A @ x)
    return x


def deconvolve(Y, S, weighted=True, floor=None):
    """Mixing proportions for every spot.

    Y: (n_spots, n_genes) per-spot expression on the same scale as S (for
    example counts divided by total counts). S: (n_genes, n_types).
    weighted: refit once with row weights 1 / (fitted mean + floor), the
    Poisson-like mean-variance relation. Returns (proportions, coefficients).
    """
    n_s, n_t = len(Y), S.shape[1]
    floor = 0.1 / S.shape[0] if floor is None else floor
    coef = np.array([nnls(S, y) for y in Y])
    if weighted:
        for i, y in enumerate(Y):
            w = 1.0 / np.sqrt(S @ coef[i] + floor)
            coef[i] = nnls(S * w[:, None], y * w)
    tot = coef.sum(1, keepdims=True)
    prop = np.where(tot > 0, coef / np.maximum(tot, 1e-300), 1.0 / n_t)
    return prop, coef


def ols_proportions(Y, S):
    """Unconstrained least squares, negative coefficients clipped, then renormalised (the usual shortcut)."""
    c = np.linalg.lstsq(S, Y.T, rcond=None)[0].T
    neg = float(np.mean(c < 0))
    c = np.maximum(c, 0)
    return c / np.maximum(c.sum(1, keepdims=True), 1e-300), neg


def make_reference(n_genes, n_types, rng, markers_per_type=8, fold=6.0):
    """Signature matrix with log-normal baseline expression and a few marker genes per type; columns sum to 1."""
    S = np.exp(rng.normal(0, 1.0, (n_genes, n_types)))
    for t in range(n_types):
        g = rng.choice(n_genes, markers_per_type, replace=False)
        S[g, t] *= fold
    return S / S.sum(0, keepdims=True)


def simulate_spots(S, n_spots, depth, rng, concentration=0.4):
    """Spots with Dirichlet mixing proportions; Poisson counts at the given depth; Y = counts / total."""
    prop = rng.dirichlet(np.full(S.shape[1], concentration), n_spots)
    counts = rng.poisson(depth * (prop @ S.T))
    Y = counts / np.maximum(counts.sum(1, keepdims=True), 1)
    return Y, prop


def rmse(a, b):
    return float(np.sqrt(np.mean((a - b) ** 2)))


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    S = make_reference(300, 8, rng)
    out = {"n_genes": 300, "n_types": 8, "condition_number_of_S": _r(np.linalg.cond(S), 2)}
    by_depth = {}
    for depth in (300, 1500, 8000):
        Y, P = simulate_spots(S, 400, depth, rng)
        pn, _ = deconvolve(Y, S, weighted=False)
        pw, _ = deconvolve(Y, S, weighted=True)
        po, neg = ols_proportions(Y, S)
        by_depth["counts_per_spot=%d" % depth] = {
            "rmse_ols_clipped": _r(rmse(po, P), 4), "rmse_nnls": _r(rmse(pn, P), 4), "rmse_weighted_nnls": _r(rmse(pw, P), 4),
            "fraction_negative_ols_coefficients": _r(neg, 3),
            "corr_weighted_nnls": _r(np.corrcoef(pw.ravel(), P.ravel())[0, 1], 4),
            "fraction_exact_zeros_nnls": _r(np.mean(pw == 0), 3), "fraction_true_zeros": _r(np.mean(P < 1e-3), 3)}
    out["by_depth"] = by_depth
    # collinearity: make type 7 an increasingly close copy of type 6
    col = {}
    for mix in (0.0, 0.7, 0.95):
        S2 = S.copy()
        S2[:, 7] = (1 - mix) * S[:, 7] + mix * S[:, 6]
        S2 /= S2.sum(0, keepdims=True)
        Y, P = simulate_spots(S2, 400, 1500, rng)
        p, _ = deconvolve(Y, S2)
        err67 = np.abs((p[:, 6] + p[:, 7]) - (P[:, 6] + P[:, 7])).mean()
        err_sep = np.abs(p[:, 7] - P[:, 7]).mean()
        col["copy_fraction=%.2f" % mix] = {"condition_number": _r(np.linalg.cond(S2), 1),
                                           "mean_abs_error_type7_alone": _r(err_sep, 4),
                                           "mean_abs_error_types6+7_summed": _r(err67, 4)}
    out["collinear_signatures"] = col
    return {"item": "087-spot-deconvolution-nnls", "seed": seed, **out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
