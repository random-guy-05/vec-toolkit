"""Reduce a prediction to a cell cap while keeping cell-type composition and spatial density.

Two-level proportional stratified sampling: largest-remainder (Hamilton) apportionment of
the cap across cell types, then within each type across spatial voxels, then random cells
inside each voxel. Compared against uniform random subsampling. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def apportion(counts, total, min_per_group=0):
    """Largest-remainder apportionment of `total` items across groups of size `counts`.

    With min_per_group=0 every allocation is floor or ceil of total*count/N (quota rule).
    min_per_group>0 guarantees min(min_per_group, count) per non-empty group when feasible.
    """
    counts = np.asarray(counts, dtype=np.int64)
    N = int(counts.sum())
    if not 0 <= total <= N:
        raise ValueError(f"total {total} outside [0, {N}]")
    if total == 0:
        return np.zeros_like(counts)
    q = total * counts / N
    alloc = np.minimum(np.floor(q).astype(np.int64), counts)
    floor_m = np.minimum(min_per_group, counts)
    if floor_m.sum() > total:
        raise ValueError("min_per_group infeasible for this total")
    alloc = np.maximum(alloc, floor_m)
    while alloc.sum() > total:                     # minimums pushed us over: shave largest
        cand = np.flatnonzero(alloc > floor_m)
        alloc[cand[np.argmax(alloc[cand] - q[cand])]] -= 1
    rem = q - alloc
    while alloc.sum() < total:
        cand = np.flatnonzero(alloc < counts)
        alloc[cand[np.argmax(rem[cand])]] += 1
        rem = q - alloc
    return alloc


def voxel_ids(coords, h, shift=0.0):
    """Dense voxel index per cell; `shift` (in units of h) moves the grid origin."""
    v = np.floor((coords - coords.min(0)) / h + shift).astype(np.int64)
    _, inv = np.unique(v, axis=0, return_inverse=True)
    return inv.ravel()


def stratified_cap(labels, cap, coords=None, *, voxel=None, min_per_group=1, rng=None):
    """Return sorted indices of `cap` cells. labels: per-cell group; coords optional (n x d)."""
    rng = np.random.default_rng(rng)
    labels = np.asarray(labels)
    n = len(labels)
    if cap >= n:
        return np.arange(n)
    groups, inv = np.unique(labels, return_inverse=True)
    inv = inv.ravel()
    alloc = apportion(np.bincount(inv, minlength=len(groups)), cap, min_per_group)
    if coords is not None:
        coords = np.asarray(coords, dtype=float)
        if voxel is None:
            vol = np.prod(np.maximum(np.ptp(coords, 0), 1e-12))
            voxel = (vol / cap) ** (1 / coords.shape[1]) * 2.0
        vid = voxel_ids(coords, voxel)
    keep = []
    for gi, k in enumerate(alloc):
        members = np.flatnonzero(inv == gi)
        if k == 0:
            continue
        if coords is None:
            keep.append(rng.choice(members, k, replace=False)); continue
        vu, vinv = np.unique(vid[members], return_inverse=True)
        vinv = vinv.ravel()
        valloc = apportion(np.bincount(vinv, minlength=len(vu)), int(k))
        for vj, kk in enumerate(valloc):
            if kk:
                keep.append(rng.choice(members[vinv == vj], kk, replace=False))
    return np.sort(np.concatenate(keep))


def composition_l1(labels, idx):
    groups, inv = np.unique(labels, return_inverse=True)
    full = np.bincount(inv.ravel(), minlength=len(groups)) / len(labels)
    sub = np.bincount(inv.ravel()[idx], minlength=len(groups)) / len(idx)
    return float(np.abs(full - sub).sum())


def density_l1(vid, idx):
    full = np.bincount(vid) / len(vid)
    sub = np.bincount(vid[idx], minlength=len(full)) / len(idx)
    return float(np.abs(full - sub).sum())


def make_embryo(rng, n=20000):
    p = np.array([0.40, 0.25, 0.15, 0.12, 0.077, 0.003])
    lab = rng.choice(len(p), n, p=p)
    centres = rng.normal(0, 120, size=(len(p), 3))
    coords = centres[lab] + rng.normal(0, 60, size=(n, 3)) * np.array([1.0, 0.8, 0.5])
    return np.array([f"type{k}" for k in lab]), coords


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


def run(seed=7, n=20000, cap=2500, reps=20):
    rng = np.random.default_rng(seed)
    labels, coords = make_embryo(rng, n)
    h = (np.prod(np.ptp(coords, 0)) / cap) ** (1 / 3) * 2.0
    # density scored on the stratification grid (optimistic) and on a half-voxel-shifted grid
    vid_same = voxel_ids(coords, h)
    vid = voxel_ids(coords, h, shift=0.5)
    rare = labels == "type5"
    res = {"uniform": [], "stratified": []}
    for r in range(reps):
        u = np.sort(rng.choice(n, cap, replace=False))
        s = stratified_cap(labels, cap, coords, voxel=h, rng=rng)
        for key, idx in (("uniform", u), ("stratified", s)):
            res[key].append((composition_l1(labels, idx), density_l1(vid, idx), int(rare[idx].sum()),
                             density_l1(vid_same, idx)))
    summ = {}
    for key, v in res.items():
        v = np.array(v, dtype=float)
        summ[key] = {"composition_l1_mean": float(v[:, 0].mean()),
                     "density_l1_same_grid": float(v[:, 3].mean()),
                     "density_l1_shifted_grid": float(v[:, 1].mean()),
                     "rare_kept_min": int(v[:, 2].min()), "rare_kept_max": int(v[:, 2].max())}
    return _j({"seed": seed, "n_cells": n, "cap": cap, "reps": reps,
               "rare_type_cells": int(rare.sum()), "rare_expected_quota": float(cap * rare.mean()),
               "n_eval_voxels": int(vid.max() + 1), **summ,
               "composition_l1_ratio": summ["stratified"]["composition_l1_mean"] / summ["uniform"]["composition_l1_mean"],
               "density_l1_ratio_same_grid": summ["stratified"]["density_l1_same_grid"] / summ["uniform"]["density_l1_same_grid"],
               "density_l1_ratio_shifted_grid": summ["stratified"]["density_l1_shifted_grid"] / summ["uniform"]["density_l1_shifted_grid"]})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
