#!/usr/bin/env python3
"""Toolkit 070: do two boards rank teams the same way? Kendall tau-b with ties, a
permutation p-value, a team-bootstrap interval and top-k overlap.

Boards in one challenge share teams but not metrics. tau-b counts concordant (C) and
discordant (D) team pairs and corrects for ties (lattice-valued boards tie often):
    tau_b = (C - D) / sqrt((C + D + Tx) * (C + D + Ty))
where Tx / Ty are pairs tied only in x / only in y. The p-value permutes one board's
scores across teams; the interval resamples teams with replacement. Synthetic boards.
"""
import argparse
import json

import numpy as np

BOARDS = ("temporal", "heart", "embryo", "perturb_lattice")


def make_boards(seed, n_teams=20):
    """Common latent skill + board-specific noise; the last board is k/12-valued (ties)."""
    rng = np.random.default_rng(seed)
    skill = rng.normal(0, 1, n_teams)
    weight = np.array([0.9, 0.6, 0.75, 0.5])
    s = skill[:, None] * weight + rng.normal(0, 1, (n_teams, 4)) * np.sqrt(1 - weight ** 2)
    s[:, 3] = np.round(np.clip(6 + 3 * s[:, 3], 0, 12)) / 12 * 100
    return np.round(60 + 8 * s[:, :3], 4).tolist(), s[:, 3].round(4).tolist(), skill


def counts(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    i, j = np.triu_indices(len(x), 1)
    dx, dy = np.sign(x[i] - x[j]), np.sign(y[i] - y[j])
    c = int(np.sum(dx * dy > 0))
    d = int(np.sum(dx * dy < 0))
    tx = int(np.sum((dx == 0) & (dy != 0)))
    ty = int(np.sum((dy == 0) & (dx != 0)))
    return c, d, tx, ty


def tau_b(x, y):
    c, d, tx, ty = counts(x, y)
    den = np.sqrt((c + d + tx) * (c + d + ty))
    return float((c - d) / den) if den > 0 else 0.0


def tau_a(x, y):
    c, d, _, _ = counts(x, y)
    n = len(x)
    return float((c - d) / (n * (n - 1) / 2))


def permutation_p(x, y, n_perm, rng):
    """Two-sided p for tau_b = 0 by permuting y."""
    obs = abs(tau_b(x, y))
    y = np.asarray(y)
    hits = sum(abs(tau_b(x, rng.permutation(y))) >= obs - 1e-12 for _ in range(n_perm))
    return (1 + hits) / (1 + n_perm)


def bootstrap_ci(x, y, n_boot, rng, level=0.95):
    x, y = np.asarray(x), np.asarray(y)
    v = []
    for _ in range(n_boot):
        k = rng.integers(0, len(x), len(x))
        v.append(tau_b(x[k], y[k]))
    a = (1 - level) / 2
    return [float(np.quantile(v, a)), float(np.quantile(v, 1 - a))]


def topk_overlap(x, y, k):
    tx = set(np.argsort(-np.asarray(x), kind="stable")[:k])
    ty = set(np.argsort(-np.asarray(y), kind="stable")[:k])
    return len(tx & ty) / k


def run(seed=7, n_perm=999, n_boot=500, k=5):
    cont, latt, _ = make_boards(seed)
    cols = [np.array(cont)[:, i] for i in range(3)] + [np.array(latt)]
    rng = np.random.default_rng(seed + 1)
    pairs = []
    for i in range(4):
        for j in range(i + 1, 4):
            x, y = cols[i], cols[j]
            c, d, tx, ty = counts(x, y)
            pairs.append({"boards": [BOARDS[i], BOARDS[j]], "tau_b": round(tau_b(x, y), 4),
                          "tau_a": round(tau_a(x, y), 4), "concordant": c, "discordant": d,
                          "ties_x_only": tx, "ties_y_only": ty,
                          "perm_p": round(permutation_p(x, y, n_perm, rng), 4),
                          "boot_ci95": [round(v, 3) for v in bootstrap_ci(x, y, n_boot, rng)],
                          "top%d_overlap" % k: topk_overlap(x, y, k)})
    return {"seed": seed, "n_teams": len(cont), "pairs": pairs}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
