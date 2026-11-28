#!/usr/bin/env python3
"""Methods Kit 166: cell sorting by differential adhesion in a cellular Potts model.

A cellular Potts model (Graner and Glazier 1992) represents each cell as a set
of lattice sites carrying the same cell label. The tissue evolves by
Metropolis copy attempts: a random site tries to take the label of a random
neighbouring site, which is accepted with probability min(1, exp(-dH / T)).
The energy has a contact term and a volume constraint,

    H = sum over neighbouring site pairs with different labels of J(type_a, type_b)
        + lambda * sum over cells of (volume - target volume)^2.

If unlike cells stick less than like cells, J_AB > (J_AA + J_BB) / 2, a mixed
aggregate sorts into clusters (the differential adhesion hypothesis,
Steinberg 1963). With J_AB equal to that mean there is no driving force and
the two types stay mixed.

Toy model: 2D, periodic box completely filled with cells (no medium), Moore
(8-site) neighbourhood for contacts, no cell division or chemotaxis, and the
labels are not forced to stay connected. All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


_DIRS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def init_grid(rng, cells_per_side, cell_side):
    """Square cells on a regular grid, each given a random type 0 or 1
    (half of each). Returns (sigma, types) with sigma an (N, N) label array."""
    lab = np.arange(cells_per_side ** 2).reshape(cells_per_side, cells_per_side)
    sigma = np.kron(lab, np.ones((cell_side, cell_side), int))
    k = cells_per_side ** 2
    types = np.zeros(k, int)
    types[rng.permutation(k)[: k // 2]] = 1
    return sigma, types


def total_energy(sigma, types, J, lam, target_volume):
    """H for the whole lattice: each unordered neighbouring site pair once."""
    H = 0.0
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        other = np.roll(sigma, (-dy, -dx), (0, 1))
        diff = sigma != other
        H += float(np.sum(np.asarray(J)[types[sigma][diff], types[other][diff]]))
    vol = np.bincount(sigma.ravel(), minlength=len(types))
    return H + lam * float(np.sum((vol - target_volume) ** 2))


def heterotypic_fraction(sigma, types):
    """Among neighbouring site pairs that belong to different cells, the
    fraction whose two cells have different types."""
    het = tot = 0
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        other = np.roll(sigma, (-dy, -dx), (0, 1))
        diff = sigma != other
        het += int(np.sum(types[sigma][diff] != types[other][diff]))
        tot += int(diff.sum())
    return het / max(tot, 1)


def run_mcs(sigma, types, J, lam, target_volume, T, n_mcs, rng, record_every=0):
    """Metropolis dynamics. One Monte Carlo step (MCS) = N*N copy attempts.

    Returns the updated sigma and, if record_every > 0, a list of
    (mcs, energy, heterotypic fraction) samples including mcs 0.
    """
    n = sigma.shape[0]
    if T < 0 or sigma.shape != (n, n) or n < 3:
        raise ValueError("use a square lattice of side at least 3 and nonnegative temperature")
    N2 = n * n
    nbr = [[((y + dy) % n) * n + (x + dx) % n for dy, dx in _DIRS] for y in range(n) for x in range(n)]
    s = sigma.ravel().tolist()
    tau = [int(t) for t in types]
    Jl = [[float(v) for v in row] for row in np.asarray(J)]
    vol = np.bincount(sigma.ravel(), minlength=len(types)).tolist()
    V = float(target_volume)
    samples = []
    if record_every:
        samples.append((0, total_energy(sigma, types, J, lam, V), heterotypic_fraction(sigma, types)))
    for mcs in range(1, n_mcs + 1):
        sites = rng.integers(0, N2, N2).tolist()
        dirs = rng.integers(0, 8, N2).tolist()
        us = rng.random(N2).tolist()
        for site, d, u in zip(sites, dirs, us):
            a = s[site]
            nb = nbr[site]
            b = s[nb[d]]
            if a == b:
                continue
            ta, tb = tau[a], tau[b]
            dH = 0.0
            for m in nb:
                c = s[m]
                tc = tau[c]
                dH += (Jl[tb][tc] if c != b else 0.0) - (Jl[ta][tc] if c != a else 0.0)
            va, vb = vol[a], vol[b]
            dH += lam * (2.0 * (vb - V) + 1.0 + (-2.0 * (va - V) + 1.0))
            if dH <= 0 or (T > 0 and u < math.exp(-dH / T)):
                s[site] = b
                vol[a] -= 1
                vol[b] += 1
        if record_every and mcs % record_every == 0:
            sg = np.array(s).reshape(n, n)
            samples.append((mcs, total_energy(sg, types, J, lam, V), heterotypic_fraction(sg, types)))
    return np.array(s).reshape(n, n), samples


def adhesion_matrix(j_like, j_unlike):
    return np.array([[j_like, j_unlike], [j_unlike, j_like]], float)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    cells, side, V, lam, T = 7, 4, 16, 2.0, 3.0
    out = {"item": "166-cellular-potts-cell-sorting", "seed": seed, "cells": cells * cells, "lattice": cells * side,
           "target_volume": V, "lambda": lam, "temperature": T, "mcs": 300}
    rows = {}
    for label, j_unlike in (("differential_adhesion_J_AB=8", 8.0), ("no_driving_force_J_AB=2", 2.0)):
        r = np.random.default_rng(seed)
        sigma, types = init_grid(r, cells, side)
        J = adhesion_matrix(2.0, j_unlike)
        sigma, smp = run_mcs(sigma, types, J, lam, V, T, 300, r, record_every=50)
        vol = np.bincount(sigma.ravel(), minlength=len(types))
        rows[label] = {"energy_at_mcs": {str(m): _r(e, 1) for m, e, _ in smp},
                       "heterotypic_fraction_at_mcs": {str(m): _r(h, 3) for m, _, h in smp},
                       "mean_cell_volume": _r(vol.mean(), 3), "volume_sd": _r(vol.std(), 3)}
    out["runs"] = rows
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
