"""Plan the on-disk size of a prediction before writing it, and the largest cell count that fits.

Exact byte formulas for dense and CSR storage of X plus coordinates and names, the dense/CSR
break-even density, and a measured zlib compression ratio on a sample of your own matrix
(h5ad writers often use gzip-style compression per chunk). The budget in the demo is
illustrative: replace it with the limit on the official rules page. NumPy + stdlib only.
"""
import argparse
import json
import math
import zlib

import numpy as np


def bytes_dense(n, g, vb):
    return n * g * vb


def bytes_csr(n, nnz, vb, ib, pb):
    return nnz * (vb + ib) + (n + 1) * pb


def breakeven_density(n, g, vb, ib, pb):
    """Density at which CSR and dense X take the same bytes."""
    return (n * g * vb - (n + 1) * pb) / (n * g * (vb + ib))


def x_bytes(n, g, density, storage, vb, ib=4, pb=8):
    if storage == "dense":
        return bytes_dense(n, g, vb)
    return bytes_csr(n, int(round(density * n * g)), vb, ib, pb)


def other_bytes(n, g, coord_bytes=4, coord_dim=3, mean_cell_id_len=12, mean_gene_len=8):
    return n * coord_dim * coord_bytes + n * mean_cell_id_len + g * mean_gene_len


def max_cells(budget, g, density, storage, vb, ib=4, pb=8, ratio=1.0, **kw):
    """Largest n with ratio * (X + coords + names) <= budget (all terms are affine in n)."""
    f = lambda n: ratio * (x_bytes(n, g, density, storage, vb, ib, pb) + other_bytes(n, g, **kw))
    lo, hi = 0, 1
    while f(hi) <= budget:
        hi *= 2
        if hi > 10 ** 12:
            break
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (mid, hi) if f(mid) <= budget else (lo, mid)
    return lo


def zlib_ratio(sample, level=4):
    raw = np.ascontiguousarray(sample).tobytes()
    return len(zlib.compress(raw, level)) / len(raw)


def sample_matrix(rng, n, g, density, kind):
    mask = rng.random((n, g)) < density
    counts = mask * (1 + rng.poisson(rng.lognormal(0, 1.0, g), (n, g)))
    if kind == "counts":
        return counts.astype(np.float32)
    norm = counts / np.maximum(counts.sum(1, keepdims=True), 1) * 1e4
    return np.log1p(norm).astype(np.float32)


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


def run(seed=7, budget=500 * 2 ** 20):
    rng = np.random.default_rng(seed)
    scenarios = [("scRNA_like", 30000, 32000, 0.06), ("panel_like", 60000, 500, 0.35)]
    out = []
    for name, n, g, dens in scenarios:
        rows = []
        samples = {k: sample_matrix(rng, 200, g, dens, k) for k in ("counts", "log1p_cp10k")}
        cfgs = [("counts", "dense", 4), ("counts", "csr", 4), ("counts", "csr", 2),
                ("log1p_cp10k", "dense", 4), ("log1p_cp10k", "csr", 4)]
        for kind, storage, vb in cfgs:
            S = samples[kind]
            measured = float((S != 0).mean())
            Sd = S.astype(np.float16 if vb == 2 else np.float32)
            if storage == "dense":
                r = zlib_ratio(Sd[:60])
            else:
                nzv = Sd[Sd != 0]
                idx = np.nonzero(Sd)[1].astype(np.int32)
                r = zlib_ratio(np.concatenate([nzv.view(np.uint8), idx.view(np.uint8)]))
            raw = x_bytes(n, g, measured, storage, vb) + other_bytes(n, g)
            rows.append({"config": f"{kind}/{storage}/float{8 * vb}",
                         "raw_MiB": raw / 2 ** 20, "zlib_ratio": r, "est_compressed_MiB": raw * r / 2 ** 20,
                         "fits_raw": raw <= budget,
                         "max_cells_raw": max_cells(budget, g, measured, storage, vb),
                         "max_cells_compressed": max_cells(budget, g, measured, storage, vb, ratio=r)})
        out.append({"scenario": name, "n_cells": n, "n_genes": g, "density": dens,
                    "breakeven_density_f32_i32": breakeven_density(n, g, 4, 4, 8), "configs": rows})
    return _j({"seed": seed, "illustrative_budget_MiB": budget / 2 ** 20, "scenarios": out,
               "note": "compressed sizes are estimates from zlib on a sample; HDF5 chunking/filters differ"})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
