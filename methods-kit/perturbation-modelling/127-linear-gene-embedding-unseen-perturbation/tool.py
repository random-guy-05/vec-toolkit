#!/usr/bin/env python3
"""Methods Kit 127: linear models on gene embeddings for unseen perturbations.

To predict the effect of a perturbation that was never measured, a low-rank
linear model is a strong, simple baseline. The effect matrix E (genes x
perturbations) is approximated as

    E ~ b + G W F^T,

where G (genes x k) is a gene embedding (here the leading left singular
vectors of the training effects), F (perturbations x d) holds side features
of each perturbation (prior-knowledge embeddings, or the embedding of the
perturbed gene), and W (k x d) is fitted by ridge regression. Unseen
perturbations are predicted from their F rows alone.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def fit(E_train, F_train, k, ridge=1e-3):
    """E_train (genes, n_train), F_train (n_train, d). Returns a model dict."""
    b = E_train.mean(1, keepdims=True)
    U, S, Vt = np.linalg.svd(E_train - b, full_matrices=False)
    G = U[:, :k]
    T = (G.T @ (E_train - b)).T                      # (n_train, k): training perturbations in gene-embedding coordinates
    fm = F_train.mean(0, keepdims=True)              # features are centred so the mean effect b is the intercept
    Fc = F_train - fm
    d = F_train.shape[1]
    Wt = np.linalg.solve(Fc.T @ Fc + ridge * np.eye(d), Fc.T @ T)   # (d, k)
    return {"b": b, "G": G, "W": Wt.T, "f_mean": fm}


def predict(model, F_new):
    return model["b"] + model["G"] @ model["W"] @ (F_new - model["f_mean"]).T


def mean_baseline(E_train, n_new):
    return np.repeat(E_train.mean(1, keepdims=True), n_new, axis=1)


def rel_error(pred, truth, ref):
    """Squared error relative to a reference prediction's squared error."""
    return float(((pred - truth) ** 2).sum() / ((ref - truth) ** 2).sum())


def simulate(rng, genes=100, n=120, rank=5, d=8, noise=0.3, feature_noise=0.3):
    A = rng.normal(0, 1, (genes, rank))
    Z = rng.normal(0, 1, (n, rank))
    E = A @ Z.T + rng.normal(0, noise, (genes, n))
    R = rng.normal(0, 1, (rank, d))
    F = Z @ R + rng.normal(0, feature_noise, (n, d))
    return E, F, Z


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    rows = []
    for fn in (0.0, 0.3, 1.0, 3.0, 100.0):
        errs, base_err = [], []
        for _ in range(10):
            E, F, _ = simulate(rng, feature_noise=fn)
            tr, te = np.arange(90), np.arange(90, 120)
            m = fit(E[:, tr], F[tr], k=5, ridge=1.0)
            P = predict(m, F[te])
            errs.append(rel_error(P, E[:, te], mean_baseline(E[:, tr], len(te))))
        rows.append({"feature_noise_sd": fn, "squared_error_over_pooled_mean_baseline": _r(np.mean(errs), 3)})
    return {"item": "127-linear-gene-embedding-unseen-perturbation", "seed": seed,
            "setting": "100 genes, 90 training and 30 unseen perturbations, rank 5, 8 features, 10 repeats each",
            "results": rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
