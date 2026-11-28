#!/usr/bin/env python3
"""Methods Kit 145: mutual-information networks with data-processing-inequality pruning.

Mutual information (MI) measures any statistical dependence between two genes, not only linear
dependence. A relevance network that links all pairs above an MI threshold also contains indirect
links: if A drives B and B drives C, then A and C are dependent too. The data processing
inequality says that in a chain A - B - C, MI(A, C) cannot exceed min(MI(A, B), MI(B, C)). So in
every triangle of the thresholded graph, the weakest edge is most likely indirect and can be
removed. This is the pruning step of ARACNE.

This item implements two MI estimators (binned with Miller-Madow correction, and a Gaussian
copula estimator), the DPI pruning, a brute-force check of it, and a planted chain network.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def _ranks(x):
    """Ranks 0..n-1 with ties broken by position (adequate for continuous data)."""
    r = np.empty(len(x), np.int64)
    r[np.argsort(x, kind="stable")] = np.arange(len(x))
    return r


def mi_binned(x, y, bins=8, correct=True):
    """Plug-in MI (nats) on equal-frequency bins, minus the Miller-Madow bias (B-1)^2 / (2n)."""
    n = len(x)
    bx = _ranks(x) * bins // n
    by = _ranks(y) * bins // n
    P = np.bincount(bx * bins + by, minlength=bins * bins).reshape(bins, bins) / n
    px, py = P.sum(1, keepdims=True), P.sum(0, keepdims=True)
    nz = P > 0
    mi = float((P[nz] * np.log(P[nz] / (px @ py)[nz])).sum())
    return mi - (bins - 1) ** 2 / (2.0 * n) if correct else mi


def _ndtri(p):
    """Inverse standard normal CDF (Acklam's rational approximation, relative error ~1e-9)."""
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    p = np.asarray(p, float)
    out = np.empty_like(p)
    lo, hi = p < 0.02425, p > 1 - 0.02425
    mid = ~(lo | hi)
    q = p[mid] - 0.5
    r = q * q
    out[mid] = (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / \
        (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)
    for mask, sgn in ((lo, 1.0), (hi, -1.0)):
        pp = p[mask] if sgn > 0 else 1 - p[mask]
        q = np.sqrt(-2 * np.log(pp))
        v = (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / \
            ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
        out[mask] = sgn * v
    return out


def normal_scores(x):
    return _ndtri((_ranks(x) + 1.0) / (len(x) + 1.0))


def mi_gaussian_copula(x, y):
    """MI (nats) of the Gaussian copula: -0.5 log(1 - r^2) on normal scores. Exact for Gaussian data."""
    r = np.corrcoef(normal_scores(x), normal_scores(y))[0, 1]
    return float(-0.5 * np.log(1.0 - r * r))


def mi_matrix(X, estimator=mi_binned, **kw):
    p = X.shape[1]
    M = np.zeros((p, p))
    for i in range(p):
        for j in range(i + 1, p):
            M[i, j] = M[j, i] = max(estimator(X[:, i], X[:, j], **kw), 0.0)
    return M


def threshold_graph(M, thr):
    A = M > thr
    np.fill_diagonal(A, False)
    return A


def dpi_prune(M, A, tol=0.0):
    """ARACNE data-processing-inequality pruning.

    In every triangle (i, j, k) of A, the edge with the smallest MI is marked when it is below
    the other two by the tolerance: M_ij < (1 - tol) * min(M_ik, M_jk). All marks are made on the
    original graph and removed together, so the result does not depend on edge order.
    """
    p = len(M)
    drop = np.zeros_like(A)
    for k in range(p):
        both = A[:, k][:, None] & A[k, :][None, :]
        m = np.minimum(M[:, k][:, None], M[k, :][None, :])
        drop |= both & A & (M < (1.0 - tol) * m)
    return A & ~drop


def dpi_prune_bruteforce(M, A, tol=0.0):
    p = len(M)
    keep = A.copy()
    for i in range(p):
        for j in range(i + 1, p):
            if not A[i, j]:
                continue
            for k in range(p):
                if k in (i, j):
                    continue
                if A[i, k] and A[j, k] and M[i, j] < (1.0 - tol) * min(M[i, k], M[j, k]):
                    keep[i, j] = keep[j, i] = False
                    break
    return keep


def simulate_chains(rng, n=500, n_chains=5, length=6, rho=0.8, n_free=4):
    """Linear Gaussian cascades g1 -> g2 -> ... plus unconnected genes; returns data and true edges."""
    p = n_chains * length + n_free
    X = rng.normal(size=(n, p))
    truth = np.zeros((p, p), bool)
    for c in range(n_chains):
        for t in range(1, length):
            g = c * length + t
            X[:, g] = rho * X[:, g - 1] + np.sqrt(1 - rho ** 2) * X[:, g]
            truth[g, g - 1] = truth[g - 1, g] = True
    return X, truth


def edge_stats(A, truth):
    iu = np.triu_indices(len(A), 1)
    a, t = A[iu], truth[iu]
    tp = int((a & t).sum())
    return {"edges": int(a.sum()), "true_positives": tp,
            "precision": _r(tp / max(a.sum(), 1)), "recall": _r(tp / t.sum())}


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, truth = simulate_chains(rng)
    out = {"item": "145-mutual-information-network-dpi", "seed": seed,
           "n_cells": int(X.shape[0]), "n_genes": int(X.shape[1]), "true_edges": int(truth.sum() // 2)}
    a = rng.normal(size=4000)
    b = 0.6 * a + 0.8 * rng.normal(size=4000)
    q = rng.normal(size=4000)
    out["estimator_check"] = {
        "gaussian_rho_0.6_closed_form_nats": _r(-0.5 * np.log(1 - 0.36)),
        "gaussian_copula": _r(mi_gaussian_copula(a, b)),
        "binned_miller_madow": _r(mi_binned(a, b, 10)),
        "quadratic_y=x^2_binned": _r(mi_binned(q, q ** 2 + 0.1 * rng.normal(size=4000), 10)),
        "quadratic_y=x^2_gaussian_copula": _r(mi_gaussian_copula(q, q ** 2 + 0.1 * rng.normal(size=4000))),
    }
    for name, est, kw in (("binned", mi_binned, {"bins": 8}), ("gaussian_copula", mi_gaussian_copula, {})):
        M = mi_matrix(X, est, **kw)
        A = threshold_graph(M, 0.1)
        out["network_" + name] = {"relevance_network_mi_gt_0.1": edge_stats(A, truth),
                                  "after_dpi": edge_stats(dpi_prune(M, A, tol=0.1), truth)}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
