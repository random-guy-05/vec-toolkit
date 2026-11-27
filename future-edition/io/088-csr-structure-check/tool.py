"""A minimal CSR sparse-matrix implementation plus a structural validator.

h5ad files often store X as a sparse group with three arrays (data, indices, indptr) and a
shape attribute. Broken or unusual structure (unsorted indices, duplicate entries, explicit
zeros, CSC read as CSR, int32 overflow) is silent until something downstream disagrees.
This item checks the structure, canonicalises it, and converts to/from dense. NumPy + stdlib.
"""
import argparse
import json
import math

import numpy as np


def csr_from_dense(A, index_dtype=np.int32):
    A = np.asarray(A)
    r, c = np.nonzero(A)
    indptr = np.zeros(A.shape[0] + 1, dtype=index_dtype)
    np.cumsum(np.bincount(r, minlength=A.shape[0]), out=indptr[1:])
    return A[r, c], c.astype(index_dtype), indptr


def csr_to_dense(data, indices, indptr, shape):
    """Duplicates are summed (the usual sparse-library convention)."""
    out = np.zeros(shape, dtype=np.result_type(data, np.float32) if data.dtype.kind == "f" else data.dtype)
    rows = np.repeat(np.arange(shape[0]), np.diff(indptr))
    np.add.at(out, (rows, indices), data)
    return out


def csr_row_sums(data, indptr):
    cs = np.concatenate([[0], np.cumsum(data, dtype=np.float64)])
    return cs[indptr[1:]] - cs[indptr[:-1]]


def csr_matvec(data, indices, indptr, v):
    rows = np.repeat(np.arange(len(indptr) - 1), np.diff(indptr))
    return np.bincount(rows, weights=data * v[indices], minlength=len(indptr) - 1)


def index_dtype_needed(nnz, n_cols):
    lim = np.iinfo(np.int32).max
    return "int32" if nnz <= lim and n_cols <= lim else "int64"


def check_csr(data, indices, indptr, shape):
    """Return a list of issue dicts. An empty list means structurally valid and canonical."""
    data, indices, indptr = map(np.asarray, (data, indices, indptr))
    n, m = shape
    iss = []

    def add(code, sev, count, detail):
        iss.append({"code": code, "severity": sev, "count": int(count), "detail": detail})

    if len(indptr) != n + 1:
        hint = " (length matches n_cols+1: CSC stored, read as CSR?)" if len(indptr) == m + 1 else ""
        add("indptr_length", "error", 1, f"len(indptr)={len(indptr)}, expected {n + 1}{hint}")
        return iss
    if indptr[0] != 0:
        add("indptr_start", "error", 1, f"indptr[0]={indptr[0]}")
    dec = int((np.diff(indptr) < 0).sum())
    if dec:
        add("indptr_decreasing", "error", dec, "indptr must be non-decreasing")
    if not (indptr[-1] == len(indices) == len(data)):
        add("nnz_mismatch", "error", 1, f"indptr[-1]={indptr[-1]}, len(indices)={len(indices)}, len(data)={len(data)}")
        return iss
    if dec or indptr[0] != 0:
        return iss
    oob = int(((indices < 0) | (indices >= m)).sum())
    if oob:
        add("index_out_of_range", "error", oob, f"column index outside [0, {m})")
        return iss
    if data.dtype.kind == "f":
        nf = int((~np.isfinite(data)).sum())
        if nf:
            add("nonfinite_data", "error", nf, "NaN/inf stored values")
    rows = np.repeat(np.arange(n), np.diff(indptr))
    same_row = rows[1:] == rows[:-1]
    unsorted = int((same_row & (indices[1:] < indices[:-1])).sum())
    if unsorted:
        add("unsorted_indices", "warn", unsorted, "column indices not ascending within a row")
    key = rows.astype(np.int64) * m + indices
    dup = len(key) - len(np.unique(key))
    if dup:
        add("duplicate_entries", "warn", dup, "same (row, col) stored more than once; readers sum them")
    ez = int((data == 0).sum())
    if ez:
        add("explicit_zeros", "warn", ez, "stored zeros inflate nnz and file size")
    if indices.dtype.itemsize < 8 and index_dtype_needed(len(data), m) == "int64":
        add("index_dtype_overflow", "error", 1, "nnz or n_cols exceeds int32")
    return iss


