#!/usr/bin/env python3
"""Methods Kit 183: label shift, re-estimating class priors with EM.

A new dataset may contain the same cell types with the same expression
profiles but in different proportions (a different dissection, stage or
tissue region). A classifier trained at the old proportions then makes
biased posteriors. If its posteriors are calibrated, the new proportions can
be estimated from unlabeled cells with an EM loop, and the posteriors
re-adjusted. A moment-based estimator (confusion-matrix inversion) is
included as a cross-check.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def em_priors(P, source_prior, iters=1000, tol=1e-10):
    """EM for new class priors.

    P: (n, K) posteriors p_s(y|x) from a classifier trained under source_prior.
    Loop: adjust posteriors to the current prior q, then set q to their mean.
    Returns dict(prior, posterior, loglik history, n_iter).
    """
    P = np.asarray(P, float)
    ps = np.asarray(source_prior, float)
    q = ps.copy()
    hist = []
    for it in range(1, iters + 1):
        A = P * (q / ps)
        z = A.sum(1, keepdims=True)
        hist.append(float(np.sum(np.log(z))))
        post = A / z
        q_new = post.mean(0)
        done = np.max(np.abs(q_new - q)) < tol
        q = q_new
        if done:
            break
    A = P * (q / ps)
    return {"prior": q, "posterior": A / A.sum(1, keepdims=True), "loglik": np.array(hist), "n_iter": it}


def bbse_priors(P_val, y_val, P_new, K):
    """Black-box shift estimation (Lipton et al., 2018): solve C q = mu, where
    C[i, j] = P(predict i | true j) from labelled validation cells and mu is
    the distribution of predictions on the new cells. Least squares, clipped
    to the simplex."""
    pred_val = P_val.argmax(1)
    C = np.zeros((K, K))
    for j in range(K):
        m = y_val == j
        C[:, j] = np.bincount(pred_val[m], minlength=K) / max(m.sum(), 1)
    mu = np.bincount(P_new.argmax(1), minlength=K) / len(P_new)
    q = np.linalg.lstsq(C, mu, rcond=None)[0]
    q = np.clip(q, 0, None)
    return q / q.sum()


def lda_fit(X, y, K):
    mu = np.array([X[y == k].mean(0) for k in range(K)])
    R = X - mu[y]
    S = R.T @ R / (len(X) - K) + 1e-6 * np.eye(X.shape[1])
    prior = np.bincount(y, minlength=K) / len(y)
    return mu, np.linalg.inv(S), prior


def lda_proba(X, model):
    mu, Si, prior = model
    lg = X @ Si @ mu.T - 0.5 * np.einsum("kd,de,ke->k", mu, Si, mu) + np.log(prior)
    lg -= lg.max(1, keepdims=True)
    p = np.exp(lg)
    return p / p.sum(1, keepdims=True)


def sample(rng, n, prior, mu, noise=1.0):
    y = rng.choice(len(prior), size=n, p=prior)
    return mu[y] + rng.normal(0, noise, (n, mu.shape[1])), y


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    mu = np.array([[0, 0], [2.0, 0], [0, 2.0], [2.0, 2.0]])
    K = 4
    p_src = np.array([0.25, 0.25, 0.25, 0.25])
    p_new = np.array([0.55, 0.25, 0.15, 0.05])
    Xtr, ytr = sample(rng, 4000, p_src, mu)
    Xva, yva = sample(rng, 4000, p_src, mu)
    Xn, yn = sample(rng, 4000, p_new, mu)
    model = lda_fit(Xtr, ytr, K)
    Pn = lda_proba(Xn, model)
    res = em_priors(Pn, model[2])
    acc = lambda P: float(np.mean(P.argmax(1) == yn))
    q_bbse = bbse_priors(lda_proba(Xva, model), yva, Pn, K)
    naive = np.bincount(Pn.argmax(1), minlength=K) / len(Pn)
    ll = res["loglik"]
    return {"item": "183-label-shift-em-priors", "seed": seed,
            "source_prior": p_src.tolist(), "true_new_prior": p_new.tolist(),
            "estimated_prior_em": [_r(v) for v in res["prior"]],
            "estimated_prior_bbse": [_r(v) for v in q_bbse],
            "naive_predicted_fractions": [_r(v) for v in naive],
            "max_abs_error_em": _r(np.max(np.abs(res["prior"] - p_new))),
            "max_abs_error_naive": _r(np.max(np.abs(naive - p_new))),
            "em_iterations": int(res["n_iter"]),
            "loglik_monotone": bool(np.all(np.diff(ll) >= -1e-9)),
            "accuracy_source_posteriors": _r(acc(Pn)),
            "accuracy_after_prior_adjustment": _r(acc(res["posterior"]))}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
