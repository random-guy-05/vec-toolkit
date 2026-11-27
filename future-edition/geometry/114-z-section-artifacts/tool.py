#!/usr/bin/env python3
"""Toolkit 114: z-sectioning artefacts in serial-section 3D data.

3D MERFISH-style embryos are often built from serial sections: every cell in a
section gets the section's z, some sections are lost, and each section carries
its own small xy registration offset. This item simulates those artefacts on a
continuous synthetic cloud, detects them from the coordinates alone (z levels,
spacing, missing sections, per-section drift), corrects what can be corrected
(drift removal, uniform within-slab z dequantisation) and measures how much
each artefact moves illustrative geometry metrics (D2 distance distribution,
occupancy Dice). Illustrative reimplementations; check veckit for the official
metric definitions.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def ellipsoid_cloud(rng, n, axes=(300.0, 200.0, 150.0)):
    u = rng.normal(size=(n, 3))
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    r = rng.random(n) ** (1 / 3)
    return u * r[:, None] * np.asarray(axes)


def section(X, h, rng, z0=0.0, drop_frac=0.0, drift_sd=0.0, random_walk=False):
    """Serial-section a continuous cloud.

    Each cell is assigned to slab floor((z - z0) / h) and gets the slab
    centre as z. A random `drop_frac` of slabs is removed. Each slab gets an
    xy offset: independent N(0, drift_sd^2) per axis (registration jitter),
    or, with `random_walk`, a Gaussian random walk with step sd `drift_sd`.
    Returns (Xs, slab_id, kept_mask, offsets dict slab -> (dx, dy)).
    """
    X = np.asarray(X, float)
    sid = np.floor((X[:, 2] - z0) / h).astype(np.int64)
    slabs = np.unique(sid)
    steps = rng.normal(0, drift_sd, (len(slabs), 2)) if drift_sd > 0 else np.zeros((len(slabs), 2))
    walk = np.cumsum(steps, axis=0) if random_walk else steps
    walk = walk - walk.mean(0)
    off = {int(s): walk[i] for i, s in enumerate(slabs)}
    n_drop = int(round(drop_frac * len(slabs)))
    inner = slabs[1:-1]
    dropped = set(rng.choice(inner, min(n_drop, len(inner)), replace=False).tolist()) if n_drop else set()
    keep = ~np.isin(sid, list(dropped))
    Xs = X.copy()
    Xs[:, 2] = z0 + (sid + 0.5) * h
    Xs[:, :2] += np.array([off[int(s)] for s in sid])
    return Xs[keep], sid[keep], keep, off


def detect_sections(z, tol=1e-6, min_unique_ratio=20.0):
    """Detect quantised z from coordinates alone.

    Returns a dict with `sectioned` (bool: cells per distinct z level above
    `min_unique_ratio`), the z levels, spacing h (least squares on gaps:
    h = sum(gap) / sum(round(gap / h0)), h0 = smallest gap) and the number of
    missing sections sum(round(gap / h) - 1).
    """
    z = np.sort(np.asarray(z, float))
    brk = np.r_[True, np.diff(z) > tol]
    levels = z[brk]
    ratio = len(z) / len(levels)
    if ratio < min_unique_ratio or len(levels) < 3:
        return {"sectioned": False, "n_levels": int(len(levels)), "cells_per_level": float(ratio)}
    gaps = np.diff(levels)
    h0 = gaps.min()
    m = np.maximum(np.round(gaps / h0), 1)
    h = gaps.sum() / m.sum()
    m = np.maximum(np.round(gaps / h), 1)
    return {"sectioned": True, "n_levels": int(len(levels)), "cells_per_level": float(ratio),
            "levels": levels, "spacing": float(h), "n_missing": int((m - 1).sum()),
            "gap_residual_max": float(np.max(np.abs(gaps - m * h)))}


def estimate_section_drift(Xs, levels, window=5):
    """Per-section xy offset = section centroid minus a running median of
    centroids over neighbouring sections (window in sections). Assumes the
    true section centroid varies smoothly with z, so only offsets that change
    from section to section are identifiable; a slow drift is absorbed into
    the shape. Returns (n_levels, 2) and the level index of each cell."""
    z = Xs[:, 2]
    idx = np.searchsorted(levels, z - 1e-9)
    cent = np.array([Xs[idx == i, :2].mean(0) for i in range(len(levels))])
    half = window // 2
    smooth = np.array([np.median(cent[max(0, i - half):i + half + 1], axis=0) for i in range(len(levels))])
    return cent - smooth, idx


def correct(Xs, h, rng, levels=None, window=5):
    """Remove estimated per-section drift (if levels given) and dequantise z by
    a uniform draw within the slab: z <- z + U(-h/2, h/2)."""
    Xc = np.asarray(Xs, float).copy()
    if levels is not None:
        drift, idx = estimate_section_drift(Xc, levels, window)
        Xc[:, :2] -= drift[idx]
    Xc[:, 2] += rng.uniform(-h / 2, h / 2, len(Xc))
    return Xc


def d2_quantiles(X, rng, n_pairs=40000, q=200):
    i = rng.integers(0, len(X), n_pairs)
    j = rng.integers(0, len(X), n_pairs)
    m = i != j
    d = np.linalg.norm(X[i[m]] - X[j[m]], axis=1)
    return np.quantile(d, (np.arange(q) + 0.5) / q)


def d2_w1(A, B, seed=0):
    """1D Wasserstein-1 between pair-distance distributions (sampled pairs).
    Illustrative D2-style comparison; check veckit for the official one."""
    rng = np.random.default_rng(seed)
    return float(np.mean(np.abs(d2_quantiles(A, rng) - d2_quantiles(B, rng))))


def occupancy_dice(A, B, voxel):
    """Dice of occupied voxels on a common grid anchored at the origin."""
    ka = {tuple(v) for v in np.floor(np.asarray(A) / voxel).astype(np.int64)}
    kb = {tuple(v) for v in np.floor(np.asarray(B) / voxel).astype(np.int64)}
    return 2 * len(ka & kb) / (len(ka) + len(kb))


def _drift_scores(Xs, sid, off, levels):
    drift, _ = estimate_section_drift(Xs, levels)
    true_off = np.array([off[int(v)] for v in np.unique(sid)])
    true_off = true_off - true_off.mean(0)
    drift = drift - drift.mean(0)
    return {
        "true_offset_rms_um": _r(np.sqrt((true_off ** 2).sum(1).mean()), 3),
        "residual_rms_after_correction_um": _r(np.sqrt(((true_off - drift) ** 2).sum(1).mean()), 3),
        "est_vs_true_corr_x": _r(np.corrcoef(drift[:, 0], true_off[:, 0])[0, 1], 3),
    }


def nn_vertical_cosine(X, n_query=3000, seed=0):
    """Mean |cos| between each query cell's nearest-neighbour vector and the
    z axis, plus the median nearest-neighbour distance. Isotropic local
    structure gives a mean |cos| of 0.5; sectioned data push neighbours into
    the section plane (|cos| -> 0)."""
    X = np.asarray(X, float)
    rng = np.random.default_rng(seed)
    q = rng.choice(len(X), min(n_query, len(X)), replace=False)
    sq = (X ** 2).sum(1)
    cos, dist = [], []
    for s in range(0, len(q), 500):
        qi = q[s:s + 500]
        d2 = sq[qi, None] + sq[None, :] - 2 * X[qi] @ X.T
        d2[np.arange(len(qi)), qi] = np.inf
        j = np.argmin(d2, axis=1)
        v = X[j] - X[qi]
        nv = np.linalg.norm(v, axis=1)
        cos.append(np.abs(v[:, 2]) / nv)
        dist.append(nv)
    return float(np.mean(np.concatenate(cos))), float(np.median(np.concatenate(dist)))


def poisson_median_nn(density):
    """Median nearest-neighbour distance of a 3D Poisson process with the given
    density (cells per um^3): P(d > r) = exp(-4/3 pi r^3 rho), so
    r_med = (3 ln 2 / (4 pi rho))^(1/3)."""
    return float((3 * np.log(2) / (4 * np.pi * density)) ** (1 / 3))


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n = 40000
    h = 12.0
    truth = ellipsoid_cloud(rng, n)
    replicate = ellipsoid_cloud(rng, n)       # same shape, independent cells

    Xq, _, _, _ = section(replicate, h, rng)
    Xq_deq = correct(Xq, h, rng)
    variance = {
        "var_z_continuous": _r(replicate[:, 2].var(), 2),
        "excess_var_z_sectioned": _r(Xq[:, 2].var() - replicate[:, 2].var(), 2),
        "excess_var_z_dequantised": _r(Xq_deq[:, 2].var() - replicate[:, 2].var(), 2),
        "h2_over_12": _r(h * h / 12, 2),
    }

    Xs, sid, keep, off = section(replicate, h, rng, drop_frac=0.08, drift_sd=6.0)
    det = detect_sections(Xs[:, 2])
    det_cont = detect_sections(truth[:, 2])
    Xw, sidw, _, offw = section(replicate, h, rng, drift_sd=3.0, random_walk=True)
    detw = detect_sections(Xw[:, 2])
    detection = {
        "continuous_cloud_flagged_sectioned": bool(det_cont["sectioned"]),
        "sectioned_flagged": bool(det["sectioned"]),
        "true_spacing_um": h,
        "est_spacing_um": _r(det["spacing"], 4),
        "n_levels": det["n_levels"],
        "true_missing": int(len(np.unique(np.floor(replicate[:, 2] / h))) - len(np.unique(sid))),
        "est_missing": det["n_missing"],
        "drift_independent_per_section": _drift_scores(Xs, sid, off, det["levels"]),
        "drift_random_walk": _drift_scores(Xw, sidw, offw, detw["levels"]),
    }

    Xd = correct(Xs, h, rng, levels=det["levels"])
    Xz = correct(Xs, h, rng, levels=None)
    Xn, _, _, _ = section(replicate, h, rng, drop_frac=0.08)
    variants = {
        "replicate_continuous": replicate,
        "sectioned_only": Xq,
        "sectioned_dequantised": Xq_deq,
        "sectioned_drop8pct": Xn,
        "sectioned_drop_drift": Xs,
        "drop_drift_dequantised_only": Xz,
        "drop_drift_drift_removed_and_dequantised": Xd,
    }
    vol = 4 / 3 * np.pi * 300.0 * 200.0 * 150.0
    metrics = {"poisson_median_nn_um_predicted": _r(poisson_median_nn(n / vol), 3)}
    for name, V in variants.items():
        c, d = nn_vertical_cosine(V, seed=seed)
        metrics[name] = {
            "nn_mean_abs_cos_z": _r(c, 4),
            "nn_median_dist_um": _r(d, 3),
            "d2_w1_um": _r(d2_w1(truth, V, seed), 3),
            "dice_voxel_8um": _r(occupancy_dice(truth, V, 8.0), 4),
            "dice_voxel_25um": _r(occupancy_dice(truth, V, 25.0), 4),
        }
    return {"item": "114-z-section-artifacts", "seed": seed, "n_cells": n,
            "section_thickness_um": h, "z_variance": variance,
            "detection": detection, "metrics_vs_truth": metrics}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
