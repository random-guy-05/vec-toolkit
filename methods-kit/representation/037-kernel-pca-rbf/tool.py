#!/usr/bin/env python3
"""Methods Kit 037: kernel PCA with an RBF kernel.

Kernel PCA runs PCA in a feature space defined implicitly by a kernel
k(x, y) = <phi(x), phi(y)>. Only the n x n kernel matrix is needed: centre it
in feature space (K_c = H K H), take its top eigenvectors, and scale them to
get the component scores. With the Gaussian (RBF) kernel the components can
follow curved or nested structure that linear PCA flattens.

This item implements kernel PCA for linear, polynomial and RBF kernels,
projects new cells (out of sample) with the correctly centred test kernel,
and checks the method against two references: ordinary PCA (linear kernel)
and PCA on the explicit feature map of a degree-2 polynomial kernel. It then
shows the effect of the RBF bandwidth on a population nested inside a shell
of another population.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import itertools
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def sq_dists(A, B):
    return np.maximum((A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2 * A @ B.T, 0.0)


def kernel(A, B, kind="rbf", gamma=1.0, degree=2, coef0=1.0):
    """k(a, b): 'linear' a.b, 'poly' (a.b + coef0)^degree, 'rbf' exp(-gamma |a - b|^2)."""
    if kind == "linear":
        return A @ B.T
    if kind == "poly":
        return (A @ B.T + coef0) ** degree
    if kind == "rbf":
        return np.exp(-gamma * sq_dists(A, B))
    raise ValueError(kind)


def median_gamma(X):
    """Median heuristic: gamma = 1 / median of squared pairwise distances."""
    d2 = sq_dists(X, X)
    return 1.0 / float(np.median(d2[np.triu_indices(len(X), 1)]))


def centre_kernel(K):
    """K_c = H K H with H = I - 11^T / n: the Gram matrix of the feature vectors after subtracting their mean."""
    rm = K.mean(0)
    return K - rm[None, :] - rm[:, None] + K.mean()


class KernelPCA:
    """Kernel PCA. fit(X) stores the training data and eigenpairs; transform(Xnew) projects new cells.

    Scores of training cell i on component j are sqrt(lambda_j) * alpha_ij, where alpha_j is the unit
    eigenvector of K_c with eigenvalue lambda_j. explained_variance_ = lambda / n (variance in feature space).
    """

    def __init__(self, n_components=2, kind="rbf", gamma=None, degree=2, coef0=1.0):
        self.k, self.kind, self.gamma, self.degree, self.coef0 = n_components, kind, gamma, degree, coef0

    def _kern(self, A, B):
        return kernel(A, B, self.kind, self.gamma_, self.degree, self.coef0)

    def fit(self, X):
        self.X_ = np.asarray(X, float)
        self.gamma_ = median_gamma(self.X_) if (self.kind == "rbf" and self.gamma is None) else self.gamma
        K = self._kern(self.X_, self.X_)
        self.K_col_mean_ = K.mean(0)
        self.K_mean_ = K.mean()
        w, V = np.linalg.eigh(centre_kernel(K))
        order = np.argsort(w)[::-1]
        w, V = np.clip(w[order], 0, None), V[:, order]
        V = V * np.where(V[np.abs(V).argmax(0), np.arange(len(w))] < 0, -1.0, 1.0)   # fix signs
        self.eigenvalues_ = w
        self.alphas_ = V[:, :self.k]
        self.explained_variance_ = w[:self.k] / len(X)
        self.scores_ = V[:, :self.k] * np.sqrt(w[:self.k])
        return self

    def transform(self, Xnew):
        """Project new cells: centre their kernel row against the training feature mean, then
        score_j = sum_i Kc(x, x_i) alpha_ij / sqrt(lambda_j)."""
        Kn = self._kern(np.asarray(Xnew, float), self.X_)
        Kc = Kn - Kn.mean(1, keepdims=True) - self.K_col_mean_[None, :] + self.K_mean_
        return Kc @ self.alphas_ / np.sqrt(self.eigenvalues_[:self.k])


def pca_scores(X, k):
    Xc = X - X.mean(0)
    U, s, Vt = np.linalg.svd(Xc, full_matrices=False)
    return U[:, :k] * s[:k]


def poly2_features(X, coef0=1.0):
    """Explicit feature map with phi(a).phi(b) = (a.b + coef0)^2."""
    d = X.shape[1]
    cols = [np.full(len(X), coef0)]
    cols += [np.sqrt(2 * coef0) * X[:, i] for i in range(d)]
    cols += [X[:, i] ** 2 for i in range(d)]
    cols += [np.sqrt(2.0) * X[:, i] * X[:, j] for i, j in itertools.combinations(range(d), 2)]
    return np.column_stack(cols)


def abs_corr_matrix(A, B):
    """|corr| between matching columns of A and B (sign of an eigenvector is arbitrary)."""
    return np.array([abs(np.corrcoef(A[:, j], B[:, j])[0, 1]) for j in range(A.shape[1])])


def make_nested_populations(rng, n_core=150, n_shell=150, d=6, shell_radius=4.0, noise=0.3):
    """A compact population at the centre and a second population on a shell around it, in the first three
    of d expression dimensions (the rest is noise). Both have the same mean, so linear PCA cannot separate them."""
    core = rng.standard_normal((n_core, 3)) * 0.8
    u = rng.standard_normal((n_shell, 3))
    shell = shell_radius * u / np.linalg.norm(u, axis=1, keepdims=True) + noise * rng.standard_normal((n_shell, 3))
    X = np.zeros((n_core + n_shell, d))
    X[:, :3] = np.vstack([core, shell])
    X[:, 3:] = noise * rng.standard_normal((n_core + n_shell, d - 3))
    lab = np.r_[np.zeros(n_core, int), np.ones(n_shell, int)]
    return X, lab


def fit_threshold(s, lab):
    """Best single threshold on a 1D score for two classes 0/1. Returns (threshold, class_above, accuracy);
    the threshold is placed midway between the two neighbouring sorted scores."""
    order = np.argsort(s)
    ss, y = s[order], lab[order]
    n1 = y.sum()
    left1 = np.r_[0, np.cumsum(y)]                   # class-1 count among the m lowest scores
    m = np.arange(len(y) + 1)
    acc_above1 = (m - left1 + (n1 - left1)) / len(y)  # predict class 1 above the cut
    acc = np.maximum(acc_above1, 1 - acc_above1)
    j = int(np.argmax(acc))
    edges = np.r_[ss[0] - 1.0, 0.5 * (ss[1:] + ss[:-1]), ss[-1] + 1.0]
    return float(edges[j]), int(acc_above1[j] >= 0.5), float(acc[j])


def best_threshold_accuracy(s, lab):
    """Best two-class accuracy of a single threshold on a 1D score (either orientation)."""
    return fit_threshold(s, lab)[2]


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    out = {"item": "037-kernel-pca-rbf", "seed": seed}

    # reference 1: linear kernel = PCA
    Xl = rng.standard_normal((80, 5)) @ rng.standard_normal((5, 5))
    kp = KernelPCA(3, "linear").fit(Xl)
    # reference 2: explicit feature map of the degree-2 polynomial kernel
    Xp = rng.standard_normal((80, 4))
    kpp = KernelPCA(3, "poly", degree=2, coef0=1.0).fit(Xp)
    Fp = poly2_features(Xp)
    out["checks"] = {
        "linear_kernel_vs_pca_min_abs_corr_top3": _r(abs_corr_matrix(kp.scores_, pca_scores(Xl, 3)).min(), 10),
        "poly2_kernel_vs_explicit_feature_pca_min_abs_corr_top3": _r(abs_corr_matrix(kpp.scores_, pca_scores(Fp, 3)).min(), 10),
        "poly2_eigenvalues_vs_explicit_max_rel_error": float("%.2g" % np.max(np.abs(
            kpp.eigenvalues_[:3] - np.linalg.svd(Fp - Fp.mean(0), compute_uv=False)[:3] ** 2)
            / kpp.eigenvalues_[:3])),
        "out_of_sample_transform_of_training_cells_max_abs_error": float("%.2g" % np.abs(
            kpp.transform(Xp) - kpp.scores_).max())}

    # nested populations
    X, lab = make_nested_populations(rng)
    g0 = median_gamma(X)
    lin = pca_scores(X, 2)
    nested = {"n_cells": len(X), "median_heuristic_gamma": _r(g0, 4),
              "linear_pca_pc1_threshold_accuracy": _r(best_threshold_accuracy(lin[:, 0], lab), 3),
              "linear_pca_pc2_threshold_accuracy": _r(best_threshold_accuracy(lin[:, 1], lab), 3)}
    by_g = {}
    for mult in (0.01, 0.1, 1.0, 10.0, 100.0):
        m = KernelPCA(5, "rbf", gamma=g0 * mult).fit(X)
        ev = m.eigenvalues_
        by_g["gamma_x%g" % mult] = {
            "kpc1_threshold_accuracy": _r(best_threshold_accuracy(m.scores_[:, 0], lab), 3),
            "best_of_top5_threshold_accuracy": _r(max(best_threshold_accuracy(m.scores_[:, j], lab) for j in range(5)), 3),
            "top5_share_of_feature_space_variance": _r(ev[:5].sum() / ev.sum(), 3)}
    nested["rbf_by_gamma_multiple_of_median"] = by_g

    # out-of-sample: fit on half (gamma = 10 x median heuristic), project the other half
    idx = rng.permutation(len(X))
    tr, te = idx[: len(X) // 2], idx[len(X) // 2:]
    m = KernelPCA(1, "rbf", gamma=10 * g0).fit(X[tr])
    s_tr, s_te = m.scores_[:, 0], m.transform(X[te])[:, 0]
    s_tr_oos = m.transform(X[tr])[:, 0]
    t, above, _ = fit_threshold(s_tr, lab[tr])
    nested["gamma_x10_out_of_sample"] = {
        "transform_of_training_cells_equals_fit_scores": bool(np.allclose(s_tr_oos, s_tr)),
        "held_out_best_threshold_accuracy": _r(best_threshold_accuracy(s_te, lab[te]), 3),
        "held_out_accuracy_with_threshold_from_training": _r(np.mean(np.where(s_te > t, above, 1 - above) == lab[te]), 3),
        "shell_cells_median_score_training": _r(np.median(s_tr[lab[tr] == 1]), 4),
        "shell_cells_median_score_held_out": _r(np.median(s_te[lab[te] == 1]), 4)}
    out["nested_populations"] = nested
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
