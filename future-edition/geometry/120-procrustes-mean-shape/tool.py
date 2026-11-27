#!/usr/bin/env python3
"""Toolkit 120: Procrustes mean shape from several specimens.

A stage reference built from several specimens (replicate embryos or hearts)
needs a mean shape. Averaging landmark coordinates in each specimen's own
frame shrinks and blurs the result: with specimens rotated by angle theta
about random axes, E[R] = (1 + 2 cos theta) / 3 * I, so the naive mean has
that fraction of the true size, before any blur. Generalised Procrustes
analysis (GPA) removes position, size and rotation from every specimen,
iterating "align all to the current mean, re-average" until it converges.
This item implements GPA, Procrustes distances, tangent-space PCA of shape
variation, and an outlier check (a specimen with swapped landmarks), and
gives a helper that turns labelled cell clouds into landmarks (per-type
centroids) so it can be used without cell correspondence.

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


def axis_angle(axis, theta):
    u = np.asarray(axis, float) / np.linalg.norm(axis)
    K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]])
    return np.eye(3) + np.sin(theta) * K + (1 - np.cos(theta)) * K @ K


def centroid_size(X):
    X = np.asarray(X, float)
    return float(np.sqrt(((X - X.mean(0)) ** 2).sum()))


def preshape(X):
    """Centre and scale to unit centroid size."""
    X = np.asarray(X, float)
    Xc = X - X.mean(0)
    return Xc / np.sqrt((Xc ** 2).sum())


def rotate_onto(X, M):
    """Proper rotation R minimising ||X R^T - M|| for centred X, M."""
    U, _, Vt = np.linalg.svd(M.T @ X)
    E = np.diag([1.0, 1.0, np.sign(np.linalg.det(U @ Vt))])
    return U @ E @ Vt


def procrustes_distance(A, B):
    """Full Procrustes distance between two landmark configurations:
    residual norm after optimal translation, rotation and scaling of the
    unit-size preshape of A onto that of B. In [0, 1); 0 for similar shapes."""
    a, b = preshape(A), preshape(B)
    R = rotate_onto(a, b)
    ar = a @ R.T
    s = float((ar * b).sum())
    return float(np.sqrt(max(0.0, ((s * ar - b) ** 2).sum())))


def gpa(shapes, max_iter=100, tol=1e-12):
    """Generalised Procrustes analysis (full: scale, rotation, translation).

    shapes: (K, m, 3) landmark configurations with matching landmark order.
    Returns dict with mean (unit centroid size), aligned (K, m, 3), the sum
    of squared distances to the mean per iteration and the Procrustes
    distance of each specimen to the mean.
    """
    U = np.array([preshape(S) for S in shapes])   # unit-size, rotated in place
    Z = U.copy()
    mean = U[0].copy()
    history = []
    for _ in range(max_iter):
        for k in range(len(U)):
            U[k] = U[k] @ rotate_onto(U[k], mean).T
            Z[k] = U[k] * float((U[k] * mean).sum())   # optimal scale onto mean
        new = preshape(Z.mean(0))
        new = new @ rotate_onto(new, mean).T            # keep the frame fixed
        history.append(float(((Z - new[None]) ** 2).sum()))
        done = np.abs(new - mean).max() < tol
        mean = new
        if done:
            break
    dist = np.array([procrustes_distance(S, mean) for S in shapes])
    return {"mean": mean, "aligned": Z, "history": history, "distances": dist}


def shape_pca(aligned, mean, n_modes=3):
    """Tangent-space PCA of the aligned residuals. Returns (modes (n_modes,
    m, 3), explained variance fractions)."""
    D = (aligned - mean[None]).reshape(len(aligned), -1)
    D = D - D.mean(0)
    _, S, Vt = np.linalg.svd(D, full_matrices=False)
    var = S ** 2
    return Vt[:n_modes].reshape(n_modes, *mean.shape), var[:n_modes] / var.sum()


def tangent_projection(V, mean):
    """Project a displacement field V (m, 3) onto the shape tangent space at a
    unit-size centred mean: remove translation, size (along the mean) and
    infinitesimal rotations. Returns a unit-norm field."""
    gens = [np.array([[0, -1, 0], [1, 0, 0], [0, 0, 0.0]]),
            np.array([[0, 0, 1], [0, 0, 0], [-1, 0, 0.0]]),
            np.array([[0, 0, 0], [0, 0, -1], [0, 1, 0.0]])]
    B = [mean.ravel()] + [(mean @ G.T).ravel() for G in gens]
    for a in range(3):
        e = np.zeros_like(mean)
        e[:, a] = 1.0
        B.append(e.ravel())
    Q, _ = np.linalg.qr(np.array(B).T)
    v = V.ravel() - Q @ (Q.T @ V.ravel())
    return (v / np.linalg.norm(v)).reshape(mean.shape)


def type_centroid_landmarks(X, labels, types):
    """Landmarks from a labelled cell cloud: one centroid per cell type, in the
    given order. Lets GPA run on specimens without cell correspondence."""
    X = np.asarray(X, float)
    labels = np.asarray(labels)
    return np.array([X[labels == t].mean(0) for t in types])


def base_shape(rng, m=14):
    """A fixed asymmetric 3D landmark configuration (~organ scale, um)."""
    t = np.linspace(0, 1.6 * np.pi, m)
    P = np.column_stack([150 * np.cos(t), 100 * np.sin(t), 60 * t - 150])
    return P + rng.normal(0, 15.0, P.shape)


def make_specimens(rng, mean, K, mode_sd=0.06, noise=3.0, rotate=True, theta=None):
    """K specimens: mean + biological variation along one mode (elongation of
    the first axis) + landmark noise, then a random similarity transform.
    With `theta`, rotations have that angle about uniformly random axes."""
    m = len(mean)
    mode = np.zeros_like(mean)
    mode[:, 0] = mean[:, 0] - mean[:, 0].mean()
    mode /= np.linalg.norm(mode)
    out, coef = [], rng.normal(0, mode_sd, K)
    for k in range(K):
        S = mean + coef[k] * centroid_size(mean) * mode + rng.normal(0, noise, (m, 3))
        if theta is not None:
            R = axis_angle(rng.normal(size=3), theta)
        else:
            R = random_rotation(rng) if rotate else np.eye(3)
        c = S.mean(0)
        S = (S - c) @ R.T + c
        if theta is None and rotate:
            S = S * rng.uniform(0.8, 1.25) + rng.normal(0, 200.0, 3)
        out.append(S)
    return np.array(out), coef, mode


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    M = base_shape(rng)
    K = 10
    shapes, coef, mode = make_specimens(rng, M, K)
    res = gpa(shapes)
    naive = shapes.mean(0)
    centred = np.array([S - S.mean(0) for S in shapes]).mean(0)
    modes, frac = shape_pca(res["aligned"], res["mean"])
    proj = (res["aligned"] - res["mean"][None]).reshape(K, -1) @ modes[0].ravel()
    main = {
        "n_specimens": K, "n_landmarks": int(len(M)),
        "procrustes_dist_to_true_mean": {
            "naive_coordinate_mean": _r(procrustes_distance(naive, M)),
            "centred_then_averaged": _r(procrustes_distance(centred, M)),
            "gpa_mean": _r(procrustes_distance(res["mean"], M)),
            "single_specimen_median": _r(np.median([procrustes_distance(S, M) for S in shapes])),
        },
        "centroid_size_ratio_centred_mean_vs_true": _r(centroid_size(centred) / centroid_size(M)),
        "gpa_iterations": len(res["history"]),
        "gpa_objective_first_last": [_r(res["history"][0], 8), _r(res["history"][-1], 8)],
        "pc1_explained_fraction": _r(frac[0]),
        "pc1_abs_cos_with_true_mode": _r(abs(float((modes[0] @ rotate_onto(res["mean"], preshape(M)).T
                                                    * tangent_projection(mode, preshape(M))).sum()))),
        "pc1_score_corr_with_true_coef": _r(abs(np.corrcoef(proj, coef)[0, 1])),
    }

    # shrinkage law: fixed rotation angle about random axes, no other change
    shrink = {}
    for deg in (20, 45, 90):
        th = np.radians(deg)
        S, _, _ = make_specimens(rng, M, 400, mode_sd=0.0, noise=0.0, theta=th)
        shrink[str(deg)] = {
            "centroid_size_ratio_naive_mean": _r(centroid_size(S.mean(0)) / centroid_size(M)),
            "predicted_(1+2cos)/3": _r((1 + 2 * np.cos(th)) / 3),
        }

    # one specimen with two landmark labels swapped
    bad = shapes.copy()
    bad[3, [2, 9]] = bad[3, [9, 2]]
    rb = gpa(bad)
    d = rb["distances"]
    others = np.delete(d, 3)
    outlier = {
        "swapped_specimen": 3,
        "flagged_specimen_max_distance": int(np.argmax(d)),
        "its_distance": _r(d[3]),
        "others_median": _r(np.median(others)),
        "robust_z": _r((d[3] - np.median(others)) / (1.4826 * np.median(np.abs(others - np.median(others)))), 2),
    }
    return {"item": "120-procrustes-mean-shape", "seed": seed, "gpa": main,
            "naive_mean_shrinkage_vs_rotation_angle_deg": shrink,
            "swapped_landmark_outlier": outlier}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
