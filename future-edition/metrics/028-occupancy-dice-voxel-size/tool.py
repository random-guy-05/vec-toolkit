#!/usr/bin/env python3
"""Toolkit 028: occupancy Dice depends on voxel size and grid origin.

Illustrative reimplementation; check veckit for the official definition.
Occupancy = set of voxels holding at least one cell; Dice = 2|A n B|/(|A|+|B|).
Tiny voxels make any two independent samples disjoint (Dice -> 0); huge voxels
make everything overlap (Dice -> 1). Discrimination lives in between.
"""
import argparse
import json

import numpy as np


def occupancy(x, voxel, origin=None):
    origin = np.zeros(x.shape[1]) if origin is None else np.asarray(origin, float)
    idx = np.floor((x - origin) / voxel).astype(np.int64)
    return set(map(tuple, idx))


def dice(a, b):
    if not a and not b:
        return 1.0
    return 2.0 * len(a & b) / (len(a) + len(b))


def occupancy_dice(x, y, voxel, origin=None):
    return dice(occupancy(x, voxel, origin), occupancy(y, voxel, origin))


def ellipsoid(rng, n, axes=(2.0, 1.2, 1.0)):
    v = rng.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    return v * (rng.random(n) ** (1 / 3))[:, None] * np.array(axes)


def run(seed=7, n=1500, n_origins=8):
    rng = np.random.default_rng(seed)
    t = ellipsoid(rng, n)
    same = ellipsoid(rng, n)
    wrong = ellipsoid(rng, n) * 1.15
    sizes = [0.01, 0.03, 0.06, 0.12, 0.25, 0.5, 1.0, 20.0]
    sweep = []
    for v in sizes:
        # average over random grid origins so the sweep is not a grid-phase artefact
        origins = rng.random((n_origins, 3)) * v
        ds = np.array([occupancy_dice(same, t, v, o) for o in origins])
        dw = np.array([occupancy_dice(wrong, t, v, o) for o in origins])
        sweep.append({"voxel": v, "dice_same_shape": round(float(ds.mean()), 4),
                      "dice_scaled_1.15": round(float(dw.mean()), 4),
                      "gap": round(float((ds - dw).mean()), 4),
                      "origin_range_same_shape": round(float(ds.max() - ds.min()), 4)})
    best = max(sweep, key=lambda r: r["gap"])["voxel"]
    return {
        "item": "028-occupancy-dice-voxel-size",
        "seed": seed,
        "n_cells_each": n,
        "sweep": sweep,
        "most_discriminating_voxel": best,
        "note": "illustrative reimplementation; check veckit for the official definition",
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
