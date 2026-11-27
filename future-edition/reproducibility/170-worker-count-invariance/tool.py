"""Results that do not depend on the number of workers: fixed chunks, per-chunk seed streams, ordered reduction.

A generator that splits its work "one part per worker" and seeds each worker
with ``seed + worker_id`` gives a different file on a 4-core laptop and a
16-core cloud machine, even with a fixed seed. Three rules remove the
dependence: (1) split the work into chunks of a fixed size that does not
depend on the worker count; (2) give each chunk its own random stream
derived from (root seed, chunk index) with ``numpy.random.SeedSequence``;
(3) combine chunk results in chunk order with an order-independent reducer.
The demo runs both designs on a thread pool with 1, 2, 3, 4 and 8 workers.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from concurrent.futures import ThreadPoolExecutor

import numpy as np

N_GENES = 20


def simulate_cells(rng: np.random.Generator, n: int, mu: np.ndarray) -> np.ndarray:
    """Toy cell generator: Poisson counts with per-cell depth jitter."""
    depth = rng.lognormal(0.0, 0.3, size=(n, 1))
    return rng.poisson(mu[None, :] * depth).astype(np.int32)


def naive_parallel(seed: int, n_cells: int, workers: int, mu) -> np.ndarray:
    parts = np.array_split(np.arange(n_cells), workers)       # depends on worker count
    def job(w):
        rng = np.random.default_rng(seed + w)                   # stream depends on worker id
        return simulate_cells(rng, len(parts[w]), mu)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        results = list(ex.map(job, range(workers)))
    return np.concatenate(results)


def chunk_streams(seed: int, n_chunks: int) -> list[np.random.Generator]:
    """Stream i is a pure function of (seed, i): same chunk, same numbers."""
    return [np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(i,))) for i in range(n_chunks)]


def invariant_parallel(seed: int, n_cells: int, workers: int, mu, chunk_size: int = 128) -> np.ndarray:
    n_chunks = math.ceil(n_cells / chunk_size)
    sizes = [min(chunk_size, n_cells - i * chunk_size) for i in range(n_chunks)]
    def job(i):
        rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(i,)))
        return i, simulate_cells(rng, sizes[i], mu)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        results = dict(ex.map(job, range(n_chunks)))            # completion order irrelevant
    return np.concatenate([results[i] for i in range(n_chunks)])


def invariant_reduce(seed: int, n_cells: int, workers: int, mu, chunk_size: int = 128) -> float:
    """Mean library size via per-chunk partial sums combined with math.fsum."""
    n_chunks = math.ceil(n_cells / chunk_size)
    sizes = [min(chunk_size, n_cells - i * chunk_size) for i in range(n_chunks)]
    def job(i):
        rng = np.random.default_rng(np.random.SeedSequence(seed, spawn_key=(i,)))
        x = simulate_cells(rng, sizes[i], mu).sum(1).astype(np.float64) * 1e-3 + 1e-7
        return float(x.sum())
    with ThreadPoolExecutor(max_workers=workers) as ex:
        partial = list(ex.map(job, range(n_chunks)))
    return math.fsum(partial) / n_cells


def digest(a: np.ndarray) -> str:
    return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()[:16]


def demo(seed: int = 7, n_cells: int = 3000, worker_counts=(1, 2, 3, 4, 8)) -> dict:
    mu = np.random.default_rng(seed).gamma(1.0, 2.0, N_GENES)
    naive = {w: naive_parallel(seed, n_cells, w, mu) for w in worker_counts}
    inv = {w: invariant_parallel(seed, n_cells, w, mu) for w in worker_counts}
    red = {w: invariant_reduce(seed, n_cells, w, mu) for w in worker_counts}
    ref = naive[worker_counts[0]]
    return {
        "seed": seed, "n_cells": n_cells, "worker_counts": list(worker_counts),
        "naive": {
            "distinct_outputs": len({digest(a) for a in naive.values()}),
            "digest_by_workers": {str(w): digest(a) for w, a in naive.items()},
            "fraction_cells_changed_vs_1_worker": {str(w): float((a != ref).any(1).mean()) for w, a in naive.items()},
        },
        "invariant": {
            "distinct_outputs": len({digest(a) for a in inv.values()}),
            "digest_by_workers": {str(w): digest(a) for w, a in inv.items()},
            "reduction_distinct_values": len(set(red.values())),
        },
        "summary_statistics_still_agree": {
            "naive_mean_count_range": float(np.ptp([a.mean() for a in naive.values()])),
            "note": "the naive outputs are statistically equivalent but not byte-identical",
        },
    }


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
