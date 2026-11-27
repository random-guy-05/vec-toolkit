#!/usr/bin/env python3
"""Toolkit 110: sampling cells uniformly inside and on an ellipsoid, and
checking the result against closed forms.

Volume: a uniform radius r = U crowds cells into the centre. The correct
radius is r = U^(1/3) on the unit ball, and a linear map to the ellipsoid keeps
the fill uniform. Surface: scaling uniform sphere points by the axes is NOT
uniform on the ellipsoid. The area element is abc * ||A^-1 u|| dOmega, so
accept each sphere point with probability a_min * ||A^-1 u||. Checks: the
unit-ball mean distance 36/35, the unit-sphere mean distance 4/3, the inner
half-radius share 1/8, closed-form spheroid areas, and the exact spheroid
z-distribution.
Synthetic data only. NumPy + stdlib.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def unit_sphere(rng, n):
    u = rng.normal(size=(n, 3))
    return u / np.linalg.norm(u, axis=1, keepdims=True)


def ball_wrong_radius(rng, n):
    """Common bug: radius uniform in [0, 1]."""
    return unit_sphere(rng, n) * rng.random(n)[:, None]


def ball_uniform(rng, n):
    return unit_sphere(rng, n) * (rng.random(n) ** (1.0 / 3.0))[:, None]


def ellipsoid_volume_uniform(rng, n, axes):
    """Uniform in the solid ellipsoid (linear maps preserve uniformity)."""
    return ball_uniform(rng, n) * np.asarray(axes, float)


def box_rejection(rng, n, axes):
    """Also correct, but keeps only pi/6 of the proposals. Returns (X, rate)."""
    a = np.asarray(axes, float)
    out, tried = [], 0
    while sum(len(o) for o in out) < n:
        P = rng.uniform(-1, 1, (2 * n, 3))
        tried += len(P)
        out.append(P[(P ** 2).sum(1) <= 1])
    X = np.vstack(out)
    return X[:n] * a, len(X) / tried


def ellipsoid_surface_naive(rng, n, axes):
    """Common bug: sphere points scaled by the axes."""
    return unit_sphere(rng, n) * np.asarray(axes, float)


def surface_acceptance(u, axes):
    """a_min * ||A^-1 u||, in (0, 1]; proportional to the area element."""
    a = np.asarray(axes, float)
    return a.min() * np.sqrt(((u / a) ** 2).sum(1))


def ellipsoid_surface_uniform(rng, n, axes):
    """Uniform on the ellipsoid surface by rejection on the sphere."""
    a = np.asarray(axes, float)
    out = []
    while sum(len(o) for o in out) < n:
        u = unit_sphere(rng, 2 * n)
        out.append(u[rng.random(len(u)) < surface_acceptance(u, a)])
    return np.vstack(out)[:n] * a


def surface_area_mc(rng, axes, m=400000):
    a = np.asarray(axes, float)
    u = unit_sphere(rng, m)
    return float(4 * np.pi * a.prod() * np.sqrt(((u / a) ** 2).sum(1)).mean())


def spheroid_area(a, c):
    """Exact surface area of the spheroid with semi-axes (a, a, c)."""
    if abs(a - c) < 1e-12:
        return 4 * np.pi * a * a
    if c > a:  # prolate
        e = math.sqrt(1 - a * a / (c * c))
        return 2 * np.pi * a * a * (1 + c / (a * e) * math.asin(e))
    e = math.sqrt(1 - c * c / (a * a))  # oblate
    return 2 * np.pi * a * a * (1 + (1 - e * e) / e * math.atanh(e))


def spheroid_z_cdf(a, c, m=20001):
    """Exact CDF of z for uniform points on the spheroid surface (a, a, c):
    density proportional to sqrt(a^2 (1 - z^2/c^2) + a^4 z^2 / c^4)."""
    z = np.linspace(-c, c, m)
    dens = np.sqrt(np.maximum(a * a * (1 - z * z / (c * c)) + a ** 4 * z * z / c ** 4, 0))
    cdf = np.concatenate([[0], np.cumsum(0.5 * (dens[1:] + dens[:-1]) * np.diff(z))])
    return z, cdf / cdf[-1]


def ks_against_cdf(x, grid, cdf):
    xs = np.sort(x)
    emp = np.arange(1, len(xs) + 1) / len(xs)
    F = np.interp(xs, grid, cdf)
    return float(max(np.abs(emp - F).max(), np.abs(emp - 1 / len(xs) - F).max()))


def mean_pair_distance(X, rng, pairs=200000):
    i = rng.integers(0, len(X), pairs)
    j = rng.integers(0, len(X), pairs)
    keep = i != j
    return float(np.linalg.norm(X[i[keep]] - X[j[keep]], axis=1).mean())


def run_demo(seed=7, n=20000):
    rng = np.random.default_rng(seed)
    wrong, good = ball_wrong_radius(rng, n), ball_uniform(rng, n)
    g = np.linspace(0, 1, 2001)
    ball = {
        "mean_pair_distance": {"uniform": _r(mean_pair_distance(good, rng), 4),
                               "wrong_radius": _r(mean_pair_distance(wrong, rng), 4),
                               "closed_form_36/35": _r(36 / 35, 4)},
        "share_within_half_radius": {"uniform": _r((np.linalg.norm(good, axis=1) < 0.5).mean(), 4),
                                     "wrong_radius": _r((np.linalg.norm(wrong, axis=1) < 0.5).mean(), 4),
                                     "closed_form_1/8": 0.125},
        "radius_ks_vs_r_cubed": {"uniform": _r(ks_against_cdf(np.linalg.norm(good, axis=1), g, g ** 3), 4),
                                 "wrong_radius": _r(ks_against_cdf(np.linalg.norm(wrong, axis=1), g, g ** 3), 4)},
    }
    axes = np.array([200.0, 140.0, 110.0])
    E = ellipsoid_volume_uniform(rng, n, axes)
    _, rate = box_rejection(rng, n, axes)
    vol = {"share_inside_half_scaled_ellipsoid": _r((((E / axes) ** 2).sum(1) < 0.25).mean(), 4),
           "closed_form_1/8": 0.125, "box_rejection_acceptance": _r(rate, 4),
           "closed_form_pi/6": _r(np.pi / 6, 4)}
    surf = {"unit_sphere_mean_pair_distance": _r(mean_pair_distance(unit_sphere(rng, n), rng), 4),
            "closed_form_4/3": _r(4 / 3, 4)}
    for name, (a, c) in (("prolate_60_60_150", (60.0, 150.0)), ("oblate_150_150_50", (150.0, 50.0))):
        ax = np.array([a, a, c])
        zg, cdf = spheroid_z_cdf(a, c)
        Sn = ellipsoid_surface_naive(rng, n, ax)
        Su = ellipsoid_surface_uniform(rng, n, ax)
        tip = 1 - np.interp(0.8 * c, zg, cdf) + np.interp(-0.8 * c, zg, cdf)
        surf[name] = {
            "area_mc_over_closed_form": _r(surface_area_mc(rng, ax) / spheroid_area(a, c), 5),
            "z_ks_vs_exact": {"naive_scaled_sphere": _r(ks_against_cdf(Sn[:, 2], zg, cdf), 4),
                              "rejection_uniform": _r(ks_against_cdf(Su[:, 2], zg, cdf), 4)},
            "share_with_abs_z_gt_0.8c": {"naive_scaled_sphere": _r((np.abs(Sn[:, 2]) > 0.8 * c).mean(), 4),
                                         "rejection_uniform": _r((np.abs(Su[:, 2]) > 0.8 * c).mean(), 4),
                                         "exact": _r(tip, 4)},
            "mean_acceptance": _r(surface_acceptance(unit_sphere(rng, n), ax).mean(), 4)}
    return {"item": "110-uniform-ellipsoid-sampling", "seed": seed, "n_points": n,
            "unit_ball_volume": ball, "ellipsoid_volume_200_140_110": vol, "surfaces": surf}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
