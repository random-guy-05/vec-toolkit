"""Floating-point summation order: how much it moves a float32 sum, and when that flips a decision.

Parallel code, a different BLAS, a different chunk size or simply shuffled
rows change the order in which numbers are added. In float32 that changes
the last bits of a sum, which is harmless for a score but not for a hard
decision taken on near-tied values: top-k gene selection, thresholding,
argmax cell-type calls. This item measures the spread of a float32 sum over
many addition orders, checks it against the classical error bound
|s_hat - s| <= gamma_{n-1} * sum|x_i| with gamma_m = m*u/(1-m*u), u = 2^-24,
and shows order-independent alternatives (math.fsum; exact ranking with an
explicit tie-break).
"""
from __future__ import annotations

import argparse
import json
import math

import numpy as np

U32 = 2.0 ** -24


def gamma(m: int, u: float = U32) -> float:
    return m * u / (1 - m * u)


def order_variants(x: np.ndarray, rng, n_shuffles: int = 6, workers=(1, 2, 3, 4, 8)) -> dict:
    """float32 sums of the same numbers under different addition orders."""
    out = {
        "numpy_pairwise": np.sum(x),
        "numpy_pairwise_reversed": np.sum(x[::-1]),
        "sequential_left_to_right": np.cumsum(x)[-1],
        "sequential_right_to_left": np.cumsum(x[::-1])[-1],
    }
    for i in range(n_shuffles):
        out[f"shuffled_{i}"] = np.sum(x[rng.permutation(x.size)])
    for t in workers:
        acc = np.float32(0)
        for chunk in np.array_split(x, t):
            acc = np.float32(acc + np.sum(chunk))
        out[f"chunked_{t}_workers"] = acc
    return {k: np.float32(v) for k, v in out.items()}


def exact_sum(x) -> float:
    """Correctly rounded float64 sum, independent of order (math.fsum)."""
    return math.fsum(np.asarray(x, dtype=np.float64).tolist())


def top_k(values: np.ndarray, names: list[str], k: int) -> list[str]:
    """Descending by value, ties broken by name, so equal values give one answer."""
    order = sorted(range(len(names)), key=lambda j: (-values[j], names[j]))
    return [names[j] for j in order[:k]]


def demo(seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    n = 200_000
    x = (rng.lognormal(0, 2, n) * rng.choice([-1, 1], n, p=[0.45, 0.55])).astype(np.float32)
    s = exact_sum(x)
    var = order_variants(x, rng)
    vals = np.array([float(v) for v in var.values()])
    bound = gamma(n - 1) * float(np.abs(x.astype(np.float64)).sum())
    errs = np.abs(vals - s)

    shuffled_fsums = {exact_sum(x[rng.permutation(n)]) for _ in range(4)}

    # Decision flip: genes come in exactly tied pairs (column b is a row-permutation of a).
    cells, pairs, k = 3000, 60, 31   # odd k: the cut falls inside a tied pair
    base = rng.gamma(0.6, 1.0, (cells, pairs)).astype(np.float32)
    perm = rng.permutation(cells)
    X = np.empty((cells, 2 * pairs), np.float32)
    X[:, 0::2], X[:, 1::2] = base, base[perm]
    names = [f"g{j:03d}" for j in range(2 * pairs)]
    naive_sets, exact_sets = set(), set()
    for _ in range(8):
        rows = rng.permutation(cells)
        m32 = X[rows].sum(0) / np.float32(cells)                     # float32, row-order dependent
        naive_sets.add(tuple(sorted(np.argsort(-m32, kind="stable")[:k].tolist())))
        mex = np.array([exact_sum(X[rows, j]) for j in range(X.shape[1])]) / cells
        exact_sets.add(tuple(top_k(mex, names, k)))
    return {
        "seed": seed,
        "n_values": n,
        "addition_orders_tried": len(var),
        "distinct_float32_results": int(len(set(vals.tolist()))),
        "relative_spread": float((vals.max() - vals.min()) / abs(s)),
        "max_abs_error_vs_exact": float(errs.max()),
        "error_bound_gamma_n": float(bound),
        "all_within_bound": bool((errs <= bound).all()),
        "error_as_fraction_of_bound": float(errs.max() / bound),
        "fsum_distinct_over_shuffles": len(shuffled_fsums),
        "top_k_selection": {
            "k": k, "row_orders_tried": 8,
            "distinct_sets_float32_argsort": len(naive_sets),
            "distinct_sets_exact_sum_with_name_tiebreak": len(exact_sets),
        },
    }


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
