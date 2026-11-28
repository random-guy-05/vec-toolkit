#!/usr/bin/env python3
"""Methods Kit 025: diffusion maps with density normalisation.

A diffusion map embeds cells with the eigenvectors of a random walk on a
similarity graph. The walk's eigenfunctions depend on how densely the cells were
sampled, not only on the shape of the manifold, unless the kernel is first
normalised by the sampling density: K_alpha = D^-alpha K D^-alpha. With alpha = 1
the walk approximates the Laplace-Beltrami operator of the manifold whatever
the sampling density; with alpha = 0 it also feels the density; alpha = 1/2
gives the Fokker-Planck diffusion. This item implements the construction and
checks it on a curve sampled very unevenly, where the answer is known.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def gaussian_kernel(X, eps):
    d2 = ((X[:, None, :] - X[None, :, :]) ** 2).sum(2)
    return np.exp(-d2 / eps)


def diffusion_map(X, eps, alpha=1.0, n_comp=3, t=1.0):
    """Diffusion-map coordinates.

    K = exp(-|x-y|^2 / eps); K_alpha = D^-alpha K D^-alpha with D = row sums of K;
    P = D_alpha^-1 K_alpha (row-stochastic). P shares eigenvalues with the
    symmetric S = D_alpha^-1/2 K_alpha D_alpha^-1/2, whose eigenvectors v give
    right eigenvectors of P as psi = D_alpha^-1/2 v. Returns (coords, eigenvalues)
    where coords[:, j] = lambda_{j+1}^t * psi_{j+1} (the trivial constant psi_0 is dropped)
    and eigenvalues has the n_comp + 1 largest values (the first is 1).
    """
    K = gaussian_kernel(X, eps)
    q = K.sum(1)
    Ka = K / np.outer(q ** alpha, q ** alpha)
    d = Ka.sum(1)
    S = Ka / np.sqrt(np.outer(d, d))
    w, V = np.linalg.eigh((S + S.T) / 2)
    order = np.argsort(w)[::-1][:n_comp + 1]
    w, V = w[order], V[:, order]
    psi = V / np.sqrt(d)[:, None]
    psi = psi / np.sqrt((psi ** 2).mean(0))          # unit RMS
    return psi[:, 1:] * (w[1:] ** t), w


def transition_matrix(X, eps, alpha=1.0):
    K = gaussian_kernel(X, eps)
    q = K.sum(1)
    Ka = K / np.outer(q ** alpha, q ** alpha)
    return Ka / Ka.sum(1, keepdims=True)


def spearman_abs(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    return abs(float(np.corrcoef(ra, rb)[0, 1]))


def corr_with_reference_on_uniform_grid(psi, t, ref_fn, n_grid=200):
    """|corr| between psi (known at the sorted arclengths t) and ref_fn, both evaluated on a grid
    that is uniform in arclength, so that densely sampled stretches do not dominate."""
    g = np.linspace(t.min(), t.max(), n_grid)
    return abs(float(np.corrcoef(np.interp(g, t, psi), ref_fn(g))[0, 1]))


def midpoint_fraction(psi, t):
    """|psi(L/2) - psi(0)| / |psi(L) - psi(0)|: 0.5 for cos(pi t / L), which is symmetric about the
    midpoint; far from 0.5 when the coordinate spends its range on the densely sampled end."""
    mid = np.interp(0.5 * (t.min() + t.max()), t, psi)
    return abs(mid - psi[0]) / abs(psi[-1] - psi[0])


def make_uneven_curve(rng, n=500, length=1.0, rate=5.0, noise=0.0):
    """Cells along an arc of a circle of radius 1.5 (arclength t in [0, length]) with density
    proportional to exp(-rate * t / length): dense at one end, sparse at the other."""
    u = rng.random(n)
    t = np.sort(-np.log(1 - u * (1 - np.exp(-rate))) / rate * length)
    theta = t / 1.5
    X = 1.5 * np.c_[np.cos(theta), np.sin(theta)]
    return X + noise * rng.standard_normal(X.shape), t


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, t = make_uneven_curve(rng)
    L = t.max()
    # cos(pi t / L) is the first nontrivial Neumann eigenfunction of the Laplace-Beltrami operator on [0, L]
    eps = 0.02
    out = {"item": "025-diffusion-maps-density-normalised", "seed": seed, "n_cells": len(X),
           "sampling": "density along the curve proportional to exp(-5 t / L)",
           "fraction_of_cells_in_first_tenth_of_curve": _r(np.mean(t < 0.1 * L), 3)}
    res = {}
    for alpha in (0.0, 0.5, 1.0):
        coords, w = diffusion_map(X, eps, alpha, n_comp=3)
        P = transition_matrix(X, eps, alpha)
        psi1 = coords[:, 0]
        res["alpha_%.1f" % alpha] = {
            "largest_eigenvalues": [_r(v, 5) for v in w],
            "row_sums_of_P_max_error": _r(np.abs(P.sum(1) - 1).max(), 12),
            "abs_corr_psi1_with_cos_pi_t_over_L_uniform_in_arclength": _r(
                corr_with_reference_on_uniform_grid(psi1, t, lambda g: np.cos(np.pi * g / L)), 4),
            "abs_spearman_psi1_with_arclength": _r(spearman_abs(psi1, t), 4),
            "psi1_fraction_of_range_reached_at_half_arclength": _r(midpoint_fraction(psi1, t), 3)}
    out["by_alpha"] = res
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
