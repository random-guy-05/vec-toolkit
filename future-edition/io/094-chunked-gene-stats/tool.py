"""Exact per-gene statistics over a matrix too large for memory, one row-chunk at a time.

Mean and variance use the Chan et al. pairwise merge of (count, mean, M2), which equals the
full-matrix result for any chunking and is numerically stable; the naive sum / sum-of-squares
formula in float32 loses everything for genes with a large offset. Also tracks min, max,
non-zero counts and per-cell totals. Works on np.memmap or np.load(..., mmap_mode="r").
NumPy + stdlib only.
"""
import argparse
import json
import math
import os
import tempfile

import numpy as np


class RunningStats:
    def __init__(self, g):
        self.n = 0
        self.mean = np.zeros(g)
        self.m2 = np.zeros(g)
        self.min = np.full(g, np.inf)
        self.max = np.full(g, -np.inf)
        self.nnz = np.zeros(g, dtype=np.int64)

    def update(self, chunk):
        c = np.asarray(chunk, dtype=np.float64)
        o = RunningStats(c.shape[1])
        o.n = c.shape[0]
        o.mean = c.mean(0)
        o.m2 = ((c - o.mean) ** 2).sum(0)
        o.min, o.max = c.min(0), c.max(0)
        o.nnz = (c != 0).sum(0)
        self.merge(o)
        return self

    def merge(self, o):
        if o.n == 0:
            return self
        n = self.n + o.n
        d = o.mean - self.mean
        self.mean = self.mean + d * (o.n / n)
        self.m2 = self.m2 + o.m2 + d * d * (self.n * o.n / n)
        self.n = n
        self.min, self.max = np.minimum(self.min, o.min), np.maximum(self.max, o.max)
        self.nnz = self.nnz + o.nnz
        return self

    def var(self, ddof=0):
        return self.m2 / (self.n - ddof)


def chunked_stats(X, chunk_rows=1000):
    """Return (RunningStats, per_cell_totals). X can be a memmap; only one chunk is in RAM."""
    st = RunningStats(X.shape[1])
    totals = np.empty(X.shape[0])
    for s in range(0, X.shape[0], chunk_rows):
        c = np.asarray(X[s:s + chunk_rows])
        st.update(c)
        totals[s:s + len(c)] = c.sum(1, dtype=np.float64)
    return st, totals


def naive_var_float32(X, chunk_rows=1000):
    s = np.zeros(X.shape[1], dtype=np.float32)
    q = np.zeros(X.shape[1], dtype=np.float32)
    for i in range(0, X.shape[0], chunk_rows):
        c = np.asarray(X[i:i + chunk_rows], dtype=np.float32)
        s += c.sum(0, dtype=np.float32)
        q += (c * c).sum(0, dtype=np.float32)
    n = np.float32(X.shape[0])
    return q / n - (s / n) ** 2


def make_matrix(rng, n, g):
    X = rng.gamma(0.5, 2.0, (n, g)) * (rng.random((n, g)) < 0.4)
    X[:, :10] = 1.0e4 + rng.normal(0, 1.0, (n, 10))   # large-offset columns (e.g. uncentred coords/intensity)
    return X.astype(np.float32)


def _j(o):
    if isinstance(o, dict):
        return {str(k): _j(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_j(v) for v in o]
    if isinstance(o, np.generic):
        o = o.item()
    if isinstance(o, float):
        return float(f"{o:.6g}") if math.isfinite(o) else None
    return o


def run(seed=7, n=20000, g=300, chunk_rows=1500):
    rng = np.random.default_rng(seed)
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "X.f32")
        mm = np.memmap(path, dtype=np.float32, mode="w+", shape=(n, g))
        for s in range(0, n, 5000):                    # write in pieces too
            mm[s:s + 5000] = make_matrix(rng, min(5000, n - s), g)
        mm.flush(); del mm
        X = np.memmap(path, dtype=np.float32, mode="r", shape=(n, g))
        st, totals = chunked_stats(X, chunk_rows)
        full = np.asarray(X, dtype=np.float64)          # only for the check below
        ref_var, ref_mean = full.var(0), full.mean(0)
        naive = naive_var_float32(X, chunk_rows).astype(np.float64)
        res = {
            "seed": seed, "shape": [n, g], "chunk_rows": chunk_rows,
            "chunk_MiB": chunk_rows * g * 4 / 2 ** 20, "full_MiB": n * g * 4 / 2 ** 20,
            "max_rel_err_mean": float(np.max(np.abs(st.mean - ref_mean) / np.maximum(np.abs(ref_mean), 1e-12))),
            "max_rel_err_var": float(np.max(np.abs(st.var() - ref_var) / ref_var)),
            "nnz_exact": bool(np.array_equal(st.nnz, (full != 0).sum(0))),
            "totals_max_abs_err": float(np.abs(totals - full.sum(1)).max()),
            "offset_genes_true_var": float(ref_var[:10].mean()),
            "offset_genes_naive_f32_var": float(naive[:10].mean()),
            "offset_genes_naive_rel_err": float(np.median(np.abs(naive[:10] - ref_var[:10]) / ref_var[:10])),
            "offset_genes_chunked_rel_err": float(np.median(np.abs(st.var()[:10] - ref_var[:10]) / ref_var[:10])),
        }
        del X, full
    return _j(res)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
