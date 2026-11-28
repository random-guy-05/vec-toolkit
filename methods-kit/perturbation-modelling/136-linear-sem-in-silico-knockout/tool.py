#!/usr/bin/env python3
"""Methods Kit 136: in-silico knockouts by propagating through a linear structural equation model.

A linear structural equation model (SEM) writes each gene as a weighted sum of
its regulators plus independent noise:

    x = B x + e,     B[i, j] = effect of gene j on gene i,   E[e] = c.

Observational means are E[x] = (I - B)^{-1} c. A knockout of gene k is the
intervention do(x_k = v): cut the arrows into k (zero row k of B) and fix its
value. The new means are (I - B_k)^{-1} c_k with c_k[k] = v, so the change
propagates along every directed path out of k, weighted by the product of the
edge weights; (I - B)^{-1} = I + B + B^2 + ... sums those paths.

With a known graph, B is estimated by regressing each gene on its parents.
The demo compares the SEM prediction with a correlational baseline (regress
each gene on the knocked-out gene alone), which is wrong for genes that share
an upstream regulator with k but are not downstream of it.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np

# invented gene names
GENES = ["Qhub1", "Kzx2", "Mvq3", "Pqx4", "Sjr5", "Tvz6", "Vxq7", "Wzl8", "Yqp9", "Zxn10", "Bqj11", "Cvf12"]


def _r(x, d=3):
    return float(round(float(x), d))


def total_effects(B):
    """(I - B)^{-1}: entry [i, k] is the summed path weight from k to i (needs spectral radius < 1)."""
    rho = max(abs(np.linalg.eigvals(B)))
    if rho >= 1:
        raise ValueError(f"spectral radius {rho:.3f} >= 1: no stable steady state")
    return np.linalg.inv(np.eye(len(B)) - B)


def observational_mean(B, c):
    return total_effects(B) @ c


def knockout_mean(B, c, k, value=0.0):
    """Mean expression under do(x_k = value): zero row k of B and set gene k's intercept to value."""
    Bk = B.copy()
    Bk[k] = 0.0
    ck = c.copy()
    ck[k] = value
    return total_effects(Bk) @ ck


def simulate(B, c, noise_sd, n, rng, knockout=None, value=0.0):
    """Draw n cells from the SEM; with knockout=k, gene k is clamped to `value`."""
    G = len(B)
    E = c + rng.normal(0, 1, (n, G)) * noise_sd
    Bk = B.copy()
    if knockout is not None:
        Bk[knockout] = 0.0
        E[:, knockout] = value
    return np.linalg.solve(np.eye(G) - Bk, E.T).T


def fit_sem(X, parents):
    """Estimate B and intercepts c by least squares of each gene on its parents.
    parents: list of index lists, one per gene. Returns (B_hat, c_hat)."""
    n, G = X.shape
    B, c = np.zeros((G, G)), np.zeros(G)
    for i in range(G):
        P = list(parents[i])
        A = np.column_stack([np.ones(n)] + [X[:, j] for j in P])
        coef = np.linalg.lstsq(A, X[:, i], rcond=None)[0]
        c[i] = coef[0]
        B[i, P] = coef[1:]
    return B, c


def marginal_regression_change(X, k, value=0.0):
    """Correlational baseline: predicted change of every gene = slope of gene on x_k times the change in x_k."""
    xk = X[:, k] - X[:, k].mean()
    slope = (X - X.mean(0)).T @ xk / (xk @ xk)
    return slope * (value - X[:, k].mean())


def random_dag(rng, G=12):
    """A planted DAG in topological order. Gene 0 is a hub; gene 1 (the knockout target) sits below it.
    Genes 2, 4, 6 are children of gene 1 (and may also hear the hub), genes 3, 5, 8 are children of the
    hub only (siblings of gene 1, not downstream of it), and the rest get 1-2 random earlier parents."""
    B = np.zeros((G, G))
    B[1, 0] = 0.8

    def w():
        return rng.choice([-1, 1]) * rng.uniform(0.4, 0.9)
    for i in (2, 4, 6):
        B[i, 1] = w()
        if rng.random() < 0.5:
            B[i, 0] = w()
    for i in (3, 5, 8):
        B[i, 0] = rng.uniform(0.5, 0.9)
    for i in range(7, G):
        if i == 8:
            continue
        for j in rng.choice(i, size=int(rng.integers(1, 3)), replace=False):
            B[i, j] = w()
    return B


def descendants(B, k):
    """Boolean mask of genes reachable from k by a directed path (k itself excluded)."""
    A = (B != 0).astype(float)
    reach = np.linalg.matrix_power(np.eye(len(B)) + A, len(B))[:, k] > 0
    reach[k] = False
    return reach


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    G, k = 12, 1
    B = random_dag(rng, G)
    c = np.full(G, 2.0)
    noise = np.full(G, 0.5)
    parents = [list(np.nonzero(B[i])[0]) for i in range(G)]
    X = simulate(B, c, noise, 3000, rng)
    X_ko = simulate(B, c, noise, 3000, rng, knockout=k, value=0.0)
    true_change = knockout_mean(B, c, k) - observational_mean(B, c)
    measured_change = X_ko.mean(0) - X.mean(0)
    B_hat, c_hat = fit_sem(X, parents)
    sem_change = knockout_mean(B_hat, c_hat, k) - observational_mean(B_hat, c_hat)
    corr_change = marginal_regression_change(X, k)
    desc = descendants(B, k)
    others = ~desc
    others[k] = False

    def mae(pred, mask):
        return _r(np.mean(np.abs(pred[mask] - true_change[mask])))

    sib = others.copy()
    sib[0] = False  # show a sibling of the knocked-out gene, not the hub itself
    worst = int(np.argmax(np.abs(corr_change - true_change) * sib))
    return {"item": "136-linear-sem-in-silico-knockout", "seed": seed,
            "setting": {"genes": G, "knocked_out": GENES[k], "edges": int((B != 0).sum()),
                        "descendants_of_knockout": int(desc.sum()), "cells_observational": 3000},
            "max_abs_error_B_hat": _r(np.max(np.abs(B_hat - B))),
            "mean_abs_error_vs_true_change": {
                "descendants": {"sem": mae(sem_change, desc), "marginal_regression": mae(corr_change, desc),
                                "measured_knockout_cells": mae(measured_change, desc)},
                "non_descendants": {"sem": mae(sem_change, others), "marginal_regression": mae(corr_change, others),
                                    "measured_knockout_cells": mae(measured_change, others)}},
            "example_non_descendant": {"gene": GENES[worst], "true_change": _r(true_change[worst]),
                                       "sem": _r(sem_change[worst]), "marginal_regression": _r(corr_change[worst])}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
