"""Subsample cells by hashing their ids, so the choice survives reordering and nests across caps.

u(id) = blake2b(salt + id) / 2^64 is a fixed pseudo-uniform number per cell. Keep the k cells
with the smallest u (exact count) or every cell with u < f (fraction). Unlike
rng.choice on row positions, membership does not change when rows are re-sorted, a smaller cap
is a subset of a larger one, and adding new cells barely disturbs the old selection.
NumPy + stdlib only.
"""
import argparse
import hashlib
import json
import math

import numpy as np


def hash_uniform(ids, salt="vec"):
    out = np.empty(len(ids), dtype=np.float64)
    pre = salt.encode() + b"\x1f"
    for i, s in enumerate(ids):
        d = hashlib.blake2b(pre + str(s).encode(), digest_size=8).digest()
        out[i] = int.from_bytes(d, "big") / 2.0 ** 64
    return out


def hash_keep_fraction(ids, fraction, salt="vec"):
    """Boolean mask; expected kept fraction = `fraction`, count is Binomial."""
    return hash_uniform(ids, salt) < fraction


def hash_top_k(ids, k, salt="vec"):
    """Indices (into ids, ascending) of the k cells with the smallest hash; ties by id string."""
    u = hash_uniform(ids, salt)
    order = np.lexsort((np.asarray([str(s) for s in ids]), u))
    return np.sort(order[:k])


def _sel(ids, idx):
    return {ids[i] for i in idx}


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


def run(seed=7, n=5000, k=1000):
    rng = np.random.default_rng(seed)
    ids = [f"cell_{int(x):08d}" for x in rng.choice(10 ** 8, n, replace=False)]
    labels = rng.choice(4, n, p=[.5, .3, .15, .05])
    perm = np.argsort(labels, kind="stable")          # e.g. rows re-sorted by cell type
    ids_b = [ids[i] for i in perm]
    salt = f"seed{seed}"
    # position-based random choice with the same seed in both orders
    r_a = _sel(ids, np.random.default_rng(seed).choice(n, k, replace=False))
    r_b = _sel(ids_b, np.random.default_rng(seed).choice(n, k, replace=False))
    h_a = _sel(ids, hash_top_k(ids, k, salt))
    h_b = _sel(ids_b, hash_top_k(ids_b, k, salt))
    small = _sel(ids, hash_top_k(ids, k // 2, salt))
    new_ids = ids + [f"new_{i:05d}" for i in range(n // 10)]
    h_new = _sel(new_ids, hash_top_k(new_ids, k, salt))
    other = _sel(ids, hash_top_k(ids, k, salt + "x"))
    frac = hash_keep_fraction(ids, 0.2, salt)
    lab_frac = [float(frac[labels == c].mean()) for c in range(4)]
    return _j({
        "seed": seed, "n": n, "k": k,
        "reorder_overlap_rng_positions": len(r_a & r_b) / k,
        "reorder_overlap_hash": len(h_a & h_b) / k,
        "nested_half_cap_subset": small <= h_a,
        "add_10pct_cells_old_kept": len(h_a & h_new) / k,
        "add_10pct_cells_expected_old_kept": n / (n + n // 10),
        "different_salt_overlap": len(h_a & other) / k,
        "fraction_mode_kept": float(frac.mean()), "fraction_mode_sd": math.sqrt(0.2 * 0.8 / n),
        "fraction_mode_by_label": lab_frac,
    })


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
