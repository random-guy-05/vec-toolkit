#!/usr/bin/env python3
"""Toolkit 105: a consensus occupancy mask from several registered specimens.

Several replicate specimens of one stage, each sparsely sampled and slightly
misregistered, are voxelised on a common grid. The per-voxel occupancy
frequency is thresholded at q. No fixed q is right at every voxel size: with
many cells per voxel, partly-inside boundary voxels get occupied and the shape
inflates; with few, interior voxels stay empty and it erodes. The half-voxel
rule sets q to the closed-form chance that a voxel half inside the shape holds
a cell, q* = 1 - (1 - h^3 / (2 V))^n, which picks the right regime.
Synthetic data only. NumPy + stdlib.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def random_small_rotation(rng, deg):
    v = rng.normal(size=3)
    v *= np.radians(deg) / np.linalg.norm(v)
    th = np.linalg.norm(v)
    k = v / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K


def make_grid(clouds, h, pad=1):
    """Common grid covering all clouds: (origin, shape, h)."""
    lo = np.min([c.min(0) for c in clouds], 0) - pad * h
    hi = np.max([c.max(0) for c in clouds], 0) + pad * h
    shape = tuple(int(s) for s in np.ceil((hi - lo) / h).astype(int))
    return lo, shape, float(h)


def occupancy(X, grid):
    """Boolean voxel grid, True where at least one cell falls."""
    origin, shape, h = grid
    idx = np.floor((X - origin) / h).astype(int)
    ok = np.all((idx >= 0) & (idx < np.array(shape)), 1)
    occ = np.zeros(shape, bool)
    occ[tuple(idx[ok].T)] = True
    return occ


def occupancy_frequency(clouds, grid):
    """Fraction of specimens that occupy each voxel."""
    return np.mean([occupancy(c, grid) for c in clouds], 0)


def consensus_mask(freq, q):
    """Voxels occupied in at least a fraction q of specimens (q > 0)."""
    return freq >= q - 1e-12


def dice(a, b):
    s = a.sum() + b.sum()
    return float(2.0 * np.logical_and(a, b).sum() / s) if s else 1.0


def expected_fill_fraction(n_cells, volume, h):
    """P(an interior voxel of side h holds >= 1 of n uniform cells)."""
    return 1.0 - (1.0 - h ** 3 / volume) ** n_cells


def half_voxel_threshold(n_cells, volume, h, n_specimens):
    """q* = P(a voxel with half its volume inside holds >= 1 cell), rounded to
    the nearest reachable level k / K (at least 1 / K)."""
    p = expected_fill_fraction(n_cells, 2.0 * volume, h)
    k = min(n_specimens, max(1, int(round(p * n_specimens))))
    return k / n_specimens


def voxel_centres(grid):
    origin, shape, h = grid
    axes = [origin[i] + h * (np.arange(shape[i]) + 0.5) for i in range(3)]
    return np.stack(np.meshgrid(*axes, indexing="ij"), -1)


def inside_ellipsoid(P, axes):
    return ((P / np.asarray(axes)) ** 2).sum(-1) <= 1.0


def fully_inside_voxels(grid, axes):
    """Voxels whose 8 corners lie inside the ellipsoid."""
    C = voxel_centres(grid)
    h = grid[2]
    ok = np.ones(C.shape[:3], bool)
    for dx in (-0.5, 0.5):
        for dy in (-0.5, 0.5):
            for dz in (-0.5, 0.5):
                ok &= inside_ellipsoid(C + h * np.array([dx, dy, dz]), axes)
    return ok


def sample_ellipsoid(rng, n, axes):
    u = rng.normal(size=(n, 3))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    return u * (rng.random(n) ** (1 / 3))[:, None] * np.asarray(axes)


def specimen(rng, n, axes, shift_sd=8.0, rot_deg=2.0, scale_sd=0.02, debris=0.005):
    """One replicate: uniform cells, small registration error, a little debris."""
    X = sample_ellipsoid(rng, n, axes)
    s = 1.0 + rng.normal(0, scale_sd)
    X = s * X @ random_small_rotation(rng, rot_deg).T + rng.normal(0, shift_sd, 3)
    k = int(round(debris * n))
    X[:k] = rng.uniform(-1.3, 1.3, (k, 3)) * np.asarray(axes)
    return X


RULES = ("union", "q_0.25", "majority_0.5", "q_0.75", "intersection", "half_voxel_rule")


def rule_threshold(rule, K, n_cells, volume, h):
    fixed = {"union": 1.0 / K, "q_0.25": 0.25, "majority_0.5": 0.5, "q_0.75": 0.75, "intersection": 1.0}
    return fixed[rule] if rule in fixed else half_voxel_threshold(n_cells, volume, h, K)


def evaluate(clouds, truth_axes, h, n_cells, extent):
    grid = make_grid([extent], h)
    truth = inside_ellipsoid(voxel_centres(grid), truth_axes)
    occs = [occupancy(c, grid) for c in clouds]
    freq = np.mean(occs, 0)
    K = len(clouds)
    V = 4.0 / 3.0 * np.pi * np.prod(truth_axes)
    rows = {}
    for rule in RULES:
        q = rule_threshold(rule, K, n_cells, V, h)
        m = consensus_mask(freq, q)
        loo = []  # leave one specimen out: predict the held-out specimen's occupancy
        for i in range(K):
            fo = np.mean([o for j, o in enumerate(occs) if j != i], 0)
            loo.append(dice(consensus_mask(fo, rule_threshold(rule, K - 1, n_cells, V, h)), occs[i]))
        rows[rule] = {"q": _r(q, 4), "dice_vs_true_shape": _r(dice(m, truth), 4),
                      "volume_ratio": _r(m.sum() / truth.sum(), 4),
                      "loo_dice_vs_held_out_specimen": _r(np.mean(loo), 4)}
    inner = fully_inside_voxels(grid, truth_axes)
    single_loo = np.mean([dice(occs[i], occs[j]) for i in range(K) for j in range(K) if i != j])
    best = max(rows, key=lambda k: rows[k]["dice_vs_true_shape"])
    return {
        "voxel_um": h, "cells_per_voxel": _r(n_cells * h ** 3 / V, 3),
        "fill_fraction_closed_form": _r(expected_fill_fraction(n_cells, V, h), 4),
        "fill_fraction_observed": _r(np.mean([o[inner].mean() for o in occs]), 4),
        "half_voxel_fill_closed_form": _r(expected_fill_fraction(n_cells, 2 * V, h), 4),
        "single_specimen": {"dice_vs_true_shape": _r(np.mean([dice(o, truth) for o in occs]), 4),
                            "volume_ratio": _r(np.mean([o.sum() for o in occs]) / truth.sum(), 4),
                            "dice_vs_another_specimen": _r(single_loo, 4)},
        "consensus": rows, "best_rule_vs_true_shape": best,
    }


def run_demo(seed=7, n_specimens=8, n_cells=6000):
    rng = np.random.default_rng(seed)
    axes = np.array([300.0, 200.0, 150.0])
    clouds = [specimen(rng, n_cells, axes) for _ in range(n_specimens)]
    extent = np.vstack([1.35 * axes, -1.35 * axes])
    return {"item": "105-consensus-occupancy", "seed": seed, "n_specimens": n_specimens,
            "cells_per_specimen": n_cells, "shape_axes_um": axes.tolist(),
            "registration_error": {"shift_sd_um": 8.0, "rotation_deg": 2.0, "scale_sd": 0.02},
            "coarse_voxels": evaluate(clouds, axes, 40.0, n_cells, extent),
            "fine_voxels": evaluate(clouds, axes, 15.0, n_cells, extent)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
