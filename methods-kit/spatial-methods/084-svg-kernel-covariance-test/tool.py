#!/usr/bin/env python3
"""Methods Kit 084: spatially variable genes with a kernel covariance test.

A gene is spatially variable if nearby spots have more similar expression
than distant ones. Write the expression of a gene across n spots as
y = X b + s + e, with X the covariates (intercept, log library size, ...),
s a random spatial effect with covariance tau * K (K a kernel on coordinates)
and e white noise. Testing tau = 0 is a variance-component score test: the
statistic is Q = e_hat' K e_hat / sigma_hat^2 on the covariate residuals, and
under the null Q is a weighted sum of chi-square(1) variables whose weights are
the eigenvalues of M K M (M the residual projector), treating the plug-in
sigma_hat^2 as known (the usual large-n approximation of SKAT-type tests).
This item computes that tail probability by Imhof's numerical inversion, tests
several kernel length scales, and combines them with the Cauchy combination
rule.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


_trapezoid = getattr(np, "trapezoid", None) or np.trapz


def _r(x, d=4):
    return float(round(float(x), d))


def gaussian_kernel(coords, length):
    d2 = ((coords[:, None, :] - coords[None, :, :]) ** 2).sum(2)
    return np.exp(-d2 / (2 * length ** 2))


def residual_projector(covariates, n):
    """M = I - X (X'X)^-1 X'. covariates (n, p) without the intercept column."""
    X = np.ones((n, 1)) if covariates is None else np.column_stack([np.ones(n), covariates])
    Qm, _ = np.linalg.qr(X)
    return np.eye(n) - Qm @ Qm.T, X.shape[1]


class WeightedChi2:
    """Survival function of sum_i lam_i z_i^2 (z_i iid N(0,1)) by Imhof's formula

    P(Q > x) = 1/2 + (1/pi) * int_0^inf sin(theta(u)) / (u rho(u)) du,
    theta(u) = (1/2) sum_i arctan(lam_i u) - x u / 2,
    rho(u) = prod_i (1 + lam_i^2 u^2)^(1/4).
    The part of theta that does not depend on x, and rho, are computed once per
    spectrum so thousands of genes cost one small matrix product.
    """

    def __init__(self, lam, n_grid=30000):
        lam = np.asarray(lam, float)
        lam = lam[lam > 1e-9 * lam.max()]
        self.total = float(lam.sum())
        u_hi = 1.0 / lam.max()
        for _ in range(60):
            if 0.25 * np.sum(np.log1p((lam * u_hi) ** 2)) > 30:
                break
            u_hi *= 2
        self.u_lo = 1e-7 / lam.max()
        self.u = np.geomspace(self.u_lo, u_hi, n_grid)
        U = self.u[:, None]
        self.a = 0.5 * np.arctan(lam[None, :] * U).sum(1)
        self.logrho = 0.25 * np.log1p((lam[None, :] * U) ** 2).sum(1)

    def sf(self, x):
        x = np.atleast_1d(np.asarray(x, float))
        theta = self.a[None, :] - 0.5 * x[:, None] * self.u[None, :]
        f = np.sin(theta) * np.exp(-self.logrho)[None, :] / self.u[None, :]
        integ = _trapezoid(f, self.u, axis=1) + 0.5 * (self.total - x) * self.u_lo
        return np.clip(0.5 + integ / np.pi, 0.0, 1.0)


def kernel_score_test(Y, coords, length, covariates=None):
    """p-values for every column of Y (n spots, G genes) against one Gaussian kernel."""
    n = len(coords)
    K = gaussian_kernel(coords, length)
    M, p = residual_projector(covariates, n)
    E = M @ Y
    s2 = (E * E).sum(0) / (n - p)
    Q = ((K @ E) * E).sum(0) / s2
    lam = np.linalg.eigvalsh(M @ K @ M)
    lam = lam[lam > 1e-9 * lam.max()]
    return np.maximum(WeightedChi2(lam).sf(Q), 1e-8), Q


def cauchy_combination(P, weights=None):
    """Liu & Xie style Cauchy combination of p-values along the last axis; valid under any dependence."""
    P = np.clip(np.asarray(P, float), 1e-300, 1 - 1e-12)
    w = np.full(P.shape[-1], 1.0 / P.shape[-1]) if weights is None else np.asarray(weights, float) / np.sum(weights)
    T = (w * np.tan((0.5 - P) * np.pi)).sum(-1)
    return 0.5 - np.arctan(T) / np.pi


def svg_test(Y, coords, lengths, covariates=None):
    """Per-kernel p-values (G, n_kernels) and their Cauchy combination (G,)."""
    P = np.column_stack([kernel_score_test(Y, coords, l, covariates)[0] for l in lengths])
    return P, cauchy_combination(P)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n = 300
    coords = rng.random((n, 2))
    lengths = [0.05, 0.12, 0.3]
    x, y = coords[:, 0], coords[:, 1]
    patterns = {
        "gradient": x - 0.5,
        "hotspot": np.exp(-((x - .3) ** 2 + (y - .6) ** 2) / (2 * 0.1 ** 2)),
        "stripes": np.cos(2 * np.pi * y / 0.25),
        "gradient_along_y": y - 0.5,
    }
    sd = 0.5
    log_lib = 0.8 * (x - 0.5) + rng.normal(0, 0.1, n)      # technical depth varies across the tissue
    genes, names = [], []
    for _ in range(150):
        genes.append(rng.normal(0, sd, n) + rng.normal(0, 1))
        names.append("null")
    for k, f in patterns.items():
        f = (f - f.mean()) / f.std()
        genes.append(rng.normal(0, sd, n) + 0.45 * f)
        names.append(k)
    for _ in range(30):                                  # depth-driven, not biology
        genes.append(rng.normal(0, sd, n) + 1.0 * log_lib)
        names.append("depth_only")
    Y = np.array(genes).T
    names = np.array(names)
    cov = log_lib[:, None]
    P0, c0 = svg_test(Y, coords, lengths)
    P1, c1 = svg_test(Y, coords, lengths, cov)
    rate = lambda c, m: _r(np.mean(c[m] < 0.05), 3)
    out = {"n_spots": n, "kernel_lengths": lengths,
           "null_genes": {"rejection_rate_at_0.05_per_kernel": [_r(np.mean(P1[names == "null"][:, k] < 0.05), 3) for k in range(3)],
                          "rejection_rate_at_0.05_combined": rate(c1, names == "null"),
                          "mean_p_combined": _r(c1[names == "null"].mean(), 3)},
           "planted": {k: {"p_per_kernel": [float("%.3g" % v) for v in P1[names == k][0]],
                           "p_combined": float("%.3g" % c1[names == k][0])} for k in patterns},
           "depth_only_genes_flagged_at_0.05": {"without_covariate": rate(c0, names == "depth_only"),
                                                "with_log_library_covariate": rate(c1, names == "depth_only")}}
    # exactness of the Imhof tail against a Monte Carlo draw of the same weighted sum
    K = gaussian_kernel(coords, 0.3)
    M, _ = residual_projector(cov, n)
    lam = np.linalg.eigvalsh(M @ K @ M)
    lam = lam[lam > 1e-9 * lam.max()]
    z2 = rng.normal(size=(100000, len(lam))) ** 2
    sims = z2 @ lam
    xs = np.quantile(sims, [0.5, 0.9, 0.99])
    out["imhof_versus_monte_carlo"] = {"tail_probability_target": [0.5, 0.1, 0.01],
                                       "imhof": [_r(v, 4) for v in WeightedChi2(lam).sf(xs)],
                                       "monte_carlo": [_r(np.mean(sims > v), 4) for v in xs]}
    return {"item": "084-svg-kernel-covariance-test", "seed": seed, **out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
