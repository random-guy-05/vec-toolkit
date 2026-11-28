#!/usr/bin/env python3
"""Methods Kit 067: fate probabilities from an absorbing Markov chain.

Given a cell-to-cell transition matrix P and a set of terminal cells (one
group per mature fate), the probability that a random walk started at cell i
is eventually absorbed in fate f has an exact linear-algebra solution: split
the cells into transient (T) and absorbing (A) sets, let Q = P[T, T] and
R = P[T, A]; then B = (I - Q)^-1 R is the matrix of absorption probabilities
and N = (I - Q)^-1 1 the expected number of steps to absorption. This item
builds a forward-biased kNN transition matrix on a branching point cloud,
solves for fate probabilities, and checks the solution against the
gambler's-ruin closed form and a Monte Carlo walk.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def y_cloud(n_per_unit, rng, noise=0.03, angle=0.7):
    """Stem (length 1) splitting into two arms (length 1 each). Returns X, tau (distance along the
    path from the stem start, 0..2) and arm (-1 stem, 0 / 1 for the two arms)."""
    def seg(p0, p1, t0, lab):
        n = int(n_per_unit * np.linalg.norm(p1 - p0))
        t = rng.random(n)
        return p0 + t[:, None] * (p1 - p0), t0 + t, np.full(n, lab)
    o = np.zeros(2)
    up = lambda a: np.array([np.sin(a), np.cos(a)])
    parts = [seg(np.array([0.0, -1.0]), o, 0.0, -1), seg(o, up(angle), 1.0, 0), seg(o, up(-angle), 1.0, 1)]
    X = np.vstack([p[0] for p in parts])
    return X + rng.normal(0, noise, X.shape), np.concatenate([p[1] for p in parts]), np.concatenate([p[2] for p in parts])


def forward_transitions(X, tau, k=30, bias=2.0):
    """Directed kNN random walk: P_ij proportional to exp(-d_ij^2 / 2 s^2) * exp(bias (tau_j - tau_i) / s),
    s the median distance to the k-th neighbour. Returns neighbour indices (n, k) and probabilities (n, k)."""
    s2 = (X * X).sum(1)
    D2 = np.maximum(s2[:, None] + s2[None, :] - 2 * X @ X.T, 0.0)
    np.fill_diagonal(D2, np.inf)
    nn = np.argsort(D2, axis=1)[:, :k]
    d2 = np.take_along_axis(D2, nn, 1)
    s = np.sqrt(np.median(d2[:, -1]))
    w = np.exp(-d2 / (2 * s * s) + bias * (tau[nn] - tau[:, None]) / s)
    return nn, w / w.sum(1, keepdims=True)


def dense_matrix(nn, p):
    n = len(nn)
    P = np.zeros((n, n))
    np.add.at(P, (np.repeat(np.arange(n), nn.shape[1]), nn.ravel()), p.ravel())
    return P


def absorption(P, groups):
    """Absorption probabilities and expected steps.
    groups: list of index arrays, one per fate; their cells become absorbing.
    Returns B (n, n_groups) with rows for absorbing cells set to the one-hot of their own group,
    and N (n,) expected steps to absorption (0 for absorbing cells)."""
    n = len(P)
    absorbing = np.concatenate(groups)
    label = np.full(n, -1)
    for g, idx in enumerate(groups):
        label[idx] = g
    T = np.flatnonzero(label < 0)
    Q = P[np.ix_(T, T)]
    R = np.stack([P[np.ix_(T, idx)].sum(1) for idx in groups], axis=1)
    I = np.eye(len(T))
    B = np.zeros((n, len(groups)))
    B[T] = np.linalg.solve(I - Q, R)
    B[absorbing, label[absorbing]] = 1.0
    N = np.zeros(n)
    N[T] = np.linalg.solve(I - Q, np.ones(len(T)))
    return B, N


def monte_carlo(nn, p, groups, starts, n_walks, rng, max_steps=5000):
    """Simulate walks on the sparse chain; returns the fraction absorbed in each group, per start cell."""
    n = len(nn)
    label = np.full(n, -1)
    for g, idx in enumerate(groups):
        label[idx] = g
    cum = np.cumsum(p, axis=1)
    out = np.zeros((len(starts), len(groups)))
    for a, s in enumerate(starts):
        state = np.full(n_walks, s)
        for _ in range(max_steps):
            alive = label[state] < 0
            if not alive.any():
                break
            u = rng.random(alive.sum())
            col = np.minimum((cum[state[alive]] < u[:, None]).sum(1), nn.shape[1] - 1)
            state[alive] = nn[state[alive], col]
        fin = label[state]
        for g in range(len(groups)):
            out[a, g] = np.mean(fin == g)
    return out


def gamblers_ruin_chain(N, up):
    """Walk on 0..N with step +1 w.p. up, -1 otherwise; 0 and N absorbing. Returns P."""
    P = np.zeros((N + 1, N + 1))
    for i in range(1, N):
        P[i, i + 1], P[i, i - 1] = up, 1 - up
    P[0, 0] = P[N, N] = 1.0
    return P


def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    return float(np.corrcoef(ra, rb)[0, 1])


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, tau, arm = y_cloud(300, rng)
    nn, p = forward_transitions(X, tau)
    P = dense_matrix(nn, p)
    groups = [np.flatnonzero((arm == a) & (tau > 1.9)) for a in (0, 1)]
    B, Nst = absorption(P, groups)
    stem = np.flatnonzero((arm == -1) & (tau < 0.15))
    out = {"item": "067-fate-probabilities-absorbing-chain", "seed": seed, "n_cells": len(X),
           "n_terminal_cells_per_fate": [len(g) for g in groups]}
    out["row_sums_of_B_min_max"] = [_r(B.sum(1).min(), 10), _r(B.sum(1).max(), 10)]
    out["stem_start_fate_probabilities_mean"] = [_r(v) for v in B[stem].mean(0)]
    bins = {}
    for lo, hi in ((1.0, 1.3), (1.3, 1.6), (1.6, 1.9)):
        m = (arm == 0) & (tau >= lo) & (tau < hi)
        bins["arm0_tau_%.1f-%.1f" % (lo, hi)] = _r(B[m, 0].mean())
    out["mean_probability_of_arm0_fate_along_arm0"] = bins
    rep = []
    for sd in range(8):
        r2 = np.random.default_rng(100 + sd)
        X2, tau2, arm2 = y_cloud(300, r2)
        nn2, p2 = forward_transitions(X2, tau2)
        g2 = [np.flatnonzero((arm2 == a) & (tau2 > 1.9)) for a in (0, 1)]
        B2, _ = absorption(dense_matrix(nn2, p2), g2)
        rep.append(B2[(arm2 == -1) & (tau2 < 0.15), 0].mean())
    out["stem_start_arm0_probability_over_8_resampled_clouds"] = {"mean": _r(np.mean(rep)), "sd": _r(np.std(rep))}
    out["mean_steps_to_absorption_stem_start"] = _r(Nst[stem].mean(), 1)
    pick = rng.choice(np.flatnonzero((arm == -1) | (tau < 1.6)), 6, replace=False)
    mc = monte_carlo(nn, p, groups, pick, 3000, rng)
    out["monte_carlo_vs_linear_algebra_max_abs_diff"] = _r(np.max(np.abs(mc - B[pick])))
    gr = gamblers_ruin_chain(10, 0.6)
    Bg, Ng = absorption(gr, [np.array([0]), np.array([10])])
    q = 0.4 / 0.6
    out["gamblers_ruin_check_from_state_4"] = {"linear_algebra": _r(Bg[4, 1], 8), "closed_form": _r((1 - q ** 4) / (1 - q ** 10), 8)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