def canonicalise(data, indices, indptr, shape):
    """Sort indices, sum duplicates, drop explicit zeros. Returns new (data, indices, indptr)."""
    n, m = shape
    rows = np.repeat(np.arange(n), np.diff(indptr)).astype(np.int64)
    key = rows * m + np.asarray(indices, dtype=np.int64)
    uk, inv = np.unique(key, return_inverse=True)
    sd = np.zeros(len(uk), dtype=np.result_type(data, np.float64) if data.dtype.kind == "f" else data.dtype)
    np.add.at(sd, inv.ravel(), data)
    keep = sd != 0
    uk, sd = uk[keep], sd[keep].astype(data.dtype)
    r = uk // m
    newptr = np.zeros(n + 1, dtype=indptr.dtype)
    np.cumsum(np.bincount(r, minlength=n), out=newptr[1:])
    return sd, (uk % m).astype(indices.dtype), newptr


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


def make_counts(rng, n=300, m=120, density=0.1):
    A = (rng.random((n, m)) < density) * rng.poisson(3, (n, m))
    return A.astype(np.float32)


def corruptions(rng, A):
    d, i, p = csr_from_dense(A)
    n, m = A.shape
    out = []
    row = int(np.argmax(np.diff(p)))                   # a row with >= 2 entries
    a, b = int(p[row]), int(p[row]) + 1
    i2 = i.copy(); i2[[a, b]] = i2[[b, a]]; d2 = d.copy(); d2[[a, b]] = d2[[b, a]]
    out.append(("unsorted", d2, i2, p, "unsorted_indices"))
    i3 = i.copy(); i3[b] = i3[a]
    out.append(("duplicate", d, i3, p, "duplicate_entries"))
    d4 = d.copy(); d4[rng.choice(len(d), 3, replace=False)] = 0
    out.append(("explicit_zeros", d4, i, p, "explicit_zeros"))
    i5 = i.copy(); i5[-1] = m
    out.append(("out_of_range", d, i5, p, "index_out_of_range"))
    p6 = p.copy(); p6[n // 2] = p6[n // 2 + 1] + 1
    out.append(("indptr_decreasing", d, i, p6, "indptr_decreasing"))
    out.append(("truncated_data", d[:-1], i[:-1], p, "nnz_mismatch"))
    d7 = d.copy(); d7[0] = np.nan
    out.append(("nan_value", d7, i, p, "nonfinite_data"))
    dc, ic, pc = csr_from_dense(A.T)                   # CSC of A == CSR of A.T
    out.append(("csc_read_as_csr", dc, ic, pc, "indptr_length"))
    return out


def run(seed=7):
    rng = np.random.default_rng(seed)
    A = make_counts(rng)
    d, i, p = csr_from_dense(A)
    rows = []
    for name, dd, ii, pp, code in corruptions(rng, A):
        iss = check_csr(dd, ii, pp, A.shape)
        rec = {"case": name, "expected": code, "raised": ",".join(x["code"] for x in iss)}
        if code in ("unsorted_indices", "duplicate_entries", "explicit_zeros"):
            cd, ci, cp = canonicalise(dd, ii, pp, A.shape)
            rec["canonical_valid"] = check_csr(cd, ci, cp, A.shape) == []
            rec["canonical_equals_dense_sum"] = bool(np.array_equal(csr_to_dense(cd, ci, cp, A.shape),
                                                                    csr_to_dense(dd, ii, pp, A.shape)))
        rows.append(rec)
    v = rng.normal(size=A.shape[1])
    dense_b = A.nbytes
    csr_b = d.nbytes + i.nbytes + p.nbytes
    return _j({"seed": seed, "shape": list(A.shape), "nnz": int(len(d)), "density": len(d) / A.size,
               "roundtrip_exact": bool(np.array_equal(csr_to_dense(d, i, p, A.shape), A)),
               "row_sums_match": bool(np.allclose(csr_row_sums(d, p), A.sum(1))),
               "matvec_match": bool(np.allclose(csr_matvec(d, i, p, v), A.astype(np.float64) @ v)),
               "clean_issues": check_csr(d, i, p, A.shape), "bytes_dense": dense_b, "bytes_csr": csr_b,
               "index_dtype_for_3e9_nnz": index_dtype_needed(3_000_000_000, 32000),
               "corruptions": rows})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
