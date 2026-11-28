#!/usr/bin/env python3
"""Methods Kit 187: CORAL, aligning feature covariances across domains.

Two platforms (or two batches) often differ in how features co-vary: gene
scales differ and genes are mixed differently. CORAL (correlation alignment)
removes this with two matrix square roots: whiten the source features with
their own covariance, then re-colour them with the target covariance. It
needs no labels in either domain and has no parameters beyond a small
regulariser, so it is a good first adaptation step before a classifier is
trained on the source and applied to the target.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def _sym_power(C, p):
    w, V = np.linalg.eigh(C)
    return (V * np.maximum(w, 1e-12) ** p) @ V.T


def covariance(X):
    Xc = X - X.mean(0)
    return Xc.T @ Xc / (len(X) - 1)


def coral(Xs, Xt, reg=1.0, match_mean=True):
    """Map source features into the target domain's second-order statistics.

    Xs_aligned = (Xs - mean_s) Cs^(-1/2) Ct^(1/2) (+ mean_t), with
    Cs = cov(Xs) + reg I and Ct = cov(Xt) + reg I (the regularised form of
    Sun, Feng & Saenko). reg is in the units of feature variance: use a
    small value (e.g. 1e-3 times the mean variance) for clean data, larger
    when there are fewer cells than genes. match_mean=False leaves the
    source mean unchanged.
    """
    d = Xs.shape[1]
    Cs = covariance(Xs) + reg * np.eye(d)
    Ct = covariance(Xt) + reg * np.eye(d)
    A = _sym_power(Cs, -0.5) @ _sym_power(Ct, 0.5)
    out = (Xs - Xs.mean(0)) @ A
    return out + (Xt.mean(0) if match_mean else Xs.mean(0)), A


def cov_distance(Xa, Xb):
    """Squared Frobenius distance between the two covariance matrices
    divided by 4 d^2 (the CORAL loss)."""
    d = Xa.shape[1]
    return float(np.sum((covariance(Xa) - covariance(Xb)) ** 2) / (4 * d * d))


def lda_fit(X, y, K, ridge=1e-3):
    mu = np.array([X[y == k].mean(0) for k in range(K)])
    R = X - mu[y]
    S = R.T @ R / (len(X) - K) + ridge * np.eye(X.shape[1])
    return mu, np.linalg.inv(S)


def lda_predict(X, model):
    mu, Si = model
    return (X @ Si @ mu.T - 0.5 * np.einsum("kd,de,ke->k", mu, Si, mu)).argmax(1)


def make_domains(rng, n=600, d=10, K=3, strength=1.0):
    """Same cell types in both domains; the target sees them through a
    gene-mixing matrix (a platform effect) that changes feature covariance."""
    mu = rng.normal(0, 0.8, (K, d))
    def draw(M):
        y = rng.integers(0, K, n)
        return (mu[y] + rng.normal(size=(n, d))) @ M, y
    U, _ = np.linalg.qr(rng.normal(size=(d, d)))
    sv = np.exp(rng.uniform(-strength, strength, d))               # stretch some directions, squeeze others
    Mt = (U * sv) @ U.T                                            # symmetric positive definite mixing
    return draw(np.eye(d)), draw(Mt)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    (Xs, ys), (Xt, yt) = make_domains(rng, n=800, d=12, K=3, strength=1.5)
    Xa, A = coral(Xs, Xt, reg=1e-3)
    K = 3
    acc = lambda Xtr, Xte: float(np.mean(lda_predict(Xte, lda_fit(Xtr, ys, K)) == yt))
    oracle = float(np.mean(lda_predict(Xt, lda_fit(Xt, yt, K)) == yt))
    Xa_nomean, _ = coral(Xs, Xt, reg=1e-3, match_mean=False)
    same, _ = coral(Xs, Xs[::-1].copy(), reg=1e-3)
    return {"item": "187-coral-feature-covariance-alignment", "seed": seed,
            "covariance_distance_before": _r(cov_distance(Xs, Xt), 5),
            "covariance_distance_after": _r(cov_distance(Xa, Xt), 8),
            "mean_difference_before": _r(np.linalg.norm(Xs.mean(0) - Xt.mean(0))),
            "mean_difference_after_covariance_only": _r(np.linalg.norm(Xa_nomean.mean(0) - Xt.mean(0))),
            "target_accuracy_source_classifier_no_adaptation": _r(acc(Xs, Xt)),
            "target_accuracy_source_classifier_after_coral": _r(acc(Xa, Xt)),
            "target_accuracy_classifier_trained_on_target_labels": _r(oracle),
            "identical_domains_max_change": _r(np.max(np.abs(same - Xs)), 6)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
