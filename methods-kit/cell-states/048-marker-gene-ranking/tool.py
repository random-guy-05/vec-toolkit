#!/usr/bin/env python3
"""Methods Kit 048: ranking marker genes by AUROC, t-statistic, log fold change and specificity.

"Which genes mark this cluster?" has no single answer: each score listens to something
different. AUROC (the Mann-Whitney statistic) asks how often a cell in the group
out-expresses a cell outside it and ignores the scale; the Welch t-statistic divides the
mean difference by its noise and is pulled by outliers; log fold change ranks by effect size
and rewards noisy low-count genes; a detection-based specificity score asks whether the gene
is on in this group and off elsewhere. This item implements the four on a count matrix with
five planted kinds of genes and reports where each kind lands in each ranking.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def rankdata(x):
    """Average ranks (1-based) with ties sharing the mean rank."""
    _, inv, cnt = np.unique(x, return_inverse=True, return_counts=True)
    ends = np.cumsum(cnt)
    return ((ends - cnt + 1 + ends) / 2.0)[inv]


def auroc(X, mask):
    """Per-gene probability that a random in-group cell exceeds a random out-group cell
    (ties count 1/2). X: cells x genes, mask: boolean in-group. Equals the Mann-Whitney U / (n1 n0)."""
    n1, n0 = int(mask.sum()), int((~mask).sum())
    out = np.empty(X.shape[1])
    for g in range(X.shape[1]):
        R = rankdata(X[:, g])[mask].sum()
        out[g] = (R - n1 * (n1 + 1) / 2.0) / (n1 * n0)
    return out


def welch_t(X, mask):
    a, b = X[mask], X[~mask]
    se = np.sqrt(a.var(0, ddof=1) / len(a) + b.var(0, ddof=1) / len(b))
    return (a.mean(0) - b.mean(0)) / np.maximum(se, 1e-12)


def log2_fold_change(N, mask, pseudo=0.1):
    """log2((mean_in + pseudo) / (mean_out + pseudo)) on depth-normalised counts N."""
    return np.log2((N[mask].mean(0) + pseudo) / (N[~mask].mean(0) + pseudo))


def detection_specificity(C, mask):
    """pct_in * (1 - pct_out): high only if the gene is detected in most of the group and rarely outside it."""
    det = C > 0
    return det[mask].mean(0) * (1.0 - det[~mask].mean(0))


def simulate_counts(rng, n_per=(100, 150, 150), n_each=8, n_bg=260):
    """Poisson counts for 3 cell types; the target is type 0. Gene classes (in column order):
      clean   - 6 counts in every target cell, 0.3 elsewhere
      sparse  - 12 counts in a random 40% of target cells, 0.3 elsewhere
      shared  - 4 in the target, 2.5 in type 1, 0.3 in type 2
      broad   - highly expressed everywhere (40), 1.4x higher in the target
      burst   - 1 everywhere, plus rare bursts (150) in 4% of target cells only
      background - constant random level, no difference
    Returns (counts, depth-normalised counts, labels, gene class names)."""
    labels = np.repeat(np.arange(3), n_per)
    n = len(labels)
    tgt = labels == 0
    sf = rng.lognormal(0, 0.25, n)
    cols, kinds = [], []
    base = 0.3
    for _ in range(n_each):
        cols.append(np.where(tgt, 6.0, base)); kinds.append("clean")
    for _ in range(n_each):
        cols.append(np.where(tgt & (rng.random(n) < 0.4), 12.0, base)); kinds.append("sparse")
    for _ in range(n_each):
        cols.append(np.where(tgt, 4.0, np.where(labels == 1, 2.5, base))); kinds.append("shared")
    for _ in range(n_each):
        cols.append(np.where(tgt, 56.0, 40.0)); kinds.append("broad")
    for _ in range(n_each):
        cols.append(np.where(tgt & (rng.random(n) < 0.04), 150.0, 1.0)); kinds.append("burst")
    for _ in range(n_bg):
        cols.append(np.full(n, rng.lognormal(-0.5, 1.0))); kinds.append("background")
    MU = np.array(cols).T * sf[:, None]
    C = rng.poisson(MU)
    N = C / sf[:, None]
    return C, N, labels, np.array(kinds)


GENE_CLASSES = ("clean", "sparse", "shared", "broad", "burst", "background")


def all_scores(C, N, mask):
    """The four marker scores for one group. Ranking statistics use log1p of normalised counts."""
    L = np.log1p(N)
    return {"AUROC": auroc(L, mask), "Welch_t": welch_t(L, mask),
            "log2FC": log2_fold_change(N, mask), "detection_specificity": detection_specificity(C, mask)}


def ranks_desc(s):
    """Rank 1 = highest score (ties broken by column order)."""
    r = np.empty(len(s))
    r[np.argsort(-s, kind="stable")] = np.arange(1, len(s) + 1)
    return r


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    C, N, labels, kinds = simulate_counts(rng)
    mask = labels == 0
    out = {}
    for name, s in all_scores(C, N, mask).items():
        rank = ranks_desc(s)
        out[name] = {k: _r(rank[kinds == k].mean(), 1) for k in GENE_CLASSES}
    return {"item": "048-marker-gene-ranking", "seed": seed, "cells": int(len(labels)),
            "target_cells": int(mask.sum()), "genes": int(C.shape[1]),
            "mean_rank_by_gene_class": out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
