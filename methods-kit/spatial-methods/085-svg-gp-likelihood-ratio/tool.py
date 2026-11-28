#!/usr/bin/env python3
"""Methods Kit 085: spatially variable genes by Gaussian-process likelihood ratio.

Model for one gene across n spots: y ~ N(mu 1, s^2 (delta K_l + I)), with K_l a
squared-exponential kernel of length scale l and delta the ratio of spatial to
non-spatial variance. The null is delta = 0. After removing the mean
direction, the covariance is diagonal in the eigenbasis of K_l, so the
likelihood for any delta has a closed form and all genes and all deltas can be
evaluated with one eigendecomposition per length scale. The log-likelihood
ratio against delta = 0, maximised over a grid of delta and l, ranks genes;
the fraction of spatial variance delta / (1 + delta) says how much of the
gene's variance is spatial.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def sq_exp_kernel(coords, length):
    d2 = ((coords[:, None, :] - coords[None, :, :]) ** 2).sum(2)
    return np.exp(-d2 / (2 * length ** 2))


def mean_free_basis(n):
    """Orthonormal basis B (n, n-1) of the space orthogonal to the all-ones vector."""
    Q, _ = np.linalg.qr(np.ones((n, 1)), mode="complete")
    return Q[:, 1:]


def gp_lr_scan(Y, coords, lengths, deltas):
    """LLR[l, delta, gene] = 2 (max log-lik(delta, l) - log-lik(delta = 0)).

    Restricted (mean-free) likelihood: with z = U' B' y, var(z_i) = s^2 (delta lam_i + 1),
    profile s^2 = mean_i z_i^2 / (delta lam_i + 1), and
    LLR = -m log(s^2(delta) / s^2(0)) - sum_i log(delta lam_i + 1), m = n - 1.
    """
    n = len(coords)
    B = mean_free_basis(n)
    Yb = B.T @ (Y - Y.mean(0))
    m = n - 1
    out = np.zeros((len(lengths), len(deltas), Y.shape[1]))
    s0 = (Yb ** 2).sum(0) / m
    for a, l in enumerate(lengths):
        lam, U = np.linalg.eigh(B.T @ sq_exp_kernel(coords, l) @ B)
        lam = np.maximum(lam, 0.0)
        Z2 = (U.T @ Yb) ** 2
        for b, d in enumerate(deltas):
            s2 = ((1.0 / (d * lam + 1.0)) @ Z2) / m
            out[a, b] = -m * np.log(s2 / s0) - np.log(d * lam + 1.0).sum()
    return out


def best_fit(llr, lengths, deltas):
    """Per gene: max LLR (clipped at 0), best length scale, best delta, FSV = delta / (1 + delta)."""
    a, b, g = llr.shape
    flat = llr.reshape(a * b, g)
    k = flat.argmax(0)
    best = np.maximum(flat[k, np.arange(g)], 0.0)
    ls, ds = np.asarray(lengths)[k // b], np.asarray(deltas)[k % b]
    return best, ls, ds, ds / (1 + ds)


def chi2_p(llr):
    """Boundary mixture 0.5 chi2_0 + 0.5 chi2_1 (delta >= 0 lies on the edge of the parameter space)."""
    llr = np.asarray(llr, float)
    return np.where(llr > 0, 0.5 * np.array([math.erfc(math.sqrt(v / 2)) for v in llr.ravel()]).reshape(llr.shape), 1.0)


def empirical_p(llr, null_llr):
    """(1 + #{null >= observed}) / (N + 1): accounts for the maximisation over length scales."""
    null_llr = np.sort(np.asarray(null_llr, float))
    cnt = len(null_llr) - np.searchsorted(null_llr, llr, side="left")
    return (1 + cnt) / (len(null_llr) + 1)


def random_field(coords, ell, rng, n_feat=80):
    """Random Fourier feature draw from a squared-exponential Gaussian process of length ell."""
    w = rng.normal(0, 1 / ell, (n_feat, 2))
    b = rng.uniform(0, 2 * np.pi, n_feat)
    f = np.sqrt(2 / n_feat) * (np.cos(coords @ w.T + b) @ rng.normal(size=n_feat))
    return f / f.std()


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n = 300
    coords = rng.random((n, 2))
    lengths = np.geomspace(0.04, 0.45, 7)
    deltas = np.logspace(-2, 2.5, 30)
    names, cols = [], []
    for _ in range(200):
        cols.append(rng.normal(size=n) * rng.uniform(0.3, 3) + rng.normal(0, 2))
        names.append("null")
    truth_l = []
    for ell in (0.07, 0.15, 0.3):
        for _ in range(6):
            cols.append(random_field(coords, ell, rng) + rng.normal(size=n))
            names.append("field_l=%g" % ell)
            truth_l.append(ell)
    step = (coords[:, 0] > 0.5).astype(float)
    cols.append(1.2 * (step - 0.5) / 0.5 + rng.normal(size=n)); names.append("sharp_two_domain_step"); truth_l.append(np.nan)
    spike = rng.normal(size=n); spike[17] += 15.0
    cols.append(spike); names.append("single_spot_outlier"); truth_l.append(np.nan)
    Y = np.array(cols).T
    names = np.array(names)
    llr = gp_lr_scan(Y, coords, lengths, deltas)
    best, ls, ds, fsv = best_fit(llr, lengths, deltas)
    nm = names == "null"
    p_chi = chi2_p(best)
    # empirical null: LLR of fresh white-noise genes with the same coordinates
    null_llr = best_fit(gp_lr_scan(rng.normal(size=(n, 400)), coords, lengths, deltas), lengths, deltas)[0]
    p_emp = empirical_p(best, null_llr)
    res = {"null_genes": {"rejection_rate_at_0.05_chi2_mixture": _r(np.mean(p_chi[nm] < 0.05), 3),
                          "rejection_rate_at_0.05_empirical_null": _r(np.mean(p_emp[nm] < 0.05), 3),
                          "median_best_llr": _r(np.median(best[nm]), 3)},
           "planted": {}}
    for key in ("field_l=0.07", "field_l=0.15", "field_l=0.3"):
        m = names == key
        res["planted"][key] = {"median_llr": _r(np.median(best[m]), 1),
                               "median_best_length_scale": _r(np.median(ls[m]), 3),
                               "median_fraction_spatial_variance": _r(np.median(fsv[m]), 3),
                               "fraction_detected_empirical_p<0.05": _r(np.mean(p_emp[m] < 0.05), 2)}
    for key in ("sharp_two_domain_step", "single_spot_outlier"):
        i = int(np.nonzero(names == key)[0][0])
        res["planted"][key] = {"llr": _r(best[i], 1), "best_length_scale": _r(ls[i], 3),
                               "fraction_spatial_variance": _r(fsv[i], 3), "empirical_p": _r(p_emp[i], 4)}
    return {"item": "085-svg-gp-likelihood-ratio", "seed": seed, "n_spots": n,
            "length_scale_grid": [_r(v, 3) for v in lengths], "n_null_genes_for_empirical_null": 400, **res}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
