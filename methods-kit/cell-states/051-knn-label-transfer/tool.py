#!/usr/bin/env python3
"""Methods Kit 051: kNN label transfer with confidence and rejection.

Annotating a new dataset from a labelled reference is often done by letting each query
cell vote with its k nearest reference cells in a shared embedding. A bare majority vote
always answers, even for a cell type the reference has never seen. This item implements
the weighted vote, two ways to refuse an answer (a vote-share threshold, and a distance
threshold calibrated on the reference itself) and shows why the first is not enough: a novel
type sits next to whichever reference type is nearest, so its votes are often confident.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def sqdist(A, B):
    """Squared Euclidean distances between the rows of A and the rows of B."""
    d = (A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2.0 * A @ B.T
    return np.maximum(d, 0.0)

def make_blobs(rng, k, n_per, dim, sep, sd=1.0):
    """k Gaussian clusters with random centres (scale `sep`) and isotropic noise `sd`."""
    centres = rng.normal(0, sep, (k, dim))
    lab = np.repeat(np.arange(k), n_per)
    return centres[lab] + rng.normal(0, sd, (k * n_per, dim)), lab


def knn_vote(Xref, yref, Xq, k=15, exclude_self=False):
    """Inverse-distance-weighted vote of the k nearest reference cells.
    Returns (label, confidence = weight share of the winning label, mean distance to the k neighbours)."""
    d = np.sqrt(sqdist(Xq, Xref))
    if exclude_self:
        np.fill_diagonal(d, np.inf)
    idx = np.argsort(d, axis=1, kind="stable")[:, :k]
    dk = np.take_along_axis(d, idx, 1)
    w = 1.0 / (dk + 1e-9)
    types = np.unique(yref)
    votes = np.stack([(w * (yref[idx] == t)).sum(1) for t in types], 1)
    share = votes / votes.sum(1, keepdims=True)
    best = share.argmax(1)
    return types[best], share[np.arange(len(Xq)), best], dk.mean(1)


def distance_cutoff(Xref, yref, k=15, quantile=0.99):
    """Reference-calibrated cutoff on the mean k-neighbour distance (leave-self-out)."""
    _, _, dk = knn_vote(Xref, yref, Xref, k, exclude_self=True)
    return float(np.quantile(dk, quantile))


def annotate(Xref, yref, Xq, k=15, min_conf=0.6, dist_cut=None, unassigned=-1):
    """Label transfer with rejection: a cell is 'unassigned' if its vote share is below
    min_conf or (when dist_cut is given) its mean neighbour distance exceeds dist_cut."""
    lab, conf, dk = knn_vote(Xref, yref, Xq, k)
    reject = conf < min_conf
    if dist_cut is not None:
        reject |= dk > dist_cut
    return np.where(reject, unassigned, lab), conf, dk


def make_task(rng, n_ref=60, n_q=40, dim=10, sep=2.5):
    """Reference with 4 types; query with the same 4 types plus a novel type (label -1)."""
    X, y = make_blobs(rng, 5, n_ref + n_q, dim, sep)
    direction = rng.normal(size=dim)
    X[y == 4] += 4.0 * sep * direction / np.linalg.norm(direction)   # the unseen type sits off to one side
    ref = np.concatenate([np.nonzero(y == t)[0][:n_ref] for t in range(4)])
    qry = np.concatenate([np.nonzero(y == t)[0][n_ref:] for t in range(5)])
    yq = y[qry].copy()
    yq[yq == 4] = -1
    return X[ref], y[ref], X[qry], yq


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    Xr, yr, Xq, yq = make_task(rng, sep=2.0)
    known, novel = yq >= 0, yq < 0
    cut = distance_cutoff(Xr, yr)
    plain, conf, dk = annotate(Xr, yr, Xq, min_conf=0.0)
    rows = {}
    for name, kw in (("plain_vote_no_rejection", dict(min_conf=0.0)),
                     ("vote_share_ge_0.6_only", dict(min_conf=0.6)),
                     ("vote_share_ge_0.9_only", dict(min_conf=0.9)),
                     ("distance_cutoff_only", dict(min_conf=0.0, dist_cut=cut)),
                     ("both", dict(min_conf=0.6, dist_cut=cut))):
        lab, _, _ = annotate(Xr, yr, Xq, **kw)
        kept = lab[known] >= 0
        rows[name] = {"known_cells_kept": _r(kept.mean(), 3),
                      "accuracy_on_kept_known": _r((lab[known][kept] == yq[known][kept]).mean(), 3),
                      "novel_cells_rejected": _r((lab[novel] < 0).mean(), 3)}
    return {"item": "051-knn-label-transfer", "seed": seed, "reference_cells": int(len(yr)),
            "query_cells": int(len(yq)), "novel_query_cells": int(novel.sum()),
            "distance_cutoff_99th_pct_of_reference": _r(cut, 3),
            "median_vote_share_known_vs_novel": [_r(np.median(conf[known]), 3), _r(np.median(conf[novel]), 3)],
            "rules": rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
