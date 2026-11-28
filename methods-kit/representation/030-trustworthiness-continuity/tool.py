#!/usr/bin/env python3
"""Methods Kit 030: trustworthiness and continuity of an embedding.

An embedding can fail in two different ways. It can place cells next to each
other that are far apart in the data (false neighbours, typical of folding or
projecting a curved structure flat), or it can pull apart cells that were
neighbours in the data (missed neighbours, typical of tearing a continuous
structure into pieces). Trustworthiness penalises the first kind of error and
continuity the second, each weighted by how far down the other space's
neighbour ranking the offending cell sits. This item computes both from rank
matrices, checks them against the co-ranking matrix and a brute-force loop,
derives the expected value for a random embedding, and shows a fold and a tear
of a ring of cells moving the two measures in opposite directions.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def sq_dists(X):
    s = (X * X).sum(1)
    return np.maximum(s[:, None] + s[None, :] - 2 * X @ X.T, 0.0)


def rank_matrix(X):
    """R[i, j] = rank of j among the other points ordered by distance from i (nearest = 1); R[i, i] = 0.
    Ties are broken by index (stable sort)."""
    n = len(X)
    D = sq_dists(np.asarray(X, float))
    np.fill_diagonal(D, -1.0)                                   # self sorts first, gets rank 0
    order = np.argsort(D, axis=1, kind="stable")
    R = np.empty((n, n), dtype=np.int64)
    R[np.arange(n)[:, None], order] = np.arange(n)[None, :]
    return R


def _normaliser(n, k):
    if not 1 <= k < n / 2:
        raise ValueError("trustworthiness/continuity need 1 <= k < n/2 (got n=%d, k=%d)" % (n, k))
    return 2.0 / (n * k * (2 * n - 3 * k - 1))


def trustworthiness(X, Y, k, RX=None, RY=None):
    """T(k) = 1 - 2/(n k (2n - 3k - 1)) * sum_i sum_{j in U_k(i)} (r_X(i, j) - k),
    where U_k(i) = map neighbours of i that are not among its k data neighbours."""
    RX = rank_matrix(X) if RX is None else RX
    RY = rank_matrix(Y) if RY is None else RY
    n = len(RX)
    intruder = (RY >= 1) & (RY <= k) & (RX > k)
    return 1.0 - _normaliser(n, k) * float(np.sum((RX - k)[intruder]))


def continuity(X, Y, k, RX=None, RY=None):
    """C(k): the same penalty with the roles of data and map swapped (data neighbours missing from the map)."""
    return trustworthiness(Y, X, k, RX=RY, RY=RX)


def coranking_matrix(RX, RY):
    """Q[l-1, m-1] = number of pairs (i, j) with data rank l and map rank m (Lee & Verleysen)."""
    n = len(RX)
    off = ~np.eye(n, dtype=bool)
    Q = np.zeros((n - 1, n - 1), dtype=np.int64)
    np.add.at(Q, (RX[off] - 1, RY[off] - 1), 1)
    return Q


def tc_from_coranking(Q, k):
    """Trustworthiness and continuity read off the co-ranking matrix: intruders sit below the
    top-left k x k block, extruders to its right."""
    n = len(Q) + 1
    w = np.arange(1, n) - k                                     # rank - k for ranks 1..n-1
    t_pen = np.sum(w[k:, None] * Q[k:, :k])
    c_pen = np.sum(Q[:k, k:] * w[None, k:])
    g = _normaliser(n, k)
    return 1.0 - g * t_pen, 1.0 - g * c_pen


def knn_preservation(RX, RY, k):
    """Fraction of k data neighbours kept among the k map neighbours (Q_NX(k) in co-ranking terms)."""
    return float(np.mean(((RX >= 1) & (RX <= k) & (RY >= 1) & (RY <= k)).sum(1) / k))


def brute_force_tc(X, Y, k):
    """Plain-Python reference: explicit neighbour lists and set differences."""
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    n = len(X)
    dX = [[float(np.sum((X[i] - X[j]) ** 2)) for j in range(n)] for i in range(n)]
    dY = [[float(np.sum((Y[i] - Y[j]) ** 2)) for j in range(n)] for i in range(n)]
    t_pen = c_pen = 0.0
    for i in range(n):
        ordX = sorted((j for j in range(n) if j != i), key=lambda j: (dX[i][j], j))
        ordY = sorted((j for j in range(n) if j != i), key=lambda j: (dY[i][j], j))
        rX = {j: r + 1 for r, j in enumerate(ordX)}
        rY = {j: r + 1 for r, j in enumerate(ordY)}
        nX, nY = set(ordX[:k]), set(ordY[:k])
        t_pen += sum(rX[j] - k for j in nY - nX)
        c_pen += sum(rY[j] - k for j in nX - nY)
    g = _normaliser(n, k)
    return 1.0 - g * t_pen, 1.0 - g * c_pen


def expected_random(n, k):
    """Expected T (and C) when the map ordering is unrelated to the data ordering:
    each of the k map neighbours is an intruder with probability (n-1-k)/(n-1) and then has a
    data rank uniform on k+1..n-1, mean penalty (n-k)/2. Gives
    1 - (n-k)(n-1-k) / ((n-1)(2n-3k-1)), close to 0.5 when k << n."""
    return 1.0 - (n - k) * (n - 1 - k) / ((n - 1) * (2 * n - 3 * k - 1))


def make_ring(rng, n=300, d=10, radius=10.0, noise=0.3):
    """Cells on a closed cycle (e.g. a cell-cycle ring) in the first two of d dimensions, plus noise."""
    theta = np.sort(rng.uniform(0, 2 * np.pi, n))
    X = noise * rng.standard_normal((n, d))
    X[:, 0] += radius * np.cos(theta)
    X[:, 1] += radius * np.sin(theta)
    return X, theta


def embeddings_of_ring(X, theta, n_pieces=12, rng=None):
    """Four 2D maps of the ring: faithful (PCA), fold (projection onto one axis), tear (ring cut into arcs laid
    out in shuffled order), and random."""
    rng = np.random.default_rng(0) if rng is None else rng
    Xc = X - X.mean(0)
    U, s, _ = np.linalg.svd(Xc, full_matrices=False)
    pca = U[:, :2] * s[:2]
    fold = np.c_[pca[:, 0], np.zeros(len(X))]                   # circle squashed onto a line: angles +a and -a meet
    piece = np.minimum((theta / (2 * np.pi) * n_pieces).astype(int), n_pieces - 1)
    slot = rng.permutation(n_pieces)
    local = theta - piece * (2 * np.pi / n_pieces)              # position within its arc
    tear = np.c_[slot[piece] * 4.0 * (2 * np.pi / n_pieces) + local, np.zeros(len(X))]
    tear[:, 1] = 0.01 * rng.standard_normal(len(X))
    rand = rng.standard_normal((len(X), 2))
    return {"faithful_pca": pca, "fold_projection_to_1d": fold, "tear_into_%d_arcs" % n_pieces: tear,
            "random_positions": rand}


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, theta = make_ring(rng)
    n = len(X)
    out = {"item": "030-trustworthiness-continuity", "seed": seed, "n_cells": n,
           "data": "300 cells on a noisy ring (radius 10, noise sd 0.3) in 10 dimensions"}

    maps = embeddings_of_ring(X, theta, rng=np.random.default_rng(seed + 1))
    RX = rank_matrix(X)
    res = {}
    for name, Y in maps.items():
        RY = rank_matrix(Y)
        row = {}
        for k in (5, 20, 60):
            row["k_%d" % k] = {"trustworthiness": _r(trustworthiness(X, Y, k, RX, RY), 3),
                               "continuity": _r(continuity(X, Y, k, RX, RY), 3),
                               "knn_preserved": _r(knn_preservation(RX, RY, k), 3)}
        res[name] = row
    out["by_embedding"] = res
    out["expected_random_closed_form"] = {"k_%d" % k: _r(expected_random(n, k), 3) for k in (5, 20, 60)}

    # agreement checks on a small subsample
    sub = np.random.default_rng(seed).choice(n, 60, replace=False)
    Xs, Ys = X[sub], maps["fold_projection_to_1d"][sub]
    RXs, RYs = rank_matrix(Xs), rank_matrix(Ys)
    t, c = trustworthiness(Xs, Ys, 7, RXs, RYs), continuity(Xs, Ys, 7, RXs, RYs)
    tq, cq = tc_from_coranking(coranking_matrix(RXs, RYs), 7)
    tb, cb = brute_force_tc(Xs, Ys, 7)
    out["agreement_on_60_cell_subsample_k7"] = {
        "max_abs_difference_rank_vs_coranking": float("%.3g" % max(abs(t - tq), abs(c - cq))),
        "max_abs_difference_rank_vs_brute_force": float("%.3g" % max(abs(t - tb), abs(c - cb)))}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
