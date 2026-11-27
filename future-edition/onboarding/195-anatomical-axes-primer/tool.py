"""Toolkit 195: anatomical axes primer - find anterior-posterior, dorsal-ventral and left-right from genes.

Coordinates in a spatial dataset come in an arbitrary scanner frame. Biology
is described in anatomical terms: anterior-posterior (AP, head to tail),
dorsal-ventral (DV, back to belly) and left-right (LR). This tool builds a
TOY embryo (an ellipsoid in a random rotated, shifted frame) with a posterior-
high gradient gene, a ventral gene and a left-sided gene (real embryos have
left-sided genes such as Pitx2 in the left lateral plate mesoderm), and
recovers each axis as the least-squares gradient of log expression on the
coordinates:

    log1p(x_gene) ~ b0 + b . (xyz - centroid),   axis = b / |b|

Each cell can then be expressed in anatomical coordinates. In a right-handed
coordinate frame, posterior x ventral points to the animal's RIGHT (equivalently
anterior x dorsal = right); a left-sided gene confirms this, and a mismatch
means the coordinates are mirrored. Mirror (chirality)
and sign-resolution tools belong to the geometry area; this is the primer.
"""
import argparse
import json

import numpy as np


def _r(x, d=3):
    return float(round(float(x), d))


def random_rotation(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q = q * np.sign(np.diag(r))
    if np.linalg.det(q) < 0:
        q[:, 0] = -q[:, 0]
    return q


def make_toy_embryo(rng, n=3000, semi=(300.0, 150.0, 120.0)):
    """Return xyz, genes, R. Columns of R are the true unit vectors posterior, ventral, right.

    R is a proper rotation, so right = posterior x ventral, as in a real
    (non-mirrored) embryo; the left-sided gene is expressed on the -right side.
    """
    body = rng.uniform(-1, 1, (n * 3, 3))
    body = body[(body ** 2).sum(1) <= 1][:n] * np.array(semi)
    ap, dv, rt = body[:, 0] / semi[0], body[:, 1] / semi[1], body[:, 2] / semi[2]
    genes = {
        "posterior_gradient_gene": rng.poisson(20 / (1 + np.exp(-4 * ap))),
        "ventral_gene": rng.poisson(15 / (1 + np.exp(-5 * dv))),
        "left_sided_gene": rng.poisson(np.where(rt < -0.2, 12.0, 0.3)),
        "uniform_gene": rng.poisson(5.0, n),
    }
    R = random_rotation(rng)
    shift = rng.uniform(-1000, 1000, 3)
    xyz = body @ R.T + shift
    return xyz, genes, R


def gradient_axis(expr, xyz):
    """Unit vector of steepest increase of log1p(expr), plus R^2 of the fit."""
    y = np.log1p(np.asarray(expr, float))
    Xc = xyz - xyz.mean(0)
    A = np.column_stack([np.ones(len(y)), Xc])
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    b = coef[1:]
    pred = A @ coef
    r2 = 1 - np.sum((y - pred) ** 2) / np.sum((y - y.mean()) ** 2)
    return b / np.linalg.norm(b), float(r2)


def angle_deg(u, v):
    return float(np.degrees(np.arccos(np.clip(np.dot(u, v), -1, 1))))


def anatomical_coordinates(xyz, posterior, ventral):
    """Orthonormalise (Gram-Schmidt) and project centred coordinates.

    The third axis is posterior x ventral, which is the animal's right in a
    right-handed, non-mirrored frame. Check it against a known left-sided gene:
    if that gene's gradient points along +third axis, the data are mirrored.
    """
    p = posterior / np.linalg.norm(posterior)
    v = ventral - np.dot(ventral, p) * p
    v /= np.linalg.norm(v)
    l = np.cross(p, v)
    return (xyz - xyz.mean(0)) @ np.column_stack([p, v, l]), np.column_stack([p, v, l])


def run(seed):
    rng = np.random.default_rng(seed)
    xyz, genes, R = make_toy_embryo(rng)
    true = {"posterior": R[:, 0], "ventral": R[:, 1], "left": -R[:, 2]}
    gene_for = {"posterior": "posterior_gradient_gene", "ventral": "ventral_gene", "left": "left_sided_gene"}
    rec = {}
    for axis, g in gene_for.items():
        u, r2 = gradient_axis(genes[g], xyz)
        rec[axis] = {"gene": g, "angle_error_deg": _r(angle_deg(u, true[axis]), 2), "fit_r2": _r(r2)}
        rec[axis]["_u"] = u
    u_unif, r2u = gradient_axis(genes["uniform_gene"], xyz)
    coords, frame = anatomical_coordinates(xyz, rec["posterior"]["_u"], rec["ventral"]["_u"])
    lr_sign = float(np.sign(np.dot(frame[:, 2], rec["left"]["_u"])))  # -1: cross product = right
    long_axis = np.linalg.eigh(np.cov((xyz - xyz.mean(0)).T))[1][:, -1]
    for v in rec.values():
        v.pop("_u")
    return {"seed": seed,
            "recovered_axes": rec,
            "uniform_gene_fit_r2": _r(r2u, 4),
            "posterior_x_ventral_points_away_from_left_gene(=right)": lr_sign < 0,
            "extent_along_recovered_axes_um": [_r(np.ptp(coords[:, i]), 1) for i in range(3)],
            "pca_long_axis_angle_to_AP_ignoring_sign_deg": _r(min(angle_deg(long_axis, true["posterior"]),
                                                                  angle_deg(-long_axis, true["posterior"])), 2)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
