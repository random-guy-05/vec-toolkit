#!/usr/bin/env python3
"""Methods Kit 165: Notch-Delta lateral inhibition and salt-and-pepper patterns.

Each cell makes Delta (a ligand) and senses its neighbours' Delta through
Notch. Notch activity in a cell represses its own Delta production. Cells
with more Delta therefore push their neighbours towards low Delta, and a
nearly uniform sheet breaks into isolated high-Delta cells surrounded by
low-Delta cells (a salt-and-pepper pattern).

The model is the one of Collier, Monk, Maini and Lewis (1996), on a periodic
hexagonal lattice with six neighbours:

    dN_i/dt = F(mean Delta of neighbours of i) - N_i
    dD_i/dt = nu (G(N_i) - D_i)
    F(x) = x^k / (a + x^k)      G(x) = 1 / (1 + b x^h)

Linear stability of the uniform state is computed from the loop gain
|F'(D*) G'(N*)| and the smallest eigenvalue mu_min of the lattice's
neighbour-averaging operator (-1/2 on a hexagonal lattice): the uniform
state is unstable when the gain exceeds 1/|mu_min|.

Toy model: two variables per cell, a fixed lattice, no cell movement, no
signalling filopodia, no cis-inhibition. All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def hex_neighbors(nx, ny):
    """Six neighbours per cell of an nx x ny periodic hexagonal lattice
    (offset rows; ny must be even). Cell index = row * nx + col."""
    if ny % 2:
        raise ValueError("ny must be even for a periodic offset-row lattice")
    nb = np.zeros((nx * ny, 6), int)
    for r in range(ny):
        for c in range(nx):
            shift = 1 if r % 2 else -1
            lst = [(r, c - 1), (r, c + 1), (r - 1, c), (r - 1, c + shift), (r + 1, c), (r + 1, c + shift)]
            nb[r * nx + c] = [(rr % ny) * nx + (cc % nx) for rr, cc in lst]
    return nb


def neighbor_average_matrix(nb):
    n = len(nb)
    W = np.zeros((n, n))
    for i in range(n):
        for j in nb[i]:
            W[i, j] += 1.0 / nb.shape[1]
    return W


def F(x, a, k):
    return x ** k / (a + x ** k)


def G(x, b, h):
    return 1.0 / (1.0 + b * x ** h)


def uniform_state(a, b, k, h):
    """Fixed point (N*, D*) of N = F(D), D = G(N): root of N - F(G(N)) by bisection."""
    lo, hi = 0.0, 1.0
    f = lambda n: n - F(G(n, b, h), a, k)
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    N = 0.5 * (lo + hi)
    return N, G(N, b, h)


def slopes(a, b, k, h):
    """(F'(D*), G'(N*)) at the uniform state; F' > 0 and G' < 0."""
    N, D = uniform_state(a, b, k, h)
    dF = k * D ** (k - 1) * a / (a + D ** k) ** 2
    dG = -h * b * N ** (h - 1) / (1 + b * N ** h) ** 2
    return float(dF), float(dG)


def loop_gain(a, b, k, h):
    """|F'(D*)| * |G'(N*)| at the uniform state (analytic derivatives)."""
    dF, dG = slopes(a, b, k, h)
    return abs(dF * dG)


def linear_growth_rate(a, b, k, h, nu, mu):
    """Largest real eigenvalue part of [[-1, F' mu], [nu G', -nu]] for a lattice
    mode whose neighbour-average eigenvalue is mu."""
    dF, dG = slopes(a, b, k, h)
    M = np.array([[-1.0, dF * mu], [nu * dG, -nu]])
    return float(np.max(np.linalg.eigvals(M).real))


def predicted_unstable(a, b, k, h, mu_min=-0.5):
    """Uniform state is unstable to a lattice mode with eigenvalue mu < 0 iff gain * |mu| > 1."""
    return loop_gain(a, b, k, h) * abs(mu_min) > 1.0


def simulate(nb, a, b, k, h, nu, t_end, dt, rng, noise=0.01):
    """Forward Euler on all cells at once.

    Rates are O(1) (N relaxes at rate 1, D at rate nu; the nonlinear
    couplings have slopes of order the loop gain), so dt = 0.05 keeps
    dt * max rate well below 1. Returns N, D at t_end.
    """
    N0, D0 = uniform_state(a, b, k, h)
    N = N0 * (1 + noise * rng.standard_normal(len(nb)))
    D = D0 * (1 + noise * rng.standard_normal(len(nb)))
    for _ in range(int(round(t_end / dt))):
        mean_D = D[nb].mean(1)
        N = N + dt * (F(mean_D, a, k) - N)
        D = D + dt * nu * (G(N, b, h) - D)
    return N, D


def pattern_stats(nb, D):
    """Fraction of high-Delta cells (Delta above the mid-range), fraction of
    neighbour pairs that are both high, and the contrast max/min."""
    thr = 0.5 * (D.max() + D.min())
    high = D > thr
    pairs_hh = (high[:, None] & high[nb]).sum() / 2.0
    pairs = nb.size / 2.0
    return {"fraction_high_delta": float(high.mean()),
            "adjacent_high_pair_fraction": float(pairs_hh / pairs),
            "delta_max_over_min": float(D.max() / max(D.min(), 1e-12))}


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    a, k, h, nu = 0.01, 2, 2, 1.0
    nx, ny = 16, 16
    nb = hex_neighbors(nx, ny)
    W = neighbor_average_matrix(nb)
    mu = np.linalg.eigvalsh((W + W.T) / 2)
    out = {"item": "165-notch-delta-lateral-inhibition", "seed": seed, "lattice": [nx, ny],
           "neighbour_average_eigenvalue_min": _r(mu.min(), 4), "neighbour_average_eigenvalue_max": _r(mu.max(), 4),
           "parameters": {"a": a, "k": k, "h": h, "nu": nu}}
    rows = {}
    for b in (1.0, 3.0, 10.0, 100.0, 1000.0):
        gain = loop_gain(a, b, k, h)
        N, D = simulate(nb, a, b, k, h, nu, 200.0, 0.05, rng)
        st = pattern_stats(nb, D)
        formed = bool(st["delta_max_over_min"] > 2.0)
        rows["b=%g" % b] = {"loop_gain": _r(gain, 4), "predicted_unstable": predicted_unstable(a, b, k, h, float(mu.min())),
                            "growth_rate_of_most_unstable_mode": _r(linear_growth_rate(a, b, k, h, nu, float(mu.min())), 4),
                            "delta_max_over_min": _r(st["delta_max_over_min"], 3),
                            "pattern_formed": formed,
                            "fraction_high_delta": _r(st["fraction_high_delta"], 3) if formed else None,
                            "adjacent_high_pair_fraction": _r(st["adjacent_high_pair_fraction"], 4) if formed else None}
    out["by_Delta_repression_strength_b"] = rows

    N, D = simulate(nb, a, 100.0, k, h, nu, 200.0, 0.05, np.random.default_rng(seed))
    mean_D_nb = D[nb].mean(1)
    thr = 0.5 * (D.max() + D.min())
    high = D > thr
    out["pattern_at_b_100"] = {"cells": int(len(D)), "high_delta_cells": int(high.sum()),
                               "mean_Delta_of_neighbours_of_high_cells": _r(mean_D_nb[high].mean(), 4),
                               "mean_Delta_of_neighbours_of_low_cells": _r(mean_D_nb[~high].mean(), 4),
                               "mean_Notch_high_cells": _r(N[high].mean(), 4), "mean_Notch_low_cells": _r(N[~high].mean(), 4)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
