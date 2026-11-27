"""Coordinate-frame policy for 3D spatial scoring: declare the frame or align in the scorer.

A correct synthetic looped-tube shape submitted in another frame (translated, rotated,
mirrored, wrong units) is scored with Chamfer distance (a) in the raw frame and (b) after
scorer-side alignment restricted to proper rigid motions (rotation det=+1, translation,
no scaling). Alignment removes the frame-guessing game, keeps a mirror image wrong
(chirality matters) and keeps a unit error wrong (size matters).
"""
import argparse
import json

import numpy as np


def _sqd(a, b):
    return np.maximum((a * a).sum(1)[:, None] + (b * b).sum(1)[None, :] - 2.0 * a @ b.T, 0.0)


def chamfer(a, b):
    d = np.sqrt(_sqd(a, b))
    return float(0.5 * (d.min(1).mean() + d.min(0).mean()))


def sample_shape(rng, n, a=1.2, rad=0.8, freq=0.9):
    """Tapered tube around a helical centreline (a looped heart-tube caricature).
    A helix has a handedness, so the shape is not superimposable on its mirror image."""
    pts = []
    while len(pts) < n:
        p = rng.uniform([-3, -2.5, -2.5], [3, 2.5, 2.5], size=(8 * n, 3))
        r = rad * (0.7 + 0.3 * (p[:, 0] + 3) / 6)
        cy, cz = a * np.cos(freq * p[:, 0]), a * np.sin(freq * p[:, 0])
        inside = (p[:, 1] - cy) ** 2 + (p[:, 2] - cz) ** 2 <= r ** 2
        pts.extend(p[inside].tolist())
    return np.array(pts[:n])


def random_rotation(rng):
    q, r = np.linalg.qr(rng.normal(size=(3, 3)))
    q *= np.sign(np.diag(r))
    if np.linalg.det(q) < 0:
        q[:, 0] *= -1
    return q


def _frame(x):
    """Centre and rotate onto principal axes with a proper (det=+1) basis."""
    c = x - x.mean(0)
    _, v = np.linalg.eigh(np.cov(c.T))
    v = v[:, ::-1].copy()
    if np.linalg.det(v) < 0:
        v[:, 2] *= -1
    return c @ v


PROPER_FLIPS = [np.diag(f) for f in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]


def kabsch(p, q):
    """Proper rotation R minimising ||p R - q||."""
    u, _, vt = np.linalg.svd(p.T @ q)
    s = np.diag([1, 1, np.sign(np.linalg.det(u @ vt))])
    return u @ s @ vt


def _icp(a, b, iters):
    for _ in range(iters):
        q = b[np.sqrt(_sqd(a, b)).argmin(1)]
        r = kabsch(a - a.mean(0), q - q.mean(0))
        a = (a - a.mean(0)) @ r + q.mean(0)
    return a


def align_proper(pred, truth, iters=15):
    """Principal-axis pre-alignment tried under the 4 proper sign flips, each refined by ICP
    with Kabsch (rotation + translation only); keeps the best. Never reflects or rescales."""
    a0, b = _frame(pred), _frame(truth)
    best = None
    for f in PROPER_FLIPS:
        a = _icp(a0 @ f, b, iters)
        c = chamfer(a, b)
        if best is None or c < best[0]:
            best = (c, a)
    return best[1], b


def run_demo(seed, n=500):
    rng = np.random.default_rng(seed)
    truth = sample_shape(rng, n)
    pred = sample_shape(rng, n)                     # correct shape, fresh cells
    R = random_rotation(rng)
    mirror = np.diag([1.0, -1.0, 1.0])
    cases = {
        "same_frame": pred,
        "translated": pred + np.array([25.0, -10.0, 4.0]),
        "rotated": pred @ R.T,
        "rotated_translated": pred @ R.T + 7.0,
        "mirrored": pred @ mirror,
        "rotated_mirrored": (pred @ mirror) @ R.T,
        "units_x1.5": pred * 1.5,
    }
    out = {}
    for k, x in cases.items():
        a, b = align_proper(x, truth)
        out[k] = {"raw_chamfer": round(chamfer(x, truth), 4), "aligned_chamfer": round(chamfer(a, b), 4)}
    return {"n_points": n, "invariances_granted": ["translation", "proper rotation"],
            "invariances_withheld": ["reflection", "scale"], "cases": out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
