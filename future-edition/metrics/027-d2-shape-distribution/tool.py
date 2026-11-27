#!/usr/bin/env python3
"""Toolkit 027: D2 shape distribution: what it is blind to by construction.

Illustrative reimplementation; check veckit for the official definition.
D2 = histogram of pairwise distances between cells (optionally divided by the
mean distance). It is invariant to rotation, translation and mirroring, ignores
expression entirely, and two non-congruent clouds can share one exactly.
"""
import argparse
import json

import numpy as np


def pair_distances(x):
    i, j = np.triu_indices(len(x), 1)
    return np.linalg.norm(x[i] - x[j], axis=1)


def d2_hist(x, bins=40, normalise=True, rmax=None):
    d = pair_distances(x)
    if normalise:
        d = d / d.mean()
        rmax = 3.0 if rmax is None else rmax
    elif rmax is None:
        raise ValueError("rmax is required when normalise=False")
    h, _ = np.histogram(np.clip(d, 0, rmax * (1 - 1e-12)), bins=bins, range=(0, rmax))
    return h / h.sum()


def d2_distance(x, y, **kw):
    """Total-variation distance (0..1) between D2 histograms."""
    return float(0.5 * np.abs(d2_hist(x, **kw) - d2_hist(y, **kw)).sum())


def random_rotation(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q * np.sign(np.diag(r))
    if np.linalg.det(q) < 0:
        q[:, 0] *= -1
    return q


def ellipsoid(rng, n, axes=(2.0, 1.2, 1.0)):
    v = rng.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    return v * (rng.random(n) ** (1 / 3))[:, None] * np.array(axes)


HOMOMETRIC_A = np.array([0, 1, 4, 10, 12, 17], float)
HOMOMETRIC_B = np.array([0, 1, 8, 11, 13, 17], float)


def on_line(v):
    return np.stack([v, np.zeros_like(v), np.zeros_like(v)], 1)


def run(seed=7, n=500):
    rng = np.random.default_rng(seed)
    x = ellipsoid(rng, n)
    R = random_rotation(rng)
    moved = x @ R.T + np.array([5.0, -2.0, 1.0])
    mirror = x * np.array([-1.0, 1.0, 1.0])
    big = 1.25 * x
    longer = ellipsoid(rng, n, (2.6, 1.2, 1.0))
    a, b = on_line(HOMOMETRIC_A), on_line(HOMOMETRIC_B)
    raw = dict(normalise=False, rmax=6.0)
    floors = {}
    for m in (100, 250, 500):
        floors[str(m)] = round(float(np.mean([d2_distance(ellipsoid(rng, m), ellipsoid(rng, m)) for _ in range(5)])), 4)
    return {
        "item": "027-d2-shape-distribution",
        "seed": seed,
        "rigid_motion": round(d2_distance(x, moved), 6),
        "mirror_image": round(d2_distance(x, mirror), 6),
        "scale_1.25": {"raw_d2": round(d2_distance(x, big, **raw), 4),
                       "normalised_d2": round(d2_distance(x, big), 6)},
        "elongated_long_axis_2.0_to_2.6": round(d2_distance(x, longer), 4),
        "replicate_floor_by_n": floors,
        "homometric_pair": {
            "A": HOMOMETRIC_A.tolist(), "B": HOMOMETRIC_B.tolist(),
            "same_sorted_distances": bool(np.allclose(np.sort(pair_distances(a)), np.sort(pair_distances(b)))),
            "d2_distance": round(d2_distance(a, b, normalise=False, rmax=18.0, bins=18), 6),
            "congruent": False,
        },
        "note": "illustrative reimplementation; check veckit for the official definition",
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
