#!/usr/bin/env python3
"""Toolkit 102: rigid ICP registration of cell clouds: multi-start
initialisation, trimming for debris, and a runner-up check that exposes poses
the data cannot pin down (for example a cropped solid inside a full one).

Point-to-point ICP alternates nearest-neighbour matching with a proper-rotation
Kabsch fit. Trimmed ICP keeps only the closest fraction of matches each round.
All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def random_rotation(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q * np.sign(np.diag(r))
    if np.linalg.det(q) < 0:
        q[:, 0] = -q[:, 0]
    return q


def rotation_angle_deg(R):
    return float(np.degrees(np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))))


def nearest(A, B, chunk=2048):
    """Index and squared distance of the nearest B point for each A point."""
    BB = (B ** 2).sum(1)
    idx = np.empty(len(A), int)
    d2 = np.empty(len(A))
    for s in range(0, len(A), chunk):
        a = A[s:s + chunk]
        D = (a ** 2).sum(1)[:, None] - 2 * a @ B.T + BB[None, :]
        j = np.argmin(D, 1)
        idx[s:s + chunk] = j
        d2[s:s + chunk] = np.maximum(D[np.arange(len(a)), j], 0.0)
    return idx, d2


def kabsch(X, Y):
    """Proper rigid fit Y ~ X R^T + t."""
    mx, my = X.mean(0), Y.mean(0)
    U, _, Vt = np.linalg.svd((Y - my).T @ (X - mx))
    E = np.ones(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0:
        E[2] = -1
    R = (U * E) @ Vt
    return R, my - R @ mx


def icp(src, dst, R0=None, t0=None, trim=1.0, max_iter=60, tol=1e-8):
    """Trimmed point-to-point ICP mapping src onto dst.

    trim: fraction of src points (closest matches) used in each fit; 1.0 is
    standard ICP. Returns dict(R, t, rmse, history, iters); rmse is the
    root-mean-square distance over the kept matches.
    """
    R = np.eye(3) if R0 is None else R0.copy()
    t = np.zeros(3) if t0 is None else np.asarray(t0, float).copy()
    m = max(3, int(round(trim * len(src))))
    hist = []
    for it in range(max_iter):
        idx, d2 = nearest(src @ R.T + t, dst)
        keep = np.argsort(d2)[:m]
        hist.append(float(np.sqrt(d2[keep].mean())))
        R, t = kabsch(src[keep], dst[idx[keep]])
        if it > 0 and hist[-2] - hist[-1] < tol * max(hist[-1], 1e-12):
            break
    idx, d2 = nearest(src @ R.T + t, dst)
    final = float(np.sqrt(np.sort(d2)[:m].mean()))
    hist.append(final)
    return {"R": R, "t": t, "rmse": final, "history": hist, "iters": len(hist) - 1}


def cube_group():
    """The 24 proper signed permutation matrices (rotation group of a cube)."""
    import itertools
    mats = []
    for perm in itertools.permutations(range(3)):
        for sg in itertools.product((1, -1), repeat=3):
            M = np.zeros((3, 3))
            M[range(3), perm] = sg
            if np.linalg.det(M) > 0:
                mats.append(M)
    return mats


def start_rotations(src, dst, rng, n_random=12):
    """Identity, all 24 PCA-frame alignments (axis order and sign are both
    unreliable when one cloud is cropped), and a few random rotations."""
    def axes(X):
        _, V = np.linalg.eigh(np.cov((X - X.mean(0)).T))
        V = V[:, ::-1]
        if np.linalg.det(V) < 0:
            V[:, 2] = -V[:, 2]
        return V
    Vs, Vd = axes(src), axes(dst)
    starts = [np.eye(3)] + [Vd @ P @ Vs.T for P in cube_group()]
    return starts + [random_rotation(rng) for _ in range(n_random)]


def multi_start_icp(src, dst, trim=1.0, seed=0, n_random=12, coarse_n=300,
                    coarse_iter=15, refine_top=6, distinct_deg=30.0):
    """Coarse ICP from many starts on subsamples, refine the best few distinct
    poses on all points, and report how close the runner-up pose comes.

    Solid cell clouds give a flat ICP objective (most interior cells have a
    neighbour at about the cell spacing whatever the pose), so a single coarse
    winner is unreliable. The returned 'ambiguity' is rmse(best distinct
    alternative) / rmse(best); values near 1 mean the pose is not identified.
    """
    rng = np.random.default_rng(seed)
    cs = src[rng.choice(len(src), min(coarse_n, len(src)), replace=False)]
    cd = dst[rng.choice(len(dst), min(int(coarse_n * 1.6), len(dst)), replace=False)]
    coarse = []
    for R0 in start_rotations(src, dst, rng, n_random):
        t0 = dst.mean(0) - R0 @ src.mean(0)
        coarse.append(icp(cs, cd, R0, t0, trim=trim, max_iter=coarse_iter))
    coarse.sort(key=lambda r: r["rmse"])
    picked = []
    for c in coarse:
        if all(rotation_angle_deg(c["R"] @ p["R"].T) > distinct_deg for p in picked):
            picked.append(c)
        if len(picked) == refine_top:
            break
    refined = sorted((icp(src, dst, c["R"], c["t"], trim=trim) for c in picked),
                     key=lambda r: r["rmse"])
    best = refined[0]
    alts = [r for r in refined[1:] if rotation_angle_deg(r["R"] @ best["R"].T) > distinct_deg]
    best["ambiguity"] = float(alts[0]["rmse"] / best["rmse"]) if alts else float("inf")
    best["runner_up_angle_deg"] = rotation_angle_deg(alts[0]["R"] @ best["R"].T) if alts else 0.0
    best["n_starts"] = n_random + 25
    return best


def heart_like(rng, n, scale=100.0):
    """Asymmetric synthetic organ: body ellipsoid + side lobe + outflow tube."""
    pts = []
    while sum(len(p) for p in pts) < n:
        P = rng.uniform(-1.6, 1.6, (4 * n, 3))
        body = ((P / [1.0, 0.65, 0.45]) ** 2).sum(1) < 1
        lobe = ((P - [0.7, 0.5, 0.15]) ** 2).sum(1) < 0.4 ** 2
        tube = ((P[:, 0] + 0.45) ** 2 + (P[:, 1] + 0.1) ** 2 < 0.2 ** 2) & (P[:, 2] > 0) & (P[:, 2] < 1.3)
        pts.append(P[body | lobe | tube])
    return np.vstack(pts)[:n] * scale


def rotvec_to_matrix(v):
    th = np.linalg.norm(v)
    if th == 0:
        return np.eye(3)
    k = v / th
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * K @ K


def _case(src_body, dst, R_true, t_true, trim, seed):
    src = src_body @ R_true.T + t_true
    single = icp(src, dst, np.eye(3), dst.mean(0) - src.mean(0), trim=trim)
    multi = multi_start_icp(src, dst, trim=trim, seed=seed)
    return {
        "single_start_rotation_error_deg": _r(rotation_angle_deg(single["R"] @ R_true), 2),
        "multi_start_rotation_error_deg": _r(rotation_angle_deg(multi["R"] @ R_true), 2),
        "multi_start_rmse_um": _r(multi["rmse"], 3),
        "runner_up_rmse_ratio": _r(multi["ambiguity"], 4),
        "runner_up_angle_deg": _r(multi["runner_up_angle_deg"], 1),
    }


def run_demo(seed=7, n=1600):
    rng = np.random.default_rng(seed)
    dst = heart_like(rng, n) + rng.normal(0, 3, (n, 3))
    other = heart_like(rng, n)                        # independent sample, no shared cells
    R_true = random_rotation(rng)
    while rotation_angle_deg(R_true) < 90:
        R_true = random_rotation(rng)
    t_true = np.array([40.0, -25.0, 60.0])
    debris = np.vstack([other, rng.uniform(-160, 160, (int(0.15 * n), 3))])
    cropped = other[other[:, 1] < np.quantile(other[:, 1], 0.75)]
    return {
        "item": "102-trimmed-icp", "seed": seed, "n_cells": n,
        "true_rotation_deg": _r(rotation_angle_deg(R_true), 2),
        "A_full_vs_full": _case(other, dst, R_true, t_true, 1.0, seed),
        "B_15pct_debris_untrimmed": _case(debris, dst, R_true, t_true, 1.0, seed),
        "B_15pct_debris_trimmed_0.85": _case(debris, dst, R_true, t_true, 0.85, seed),
        "C_cropped_75pct_vs_full": _case(cropped, dst, R_true, t_true, 1.0, seed),
    }


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
