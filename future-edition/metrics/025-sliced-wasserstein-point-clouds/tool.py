#!/usr/bin/env python3
"""Toolkit 025: sliced Wasserstein distance between 3D point clouds.

A cheap optimal-transport distance for cell coordinates: project both clouds on
random directions and compare sorted 1D projections. It sees position,
orientation and scale (unlike pairwise-distance summaries), so it needs an
agreed coordinate frame. Not a challenge metric; a diagnostic to use next to them.
"""
import argparse
import json

import numpy as np


def random_directions(rng, n_proj=256, d=3):
    v = rng.normal(size=(n_proj, d))
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def _quantiles(proj, m):
    q = (np.arange(m) + 0.5) / m
    return np.quantile(proj, q, axis=0)


def sliced_wasserstein(x, y, dirs, p=2):
    """(mean over directions of W_p^p between 1D projections)^(1/p).

    Equal sample sizes use exact sorted matching; unequal sizes use a common
    quantile grid of max(n, m) levels.
    """
    px, py = x @ dirs.T, y @ dirs.T
    if len(x) == len(y):
        qx, qy = np.sort(px, axis=0), np.sort(py, axis=0)
    else:
        m = max(len(x), len(y))
        qx, qy = _quantiles(px, m), _quantiles(py, m)
    return float(np.mean(np.abs(qx - qy) ** p) ** (1.0 / p))


def rotation_z(deg):
    a = np.deg2rad(deg)
    return np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1.0]])


def ellipsoid(rng, n, axes=(3.0, 1.5, 1.0)):
    v = rng.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1, keepdims=True)
    r = rng.random(n) ** (1 / 3)
    return v * r[:, None] * np.array(axes)


def run(seed=7, n=500):
    rng = np.random.default_rng(seed)
    dirs = random_directions(rng)
    x = ellipsoid(rng, n)
    rep = ellipsoid(rng, n)
    t = np.array([0.5, 0.0, 0.0])
    sw = lambda a, b: round(sliced_wasserstein(a, b, dirs), 4)
    rot = {f"{d}deg": sw(x, x @ rotation_z(d).T) for d in (0, 10, 30, 90)}
    sph = ellipsoid(rng, n, (1.5, 1.5, 1.5))
    rot_sphere = {f"{d}deg": sw(sph, sph @ rotation_z(d).T) for d in (0, 30, 90)}
    return {
        "item": "025-sliced-wasserstein-point-clouds",
        "seed": seed,
        "n_cells": n, "n_directions": int(len(dirs)),
        "replicate_noise_floor": sw(x, rep),
        "translation_0.5": {"sw2": sw(x, x + t),
                            "closed_form_|t|/sqrt(3)": round(float(np.linalg.norm(t) / np.sqrt(3)), 4),
                            "exact_given_directions": round(float(np.sqrt(np.mean((dirs @ t) ** 2))), 4)},
        "rotation_elongated_cloud": rot,
        "rotation_isotropic_cloud": rot_sphere,
        "scale_1.1_about_centre": sw(x, 1.1 * x),
        "unequal_n_replicate_300_vs_500": sw(rep[:300], x),
        "note": "sliced Wasserstein is a diagnostic here, not an official challenge metric",
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
