#!/usr/bin/env python3
"""Methods Kit 017: PCA on sparse counts without densifying, by implicit centring.

PCA needs the gene-centred matrix Xc = X - 1 mu^T, but centring turns every zero into
-mu_g, so a sparse count matrix becomes dense. A matrix-free solver never needs Xc
itself, only products with it:
    Xc V   = X V   - 1 (mu^T V)
    Xc^T U = X^T U - mu (1^T U)
Both use the sparse X plus one rank-one correction. This item stores X in CSR form
(three NumPy arrays), wraps the centred (and optionally gene-scaled) operator, and
finds the top principal components by randomised subspace iteration. It is checked
against a dense SVD of the explicitly centred matrix, and shows what goes wrong if the
centring is skipped.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


class CSR:
    """Compressed sparse row matrix: row i holds data[indptr[i]:indptr[i+1]] at columns indices[...]."""

    def __init__(self, data, indices, indptr, shape):
        self.data = np.asarray(data, float)
        self.indices = np.asarray(indices, np.int64)
        self.indptr = np.asarray(indptr, np.int64)
        self.shape = tuple(shape)
        self.rows = np.repeat(np.arange(self.shape[0]), np.diff(self.indptr))   # row id of every stored value

    @classmethod
    def from_dense(cls, X):
        X = np.asarray(X, float)
        r, c = np.nonzero(X)
        indptr = np.r_[0, np.cumsum(np.bincount(r, minlength=X.shape[0]))]
        return cls(X[r, c], c, indptr, X.shape)

    def to_dense(self):
        out = np.zeros(self.shape)
        out[self.rows, self.indices] = self.data
        return out

    @property
    def nbytes(self):
        return self.data.nbytes + self.indices.nbytes + self.indptr.nbytes + self.rows.nbytes

    def map_values(self, f):
        """Apply f elementwise to stored values; only valid when f(0) == 0 (e.g. log1p)."""
        return CSR(f(self.data), self.indices, self.indptr, self.shape)

    def matmat(self, V):
        """X @ V for V of shape (n_cols, r)."""
        V = V.reshape(self.shape[1], -1)
        return np.column_stack([
            np.bincount(self.rows, weights=self.data * v[self.indices], minlength=self.shape[0])
            for v in V.T
        ])

    def rmatmat(self, U):
        """X.T @ U for U of shape (n_rows, r)."""
        U = U.reshape(self.shape[0], -1)
        return np.column_stack([
            np.bincount(self.indices, weights=self.data * u[self.rows], minlength=self.shape[1])
            for u in U.T
        ])

    def col_mean(self):
        return np.bincount(self.indices, weights=self.data, minlength=self.shape[1]) / self.shape[0]

    def col_sd(self):
        m2 = np.bincount(self.indices, weights=self.data ** 2, minlength=self.shape[1]) / self.shape[0]
        return np.sqrt(np.maximum(m2 - self.col_mean() ** 2, 0.0))


class CentredOperator:
    """The matrix (X - 1 mu^T) diag(1/scale), applied without forming it."""

    def __init__(self, X, centre=True, scale=False):
        self.X = X
        self.shape = X.shape
        self.mu = X.col_mean() if centre else np.zeros(X.shape[1])
        if scale:
            sd = X.col_sd()
            self.inv = np.where(sd > 0, 1.0 / np.where(sd > 0, sd, 1.0), 0.0)
        else:
            self.inv = np.ones(X.shape[1])
        self.n_products = 0

    def matmat(self, V):
        self.n_products += V.shape[1]
        W = V * self.inv[:, None]
        return self.X.matmat(W) - np.outer(np.ones(self.shape[0]), self.mu @ W)

    def rmatmat(self, U):
        self.n_products += U.shape[1]
        return (self.X.rmatmat(U) - np.outer(self.mu, U.sum(0))) * self.inv[:, None]


def randomized_pca(A, k=10, oversample=10, n_power=4, seed=0):
    """Top-k SVD of an operator A (with matmat / rmatmat) by randomised subspace iteration.

    Halko, Martinsson & Tropp (2011), Algorithm 4.4: Q = orth(A G); repeat n_power times
    Q = orth(A orth(A^T Q)); then the SVD of the small matrix B = Q^T A.
    Returns U (n, k), s (k,), Vt (k, p); scores are U * s.
    """
    rng = np.random.default_rng(seed)
    if not 1 <= k <= min(A.shape) or min(oversample, n_power) < 0:
        raise ValueError("rank must fit the matrix and iteration parameters must be nonnegative")
    width = min(k + oversample, *A.shape)
    G = rng.normal(size=(A.shape[1], width))
    Q, _ = np.linalg.qr(A.matmat(G))
    for _ in range(n_power):
        W, _ = np.linalg.qr(A.rmatmat(Q))
        Q, _ = np.linalg.qr(A.matmat(W))
    B = A.rmatmat(Q).T                                            # (k + p, n_cols) = Q^T A
    Ub, s, Vt = np.linalg.svd(B, full_matrices=False)
    return Q @ Ub[:, :k], s[:k], Vt[:k]


def max_principal_angle(V1, V2):
    """Largest principal angle (radians) between the row spaces of V1 and V2 (k x p each)."""
    Q1, _ = np.linalg.qr(V1.T)
    Q2, _ = np.linalg.qr(V2.T)
    c = np.linalg.svd(Q1.T @ Q2, compute_uv=False)
    return float(np.arccos(np.clip(c.min(), -1.0, 1.0)))


def simulate(seed, n_cells=2000, n_genes=1000, n_types=11):
    """Poisson counts from n_types expression profiles with variable depth, stored as CSR.

    Most genes have low means, so most entries are zero, as in droplet scRNA-seq.
    """
    rng = np.random.default_rng(seed)
    base = np.exp(rng.normal(np.log(0.08), 1.2, n_genes))
    prof = base * np.exp(rng.normal(0, 0.8, (n_types, n_genes)))
    typ = rng.integers(0, n_types, n_cells)
    depth = np.exp(rng.normal(0, 0.3, n_cells))
    counts = rng.poisson(depth[:, None] * prof[typ])
    return CSR.from_dense(counts), typ


def run_demo(seed=7, k=10):
    X, typ = simulate(seed)
    L = X.map_values(np.log1p)                                     # log1p keeps zeros at zero
    dense = L.to_dense()
    Dc = dense - dense.mean(0)
    _, s_ref, Vt_ref = np.linalg.svd(Dc, full_matrices=False)
    s_ref, Vt_ref = s_ref[:k], Vt_ref[:k]
    by_q = {}
    for q in (0, 1, 2, 4):
        A = CentredOperator(L)
        _, s, Vt = randomized_pca(A, k, n_power=q, seed=seed)
        by_q[str(q)] = {"max_rel_singular_value_error": float("%.3g" % np.max(np.abs(s - s_ref) / s_ref)),
                        "max_principal_angle_deg": _r(np.degrees(max_principal_angle(Vt, Vt_ref)), 3),
                        "operator_products": A.n_products}
    A0 = CentredOperator(L, centre=False)
    _, s0, Vt0 = randomized_pca(A0, k, n_power=4, seed=seed)
    mu = L.col_mean()
    return {"item": "017-sparse-pca-implicit-centring", "seed": seed,
            "shape": list(L.shape), "fraction_nonzero": _r(len(L.data) / (L.shape[0] * L.shape[1]), 4),
            "memory_MB": {"csr": _r(L.nbytes / 1e6, 2), "dense_centred_float64": _r(Dc.nbytes / 1e6, 2)},
            "top_singular_values_dense_reference": [_r(v, 2) for v in s_ref[:5]],
            "implicit_centring_by_power_iterations": by_q,
            "without_centring": {
                "abs_cosine_first_component_with_gene_mean": _r(abs(Vt0[0] @ mu) / np.linalg.norm(mu), 3),
                "max_principal_angle_deg_vs_true_pcs": _r(np.degrees(max_principal_angle(Vt0, Vt_ref)), 2)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
