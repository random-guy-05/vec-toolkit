#!/usr/bin/env python3
"""Methods Kit 123: finding cells that escaped a perturbation with a posterior classifier.

A cell can carry a guide and still not be perturbed (weak guide, silenced
vector, cell-cycle timing). Treating all guide-positive cells as perturbed
dilutes the effect. The approach here: (1) subtract from each cell the mean of
its nearest control cells in a cell-state space, which removes state
differences and leaves a perturbation signature; (2) project signatures on the
mean signature direction; (3) fit a mixture where one component is fixed to the
control projection distribution (escaped) and the other is free (responding);
(4) report each cell's posterior of responding.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def pca_scores(X, k):
    Xc = X - X.mean(0)
    U, S, _ = np.linalg.svd(Xc, full_matrices=False)
    return U[:, :k] * S[:k]


def control_neighbour_mean(X, Z, is_ctrl, k=20):
    """Mean expression of the k nearest control cells (in state space Z) for every
    cell. A control cell never uses itself."""
    Zc, Xc = Z[is_ctrl], X[is_ctrl]
    d = (Z ** 2).sum(1)[:, None] + (Zc ** 2).sum(1)[None, :] - 2 * Z @ Zc.T
    ci = np.nonzero(is_ctrl)[0]
    d[ci, np.arange(len(ci))] = np.inf
    idx = np.argpartition(d, k, axis=1)[:, :k]
    return Xc[idx].mean(1)


def normal_logpdf(x, mu, sd):
    return -0.5 * ((x - mu) / sd) ** 2 - math.log(sd) - 0.5 * math.log(2 * math.pi)


def classify_responders(X, Z, is_ctrl, is_guide, k=20, n_rounds=4, n_iter=300, min_sep=2.5):
    """min_sep: the responding component must sit at least this many control
    standard deviations from the control mean, otherwise nobody is called
    responding (a free component fitted to pure noise is not a perturbation).
    Returns posterior responder probability (NaN for control cells), estimated
    responder fraction among guide cells, and the projection score for all cells."""
    ps = X - control_neighbour_mean(X, Z, is_ctrl, k)
    w = is_guide.copy()
    resp = np.full(len(X), 0.0)
    pi = 0.5
    for _ in range(n_rounds):
        v = ps[w].mean(0) - ps[is_ctrl].mean(0)
        v = v / np.linalg.norm(v)
        s = ps @ v
        mu0, sd0 = s[is_ctrl].mean(), s[is_ctrl].std()
        sg = s[is_guide]
        mu1, sd1, pi = sg.mean() + sg.std(), sg.std(), 0.5
        for _ in range(n_iter):
            a = np.log(1 - pi) + normal_logpdf(sg, mu0, sd0)
            b = np.log(pi) + normal_logpdf(sg, mu1, sd1)
            r = 1.0 / (1.0 + np.exp(np.clip(a - b, -50, 50)))
            pi = float(np.clip(r.mean(), 1e-4, 1 - 1e-4))
            mu1 = float((r * sg).sum() / r.sum())
            sd1 = float(max(np.sqrt((r * (sg - mu1) ** 2).sum() / r.sum()), 0.2 * sd0))
        if (mu1 - mu0) / sd0 < min_sep:      # the "responding" component is just noise
            r, pi = np.zeros_like(r), 0.0
        resp[:] = 0.0
        resp[is_guide] = r
        w = is_guide & (resp > 0.5)
        if w.sum() < 5:
            break
    out = resp.copy()
    out[~is_guide] = np.nan
    return out, pi, s


def auc(score, label):
    order = np.argsort(score, kind="mergesort")
    ranks = np.empty(len(score))
    ranks[order] = np.arange(1, len(score) + 1)
    n1 = label.sum()
    n0 = len(label) - n1
    return float((ranks[label].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def simulate(rng, n_ctrl=700, n_guide=500, escape=0.3, P=40, effect=1.0, noise=0.8):
    """Two cell states differ in genes 0-19. A perturbation shifts genes 20-39
    in responding cells only."""
    n = n_ctrl + n_guide
    state = rng.integers(0, 2, n)
    X = rng.normal(0, noise, (n, P))
    X[:, :20] += np.where(state[:, None] == 1, 2.0, 0.0) * rng.uniform(0.5, 1.5, 20)
    is_guide = np.arange(n) >= n_ctrl
    responds = is_guide & (rng.random(n) > escape)
    delta = np.zeros(P)
    delta[20:] = effect * rng.choice([-1.0, 1.0], 20)
    X = X + responds[:, None] * delta
    return X, is_guide, responds, delta


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    X, is_guide, responds, delta = simulate(rng)
    Z = pca_scores(X[:, :20], 2)             # state space: the genes that define cell state
    ctrl = ~is_guide
    post, pi, s = classify_responders(X, Z, ctrl, is_guide)
    truth = responds[is_guide]
    p = post[is_guide]
    resp_hat = p > 0.5
    amp = lambda m: float(np.abs(X[m][:, 20:].mean(0) - X[ctrl][:, 20:].mean(0)).mean())
    return {"item": "123-escaped-cell-posterior", "seed": seed,
            "guide_cells": int(is_guide.sum()),
            "true_escape_fraction": _r(1 - truth.mean(), 3),
            "estimated_escape_fraction": _r(1 - pi, 3),
            "auc_posterior_vs_truth": _r(auc(p, truth), 4),
            "classification_accuracy": _r((resp_hat == truth).mean(), 4),
            "mean_response_amplitude_genes_20_39": {
                "true_effect": _r(np.abs(delta[20:]).mean(), 3),
                "all_guide_cells": _r(amp(is_guide), 3),
                "cells_classified_as_responding": _r(amp(is_guide & (np.nan_to_num(post) > 0.5)), 3)}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
