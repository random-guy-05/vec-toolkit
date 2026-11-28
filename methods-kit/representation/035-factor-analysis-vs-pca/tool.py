#!/usr/bin/env python3
"""Methods Kit 035: factor analysis versus PCA under gene-specific noise.

Factor analysis (FA) models each cell as x = L z + e, with a few shared
factors z ~ N(0, I) and gene-specific noise e ~ N(0, diag(psi)). PCA has no
noise model: it finds the directions of largest total variance, so a few very
noisy genes can capture whole components. Probabilistic PCA is the special
case psi = sigma^2 for every gene and has a closed-form solution. This item
fits FA by EM, checks that the likelihood never decreases, compares the
recovered loading subspace with PCA and PPCA when noise differs between genes,
and shows that FA is equivariant to rescaling genes while PCA is not.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def covariance(X):
    Xc = X - X.mean(0)
    return Xc.T @ Xc / len(X)


def gaussian_loglik(S, C, n):
    """Log-likelihood of n centred samples with sample covariance S under N(0, C)."""
    p = len(S)
    R = np.linalg.cholesky(C)                       # C = R R^T, so log det C = 2 sum log diag R
    logdet = 2.0 * np.sum(np.log(np.diag(R)))
    return float(-0.5 * n * (p * np.log(2 * np.pi) + logdet + np.trace(np.linalg.solve(C, S))))


def pca_loadings(X, k):
    """Top-k eigenvectors (genes, k) and all eigenvalues (descending) of the sample covariance."""
    evals, evecs = np.linalg.eigh(covariance(X))
    order = np.argsort(evals)[::-1]
    return evecs[:, order[:k]], evals[order]


def ppca(X, k):
    """Probabilistic PCA, closed form (Tipping & Bishop 1999): sigma^2 = mean of the discarded eigenvalues,
    L = U_k (Lambda_k - sigma^2 I)^{1/2}. Returns (L (genes, k), sigma2)."""
    U, lam = pca_loadings(X, k)
    sigma2 = float(lam[k:].mean())
    return U * np.sqrt(np.maximum(lam[:k] - sigma2, 0.0)), sigma2


def factor_analysis(X, k, n_iter=500, tol=1e-8, return_history=False):
    """Maximum-likelihood factor analysis by EM (Rubin & Thayer 1982).

    E-step:  beta = L^T C^{-1} with C = L L^T + diag(psi);  E[z z^T] = I - beta L + beta S beta^T.
    M-step:  L <- S beta^T E[z z^T]^{-1};  psi <- diag(S - L beta S).
    Returns (L (genes, k), psi (genes,)) and optionally the log-likelihood after every iteration."""
    S = covariance(X)
    n, p = X.shape
    U, lam = pca_loadings(X, k)
    L = U * np.sqrt(np.maximum(lam[:k] - lam[k:].mean(), 1e-6))     # start from PPCA
    psi = np.maximum(np.diag(S) - np.sum(L ** 2, 1), 1e-3 * np.diag(S))
    hist = []
    prev = -np.inf
    for _ in range(n_iter):
        C = L @ L.T + np.diag(psi)
        beta = np.linalg.solve(C, L).T                              # k x p
        Ezz = np.eye(k) - beta @ L + beta @ S @ beta.T
        L = S @ beta.T @ np.linalg.inv(Ezz)
        psi = np.maximum(np.diag(S - L @ beta @ S), 1e-6)
        ll = gaussian_loglik(S, L @ L.T + np.diag(psi), n)
        hist.append(ll)
        if ll - prev < tol * abs(ll):
            break
        prev = ll
    return (L, psi, hist) if return_history else (L, psi)


def max_principal_angle(A, B):
    """Largest principal angle (degrees) between the column spans of A and B."""
    Qa, _ = np.linalg.qr(A)
    Qb, _ = np.linalg.qr(B)
    s = np.clip(np.linalg.svd(Qa.T @ Qb, compute_uv=False), -1.0, 1.0)
    return float(np.degrees(np.arccos(s.min())))


def make_fa_data(rng, n_cells=500, n_genes=40, k=3, n_noisy=6, noisy_var=20.0, isotropic=False):
    """x = L z + e. Loadings L ~ N(0, 1); noise variance 0.3 for most genes and noisy_var for n_noisy genes
    (or 1.0 for every gene if isotropic). Returns (X, L, psi)."""
    L = rng.standard_normal((n_genes, k))
    if isotropic:
        psi = np.ones(n_genes)
    else:
        psi = 0.3 * rng.lognormal(0.0, 0.3, n_genes)
        psi[rng.choice(n_genes, n_noisy, replace=False)] = noisy_var
    Z = rng.standard_normal((n_cells, k))
    X = Z @ L.T + rng.standard_normal((n_cells, n_genes)) * np.sqrt(psi)
    return X, L, psi


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, L, psi = make_fa_data(rng)
    out = {"item": "035-factor-analysis-vs-pca", "seed": seed,
           "data": "500 cells x 40 genes, 3 factors; noise variance ~0.3 for 34 genes and 20.0 for 6 noisy genes"}
    L_fa, psi_fa, hist = factor_analysis(X, 3, return_history=True)
    U_pca, lam = pca_loadings(X, 3)
    L_pp, s2 = ppca(X, 3)
    noisy = psi > 1.0
    out["em"] = {"iterations": len(hist), "loglik_first": _r(hist[0], 2), "loglik_last": _r(hist[-1], 2),
                 "largest_decrease_between_iterations": _r(max(0.0, -np.min(np.diff(hist))), 8)}
    out["noise_variance_recovery"] = {
        "fa_psi_mean_noisy_genes": _r(psi_fa[noisy].mean(), 3),
        "fa_psi_mean_other_genes": _r(psi_fa[~noisy].mean(), 3),
        "true_psi_mean_noisy_genes": _r(psi[noisy].mean(), 3),
        "true_psi_mean_other_genes": _r(psi[~noisy].mean(), 3),
        "ppca_single_sigma2": _r(s2, 3)}
    out["heteroscedastic_max_angle_to_true_loading_subspace_deg"] = {
        "factor_analysis": _r(max_principal_angle(L_fa, L), 2),
        "pca": _r(max_principal_angle(U_pca, L), 2),
        "ppca": _r(max_principal_angle(L_pp, L), 2)}
    out["pca_loading_weight_on_6_noisy_genes"] = _r(np.sum(U_pca[noisy] ** 2) / 3, 3)
    out["fa_loading_weight_on_6_noisy_genes"] = _r(np.sum(L_fa[noisy] ** 2) / np.sum(L_fa ** 2), 3)
    out["true_loading_weight_on_6_noisy_genes"] = _r(np.sum(L[noisy] ** 2) / np.sum(L ** 2), 3)

    # equal noise: all three agree
    Xi, Li, _ = make_fa_data(np.random.default_rng(seed + 1), isotropic=True)
    out["isotropic_max_angle_to_true_loading_subspace_deg"] = {
        "factor_analysis": _r(max_principal_angle(factor_analysis(Xi, 3)[0], Li), 2),
        "pca": _r(max_principal_angle(pca_loadings(Xi, 3)[0], Li), 2),
        "ppca": _r(max_principal_angle(ppca(Xi, 3)[0], Li), 2)}

    # rescale genes (a change of units, e.g. standardising each gene): FA is equivariant, PCA is not
    D = np.exp(np.random.default_rng(seed + 2).uniform(-1.5, 1.5, X.shape[1]))
    L_fa2, psi_fa2 = factor_analysis(X * D, 3)
    U_pca2, _ = pca_loadings(X * D, 3)
    out["after_rescaling_genes_by_factors_0.22_to_4.5"] = {
        "fa_angle_between_unscaled_back_fit_and_original_fit_deg": _r(max_principal_angle(L_fa2 / D[:, None], L_fa), 3),
        "fa_psi_relative_change_after_unscaling": float("%.3g" % np.max(np.abs(psi_fa2 / D ** 2 - psi_fa) / psi_fa)),
        "pca_angle_between_unscaled_back_fit_and_original_fit_deg": _r(max_principal_angle(U_pca2 / D[:, None], U_pca), 2)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
