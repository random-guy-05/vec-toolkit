#!/usr/bin/env python3
"""Methods Kit 146: scoring an inferred network against ground truth, AUPR and the random baseline.

Real regulatory networks are sparse: a few percent of gene pairs are linked. AUROC barely moves
with that sparsity, but precision-recall curves do, and a random ranking has an AUPR equal to
the edge density, not 0.5. Reporting AUPR therefore needs the density, the random baseline and a
clear rule for which matrix entries count (directed or undirected, diagonal excluded).

This item implements precision-recall curves with correct tie handling, average precision,
AUROC, the exact expected AP of a random ranking, and the edge-vector conventions.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def edge_vectors(score, truth, directed=True):
    """Flatten (genes, genes) score and truth matrices into the pairs that count.

    directed: every off-diagonal entry (i -> j), so p(p-1) pairs. Undirected: the upper triangle
    only, p(p-1)/2 pairs, with the score of an unordered pair taken from the upper triangle.
    Self-edges are never counted.
    """
    score, truth = np.asarray(score, float), np.asarray(truth, bool)
    p = len(truth)
    mask = ~np.eye(p, dtype=bool) if directed else np.triu(np.ones((p, p), bool), 1)
    return score[mask], truth[mask]


def precision_recall_curve(scores, labels):
    """Precision and recall at every distinct score threshold (tied scores enter together).

    Returns (precision, recall) in order of decreasing threshold.
    """
    scores, labels = np.asarray(scores, float), np.asarray(labels, bool)
    order = np.argsort(-scores, kind="stable")
    s, y = scores[order], labels[order]
    last = np.r_[np.nonzero(np.diff(s))[0], len(s) - 1]       # last index of each tie group
    tp = np.cumsum(y)[last]
    n_sel = last + 1
    return tp / n_sel, tp / max(int(y.sum()), 1)


def average_precision(scores, labels):
    """AP = sum_k (R_k - R_{k-1}) P_k over distinct thresholds (no optimistic interpolation)."""
    prec, rec = precision_recall_curve(scores, labels)
    return float(np.sum(np.diff(np.r_[0.0, rec]) * prec))


def aupr_trapezoid(scores, labels):
    """Area under the PR curve by the trapezoid rule, starting from (recall 0, precision 1).

    Shown for comparison only. Linear interpolation between PR points is not a valid
    interpolation of precision (Davis & Goadrich, ICML 2006), so it can land above or below AP
    on the same ranking; the step-wise AP above is the safer summary.
    """
    prec, rec = precision_recall_curve(scores, labels)
    r, p = np.r_[0.0, rec], np.r_[1.0, prec]
    return float(np.sum(np.diff(r) * (p[1:] + p[:-1]) / 2.0))


def auroc(scores, labels):
    scores, labels = np.asarray(scores, float), np.asarray(labels, bool)
    _, inv, cnt = np.unique(scores, return_inverse=True, return_counts=True)
    ranks = (np.cumsum(cnt) - (cnt - 1) / 2.0)[inv]
    npos, nneg = labels.sum(), (~labels).sum()
    return float((ranks[labels].sum() - npos * (npos + 1) / 2.0) / (npos * nneg))


def expected_ap_random(n_pairs, n_pos):
    """Exact expected average precision of a uniformly random ranking without ties:
    E[AP] = (1/N) [H_N + (P - 1)/(N - 1) (N - H_N)],  H_N = sum_{k<=N} 1/k.
    For large N this is about P/N + ln(N)/N, i.e. the edge density."""
    N, P = int(n_pairs), int(n_pos)
    H = float(np.sum(1.0 / np.arange(1, N + 1)))
    return (H + (P - 1) / (N - 1) * (N - H)) / N


def simulate_truth(rng, p, density, directed=True):
    T = rng.random((p, p)) < density
    np.fill_diagonal(T, False)
    if not directed:
        T = np.triu(T, 1)
        T = T | T.T
    return T


def noisy_scores(rng, truth, shift):
    """score = shift * [edge] + standard normal noise: a method of fixed quality."""
    return shift * truth + rng.normal(size=truth.shape)


def run_demo(seed=7, p=100, shift=2.0):
    rng = np.random.default_rng(seed)
    rows = {}
    for density in (0.005, 0.02, 0.1, 0.3):
        T = simulate_truth(rng, p, density)
        S = noisy_scores(rng, T, shift)
        s, y = edge_vectors(S, T)
        ap = average_precision(s, y)
        rows["density=%.3f" % density] = {
            "pairs": int(len(y)), "true_edges": int(y.sum()),
            "auroc": _r(auroc(s, y)), "average_precision": _r(ap),
            "aupr_trapezoid": _r(aupr_trapezoid(s, y)),
            "random_baseline_ap": _r(expected_ap_random(len(y), y.sum())),
            "ap_over_baseline": _r(ap / expected_ap_random(len(y), y.sum()), 2),
        }
    T = simulate_truth(rng, p, 0.02)
    S = noisy_scores(rng, T, shift)
    s, y = edge_vectors(S, T)
    shuffled = [average_precision(rng.permutation(s), y) for _ in range(200)]
    constant = average_precision(np.zeros_like(s), y)
    return {"item": "146-aupr-network-evaluation-random-baseline", "seed": seed, "n_genes": p,
            "method_quality_shift_in_noise_sd": shift, "by_density": rows,
            "random_ranking_check_density_0.02": {
                "mean_ap_of_200_shuffles": _r(np.mean(shuffled)),
                "closed_form_expected_ap": _r(expected_ap_random(len(y), y.sum())),
                "edge_density": _r(y.mean()),
                "ap_when_all_scores_are_tied": _r(constant)}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
