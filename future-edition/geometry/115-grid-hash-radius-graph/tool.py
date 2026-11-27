#!/usr/bin/env python3
"""Toolkit 115: exact fixed-radius neighbour graph with a NumPy grid hash.

Neighbourhood-composition metrics, Moran's I, variograms and density checks
all need "every pair of cells closer than r". Brute force is O(n^2) and
stops being practical around 10^5 cells. Binning cells into cubes of side
>= r and comparing only the 27 surrounding cubes gives the same edge set in
about O(n * mean degree). This item implements that in vectorised NumPy
(optionally with periodic boundaries), checks it against brute force, and
gives the closed-form expected degree so you can tell a density problem from
a boundary effect.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import itertools
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


_OFFSETS = np.array(list(itertools.product((-1, 0, 1), repeat=3)), dtype=np.int64)


def _min_image(d, box):
    return d - box * np.round(d / box)


def radius_pairs(X, r, box=None, return_work=False):
    """All unordered pairs (i < j) with |x_i - x_j| <= r.

    X: (n, 3). box: None for open space, or a length / (3,) array for a
    periodic box [0, L)^3 with minimum-image distances (needs L >= 3 r per
    axis). Returns (i, j, d) arrays; with return_work also the number of
    candidate distances evaluated.
    """
    X = np.asarray(X, float)
    n = len(X)
    r = float(r)
    if box is not None:
        L = np.broadcast_to(np.asarray(box, float), (3,)).copy()
        X = np.mod(X, L)
        nc = np.floor(L / r).astype(np.int64)
        if np.any(nc < 3):
            raise ValueError("periodic box must be at least 3 r on every axis")
        cs = L / nc
        C = np.minimum(np.floor(X / cs).astype(np.int64), nc - 1)
    else:
        lo = X.min(0)
        C = np.floor((X - lo) / r).astype(np.int64)
        nc = C.max(0) + 1
    key = (C[:, 0] * nc[1] + C[:, 1]) * nc[2] + C[:, 2]
    order = np.argsort(key, kind="stable")
    ucell, start, count = np.unique(key[order], return_index=True, return_counts=True)
    I, J, D = [], [], []
    work = 0
    r2 = r * r
    for off in _OFFSETS:
        nb = C + off
        if box is not None:
            nb %= nc
            valid = np.ones(n, bool)
        else:
            valid = np.all((nb >= 0) & (nb < nc), axis=1)
        nkey = (nb[:, 0] * nc[1] + nb[:, 1]) * nc[2] + nb[:, 2]
        pos = np.searchsorted(ucell, nkey)
        pos_c = np.minimum(pos, len(ucell) - 1)
        found = valid & (ucell[pos_c] == nkey)
        src = np.nonzero(found)[0]
        if len(src) == 0:
            continue
        s, c = start[pos_c[src]], count[pos_c[src]]
        tot = int(c.sum())
        work += tot
        ii = np.repeat(src, c)
        within = np.arange(tot) - np.repeat(np.cumsum(c) - c, c)
        jj = order[np.repeat(s, c) + within]
        m = ii < jj
        ii, jj = ii[m], jj[m]
        d = X[jj] - X[ii]
        if box is not None:
            d = _min_image(d, L)
        d2 = (d * d).sum(1)
        m = d2 <= r2
        I.append(ii[m])
        J.append(jj[m])
        D.append(np.sqrt(d2[m]))
    cat = lambda a, t: np.concatenate(a) if a else np.zeros(0, t)
    i, j, d = cat(I, np.int64), cat(J, np.int64), cat(D, float)
    o = np.lexsort((j, i))
    out = (i[o], j[o], d[o])
    return out + (work,) if return_work else out


def brute_pairs(X, r, box=None, chunk=1024):
    """Reference O(n^2) implementation with the same output convention."""
    X = np.asarray(X, float)
    if box is not None:
        L = np.broadcast_to(np.asarray(box, float), (3,))
        X = np.mod(X, L)
    I, J, D = [], [], []
    for s in range(0, len(X), chunk):
        d = X[None, :, :] - X[s:s + chunk, None, :]
        if box is not None:
            d = _min_image(d, L)
        d2 = (d * d).sum(2)
        ii, jj = np.nonzero(d2 <= r * r)
        ii = ii + s
        m = ii < jj
        I.append(ii[m])
        J.append(jj[m])
        D.append(np.sqrt(d2[ii[m] - s, jj[m]]))
    i, j, d = np.concatenate(I), np.concatenate(J), np.concatenate(D)
    o = np.lexsort((j, i))
    return i[o], j[o], d[o]


def degrees(n, i, j):
    return np.bincount(i, minlength=n) + np.bincount(j, minlength=n)


def to_csr(n, i, j, d=None):
    """Symmetric CSR (indptr, indices, data) from an unordered edge list."""
    src = np.concatenate([i, j])
    dst = np.concatenate([j, i])
    val = None if d is None else np.concatenate([d, d])
    o = np.lexsort((dst, src))
    indptr = np.zeros(n + 1, np.int64)
    np.cumsum(np.bincount(src, minlength=n), out=indptr[1:])
    return indptr, dst[o], (None if val is None else val[o])


def expected_degree_periodic(n, r, L):
    """Exact mean degree for n uniform points in a periodic cube of side L:
    (n - 1) * (4/3 pi r^3) / L^3 (valid for r <= L / 2)."""
    return (n - 1) * (4.0 / 3.0 * np.pi * r ** 3) / L ** 3


def ball_fraction_inside_halfspace(dist, r):
    """Fraction of a radius-r ball centred `dist` inside a flat boundary that
    lies inside the domain: 1 - cap / ball, cap height h = r - dist,
    cap volume pi h^2 (3 r - h) / 3. Equals 1/2 on the boundary, 1 for dist >= r."""
    dist = np.asarray(dist, float)
    h = np.clip(r - dist, 0.0, r)
    return 1.0 - (np.pi * h ** 2 * (3 * r - h) / 3.0) / (4.0 / 3.0 * np.pi * r ** 3)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    # density ~ 1 cell per 1000 um^3 (about 10 um spacing), r = 15 um
    r = 15.0
    L = 300.0
    n = 27000
    X = rng.uniform(0, L, (n, 3))

    # exactness against brute force on a subset (brute force is the slow part)
    sub = X[np.all(X < 150.0, axis=1)]          # same density, ~1/8 of the cells
    hi, hj, hd, work_sub = radius_pairs(sub, r, return_work=True)
    bi, bj, bd = brute_pairs(sub, r)
    exact = {
        "n_cells": int(len(sub)),
        "edges_grid_hash": int(len(hi)),
        "edges_brute_force": int(len(bi)),
        "identical_edge_sets": bool(np.array_equal(hi, bi) and np.array_equal(hj, bj)),
        "max_distance_diff": _r(np.max(np.abs(hd - bd)) if len(hd) else 0.0, 12),
        "candidate_distances_evaluated": int(work_sub),
        "brute_force_distances": int(len(sub) * (len(sub) - 1) // 2),
    }

    # periodic box: mean degree has an exact closed form
    pi_, pj, _, work = radius_pairs(X, r, box=L, return_work=True)
    deg_p = degrees(n, pi_, pj)
    periodic = {
        "n_cells": n,
        "mean_degree": _r(deg_p.mean(), 4),
        "expected_mean_degree": _r(expected_degree_periodic(n, r, L), 4),
        "degree_variance_over_mean": _r(deg_p.var() / deg_p.mean(), 3),
        "candidates_per_cell": _r(work / n, 2),
        "brute_force_pairs_per_cell": _r((n - 1) / 2, 1),
    }

    # open box: degree deficit near the faces
    oi, oj, _ = radius_pairs(X, r)
    deg_o = degrees(n, oi, oj)
    dface = np.minimum(X, L - X)
    nearest = dface.min(1)
    second = np.sort(dface, axis=1)[:, 1]
    lam = expected_degree_periodic(n, r, L)
    face = {}
    for lo, hi_ in ((0.0, 0.1), (0.2, 0.3), (0.45, 0.55), (0.7, 0.8), (1.2, 3.0)):
        m = (nearest / r >= lo) & (nearest / r < hi_) & (second > r)
        face["%.2f-%.2f" % (lo, hi_)] = {
            "n": int(m.sum()),
            "mean_degree_over_interior_expectation": _r(deg_o[m].mean() / lam, 3),
            "closed_form_mean_over_bin": _r(ball_fraction_inside_halfspace(nearest[m], r).mean(), 3),
        }
    boundary = {
        "frac_cells_within_r_of_a_face": _r((nearest < r).mean(), 4),
        "by_distance_to_face_over_r": face,
    }
    return {"item": "115-grid-hash-radius-graph", "seed": seed, "radius_um": r,
            "box_um": L, "exactness_vs_brute_force": exact,
            "periodic_box": periodic, "open_box_boundary_effect": boundary}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
