#!/usr/bin/env python3
"""Methods Kit 052: correlation-to-reference annotation with fine-tuning rounds.

SingleR (Aran et al., Nature Immunology 2019) labels a cell by the reference cell type whose
expression profile it correlates with best (Spearman, on genes that distinguish the
reference types). When two types are close relatives their scores are nearly tied and
the genes chosen for the whole reference are dominated by the large differences between
families. Fine-tuning fixes this: keep the types within `delta` of the top score, re-pick
the genes that separate only those types, re-score, and repeat. This item implements that
loop in NumPy on references made of families of three sibling types.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def rankdata(x):
    """Average ranks (1-based), ties share the mean rank."""
    _, inv, cnt = np.unique(x, return_inverse=True, return_counts=True)
    ends = np.cumsum(cnt)
    return ((ends - cnt + 1 + ends) / 2.0)[inv]


def spearman_scores(Q, R):
    """Spearman correlation of every row of Q (cells x genes) with every row of R (types x genes)."""
    rq = np.apply_along_axis(rankdata, 1, Q)
    rr = np.apply_along_axis(rankdata, 1, R)
    rq = (rq - rq.mean(1, keepdims=True)) / np.maximum(rq.std(1, keepdims=True), 1e-12)
    rr = (rr - rr.mean(1, keepdims=True)) / np.maximum(rr.std(1, keepdims=True), 1e-12)
    return rq @ rr.T / Q.shape[1]


def select_genes(R, type_idx, n_top=10):
    """Union over ordered pairs (a, b) of the n_top genes with the largest R[a] - R[b]."""
    genes = set()
    for a in type_idx:
        for b in type_idx:
            if a != b:
                genes.update(np.argsort(-(R[a] - R[b]), kind="stable")[:n_top].tolist())
    return np.array(sorted(genes))


def annotate(Q, R, n_top=10, delta=0.05, max_rounds=10):
    """Returns (labels, number of fine-tuning rounds used per cell, labels from the first round only)."""
    n_types = len(R)
    all_types = list(range(n_types))
    g0 = select_genes(R, all_types, n_top)
    S0 = spearman_scores(Q[:, g0], R[:, g0])
    first = S0.argmax(1)
    labels = first.copy()
    rounds = np.zeros(len(Q), int)
    cache = {}
    for c in range(len(Q)):
        S = S0[c]
        keep = [t for t in all_types if S[t] >= S.max() - delta]
        for r in range(max_rounds):
            if len(keep) == 1:
                break
            key = tuple(keep)
            if key not in cache:
                cache[key] = select_genes(R, keep, n_top)
            g = cache[key]
            s = spearman_scores(Q[c:c + 1, g], R[keep][:, g])[0]
            new = [t for t, v in zip(keep, s) if v >= s.max() - delta]
            rounds[c] = r + 1
            labels[c] = keep[int(s.argmax())]
            if len(new) == len(keep):
                break
            keep = new
        if len(keep) == 1:
            labels[c] = keep[0]
    return labels, rounds, first


def make_reference_and_query(rng, n_families=6, n_genes=600, n_ref=20, n_query=20, noise=1.0,
                             fam_genes=40, fam_shift=3.0, type_genes=6, type_shift=1.5):
    """`n_families` families of 3 sibling types. Family genes shift all siblings together;
    a few type genes separate siblings. The reference profile of a type is the median of
    `n_ref` noisy reference cells. Returns (reference profiles R, query cells Q, query labels)."""
    T = 3 * n_families
    base = rng.normal(5, 2, n_genes)
    mean = np.tile(base, (T, 1))
    perm = rng.permutation(n_genes)
    for f in range(n_families):
        mean[3 * f:3 * f + 3, perm[f * fam_genes:(f + 1) * fam_genes]] += fam_shift
    off = n_families * fam_genes
    for t in range(T):
        mean[t, perm[off + t * type_genes:off + (t + 1) * type_genes]] += type_shift
    refcells = mean[np.repeat(np.arange(T), n_ref)] + rng.normal(0, noise, (T * n_ref, n_genes))
    R = np.stack([np.median(refcells[i * n_ref:(i + 1) * n_ref], 0) for i in range(T)])
    yq = np.repeat(np.arange(T), n_query)
    Q = mean[yq] + rng.normal(0, noise, (len(yq), n_genes))
    return R, Q, yq


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    R, Q, y = make_reference_and_query(rng)
    lab, rounds, first = annotate(Q, R)
    fam = lambda v: v // 3
    out = {"item": "052-correlation-annotation-finetuning", "seed": seed,
           "types": int(len(R)), "families": int(len(R) // 3), "query_cells": int(len(y)),
           "genes_used_first_round": int(len(select_genes(R, list(range(len(R))), 10))),
           "genes_used_for_one_sibling_trio": int(len(select_genes(R, [0, 1, 2], 10))),
           "first_round": {"accuracy": _r((first == y).mean(), 3),
                           "family_correct": _r((fam(first) == fam(y)).mean(), 3)},
           "after_fine_tuning": {"accuracy": _r((lab == y).mean(), 3),
                                 "family_correct": _r((fam(lab) == fam(y)).mean(), 3),
                                 "mean_rounds_used": _r(rounds.mean(), 2)}}
    sweep = {}
    for nf in (2, 4, 6, 8):
        R2, Q2, y2 = make_reference_and_query(np.random.default_rng(seed + 1), n_families=nf)
        l2, _, f2 = annotate(Q2, R2)
        sweep["%d_types" % (3 * nf)] = {"first_round_accuracy": _r((f2 == y2).mean(), 3),
                                        "fine_tuned_accuracy": _r((l2 == y2).mean(), 3)}
    out["by_reference_size"] = sweep
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
