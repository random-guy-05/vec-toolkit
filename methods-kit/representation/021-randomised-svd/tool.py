#!/usr/bin/env python3
"""Methods Kit 021: randomised SVD with an accuracy check against exact SVD.

A cell-by-gene matrix with 10^5 cells does not need a full SVD to give its top
principal components. Sketch the range of the matrix with a random test
matrix, optionally sharpen the sketch with a few power iterations, and take an
exact SVD of the small projected matrix. This item implements that recipe and
measures its error against the exact SVD and against the best possible rank-k
error (the (k+1)-th singular value).

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def randomized_range_finder(A, size, n_iter=2, rng=None):
    """Orthonormal Q (m x size) whose range approximates the range of A.

    Power iterations (A A^T)^q A Omega, with a QR step after every
    multiplication so that small singular directions are not lost to rounding.
    """
    rng = np.random.default_rng(rng)
    m, n = A.shape
    Q, _ = np.linalg.qr(A @ rng.standard_normal((n, size)))
    for _ in range(n_iter):
        Z, _ = np.linalg.qr(A.T @ Q)
        Q, _ = np.linalg.qr(A @ Z)
    return Q


def randomized_svd(A, k, oversample=10, n_iter=2, seed=0):
    """Approximate rank-k SVD: returns U (m,k), s (k,), Vt (k,n)."""
    A = np.asarray(A, float)
    size = min(k + oversample, min(A.shape))
    Q = randomized_range_finder(A, size, n_iter, seed)
    B = Q.T @ A                                   # small (size x n)
    Ub, s, Vt = np.linalg.svd(B, full_matrices=False)
    return (Q @ Ub)[:, :k], s[:k], Vt[:k]


def spectral_norm_error(A, U, s, Vt):
    """||A - U diag(s) Vt||_2, exact, via the top singular value of the residual."""
    return float(np.linalg.norm(A - (U * s) @ Vt, 2))


def frobenius_tail(sv, k):
    """sqrt(sum_{j>k} s_j^2): the optimal rank-k Frobenius error."""
    return float(np.sqrt(np.sum(np.asarray(sv)[k:] ** 2)))


def halko_frobenius_bound(sv, k, p):
    """Expected-error bound for n_iter = 0 (Halko, Martinsson & Tropp 2011, eq. 1.9 form):
    E ||A - QQ^T A||_F <= sqrt(1 + k/(p-1)) * sqrt(sum_{j>k} s_j^2)."""
    return float(np.sqrt(1.0 + k / (p - 1.0)) * frobenius_tail(sv, k))


def make_matrix(rng, m=2000, n=300, decay=0.97, k_signal=8):
    """Cells x genes matrix: a few strong programmes plus a slowly decaying tail."""
    r = min(m, n)
    U, _ = np.linalg.qr(rng.standard_normal((m, r)))
    V, _ = np.linalg.qr(rng.standard_normal((n, r)))
    s = 30.0 * decay ** np.arange(r)
    s[:k_signal] += 20.0
    s = np.sort(s)[::-1]
    return (U * s) @ V.T, s


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    A, s_true = make_matrix(rng)
    k = 10
    U0, s0, Vt0 = np.linalg.svd(A, full_matrices=False)
    best_spec = float(s0[k])
    best_fro = frobenius_tail(s0, k)
    rows = {}
    for q in (0, 1, 2, 4):
        U, s, Vt = randomized_svd(A, k, oversample=10, n_iter=q, seed=seed)
        rows["n_iter_%d" % q] = {
            "max_rel_singular_value_error": _r(np.max(np.abs(s - s0[:k]) / s0[:k]), 5),
            "spectral_error_over_optimal": _r(spectral_norm_error(A, U, s, Vt) / best_spec, 4),
            "frobenius_error_over_optimal": _r(np.linalg.norm(A - (U * s) @ Vt) / best_fro, 4),
            "subspace_cosine_min": _r(np.linalg.svd(U0[:, :k].T @ U, compute_uv=False).min(), 5),
        }
    over = {}
    for p in (0, 5, 10, 20):
        U, s, Vt = randomized_svd(A, k, oversample=p, n_iter=1, seed=seed)
        over["oversample_%d" % p] = _r(spectral_norm_error(A, U, s, Vt) / best_spec, 4)
    return {"item": "021-randomised-svd", "seed": seed, "shape": list(A.shape), "k": k,
            "optimal_spectral_error_s_k_plus_1": _r(best_spec, 4),
            "by_power_iterations": rows,
            "spectral_error_over_optimal_by_oversampling_n_iter_1": over}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
