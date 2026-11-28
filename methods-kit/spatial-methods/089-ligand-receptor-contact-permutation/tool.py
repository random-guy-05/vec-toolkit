#!/usr/bin/env python3
"""Methods Kit 089: ligand-receptor co-expression scores with a label-permutation null.

For a ligand L and receptor R, the score of a sender type a and a receiver
type b is the mean of L(sender) * R(receiver) over spatially adjacent
cell pairs (sender of type a, receiver of type b). Scoring only cells that
touch asks whether the two types express the pair *where they meet*, which an
expression-only score over all cells cannot say. Significance comes from
permuting cell-type labels over the cells while keeping the contact graph and
the expression fixed, in the style of CellPhoneDB (Efremova et al., Nature
Protocols 2020) and the permutation test in Squidpy (Palla et al., Nature
Methods 2022). Ligand and receptor names here are invented.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def radius_edges(coords, r, chunk=500):
    """Directed edge list (src, dst) of all ordered pairs of distinct cells within distance r."""
    S, D = [], []
    for s in range(0, len(coords), chunk):
        d2 = ((coords[s:s + chunk, None, :] - coords[None, :, :]) ** 2).sum(2)
        d2[np.arange(d2.shape[0]), np.arange(s, s + d2.shape[0])] = np.inf
        i, j = np.nonzero(d2 <= r * r)
        S.append(i + s)
        D.append(j)
    return np.concatenate(S), np.concatenate(D)


def contact_scores(L, R, types, src, dst, n_types, stat="mean", prod=None):
    """Array (n_types, n_types, n_pairs): sender type a (rows), receiver type b (columns).

    stat='mean': mean of L[src] * R[dst] over edges with types (a, b); 0 if there are none.
    stat='sum' : the same without dividing by the edge count.
    Also returns the edge counts (n_types, n_types).
    """
    P = L.shape[1]
    prod = L[src] * R[dst] if prod is None else prod
    key = types[src] * n_types + types[dst]
    cnt = np.bincount(key, minlength=n_types ** 2).astype(float)
    out = np.empty((n_types ** 2, P))
    for p in range(P):
        out[:, p] = np.bincount(key, weights=prod[:, p], minlength=n_types ** 2)
    if stat == "mean":
        out = out / np.maximum(cnt, 1)[:, None]
    elif stat != "sum":
        raise ValueError("stat must be 'mean' or 'sum'")
    return out.reshape(n_types, n_types, P), cnt.reshape(n_types, n_types)


def expression_only_scores(L, R, types, n_types):
    """Contact-free score: (mean L in sender type a) * (mean R in receiver type b)."""
    oh = np.eye(n_types)[types]
    n = np.maximum(oh.sum(0), 1)[:, None]
    mL, mR = oh.T @ L / n, oh.T @ R / n
    return mL[:, None, :] * mR[None, :, :]


def permutation_pvalues(L, R, types, src, dst, n_types, n_perm, rng, stat="mean", contact=True,
                        null="labels", return_null_mean=False):
    """One-sided p = (1 + #{null >= observed}) / (n_perm + 1) for every (a, b, pair).

    null='labels': permute cell-type labels over the cells; edges and expression stay fixed
        (CellPhoneDB style). Valid when types are scattered at random over the graph.
    null='expression': permute each cell's (L, R) profile over the cells; types and edges stay
        fixed, so the number of a->b contacts is the same in every permutation. Use this
        when types occupy different parts of the tissue.
    contact=False uses the expression-only score instead of the contact score.
    """
    if null not in ("labels", "expression"):
        raise ValueError("null must be 'labels' or 'expression'")

    prod = L[src] * R[dst]               # edge products do not change when only labels move

    def score(t, Lp, Rp, pr=None):
        if contact:
            return contact_scores(Lp, Rp, t, src, dst, n_types, stat, prod=pr)[0]
        return expression_only_scores(Lp, Rp, t, n_types)

    obs = score(types, L, R, prod)
    ge = np.zeros(obs.shape)
    tot = np.zeros(obs.shape)
    for _ in range(n_perm):
        perm = rng.permutation(len(types))
        s = score(types[perm], L, R, prod) if null == "labels" else score(types, L[perm], R[perm])
        ge += s >= obs - 1e-12
        tot += s
    p = (1 + ge) / (n_perm + 1)
    return (obs, p, tot / n_perm) if return_null_mean else (obs, p)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n, n_types, r = 1500, 4, 0.05
    xy = rng.random((n, 2))
    types = np.minimum((xy[:, 0] * 4).astype(int), 3)
    names = ["L1->R1 (types 0 -> 1, adjacent)", "L2->R2 (types 0 -> 3, far apart)",
             "L3->R3 (every type, no specificity)", "L4->R4 (a region, not a type pair)"] + \
            ["null_%d" % k for k in range(12)]
    P = len(names)
    L = rng.lognormal(0, 0.5, (n, P))
    R = rng.lognormal(0, 0.5, (n, P))
    L[types == 0, 0] *= 4
    R[types == 1, 0] *= 4
    L[types == 0, 1] *= 4
    R[types == 3, 1] *= 4
    L[:, 2] *= 3
    R[:, 2] *= 3
    reg = xy[:, 0] < 0.35
    L[reg, 3] *= 4
    R[reg, 3] *= 4
    src, dst = radius_edges(xy, r)
    n_perm = 199
    obs, pc = permutation_pvalues(L, R, types, src, dst, n_types, n_perm, rng, null="expression")
    _, pl = permutation_pvalues(L, R, types, src, dst, n_types, n_perm, rng, null="labels")
    _, pe = permutation_pvalues(L, R, types, src, dst, n_types, n_perm, rng, contact=False, null="expression")
    _, cnt = contact_scores(L, R, types, src, dst, n_types)
    row = lambda a, b, p: {"edges_a_to_b": int(cnt[a, b]), "contact_score": _r(obs[a, b, p], 3),
                           "contact_p_expression_null": _r(pc[a, b, p], 4),
                           "contact_p_label_null": _r(pl[a, b, p], 4),
                           "expression_only_p": _r(pe[a, b, p], 4)}
    out = {"n_cells": n, "radius": r, "n_edges_directed": int(len(src)), "n_permutations": n_perm,
           "L1->R1_type0_to_type1": row(0, 1, 0), "L2->R2_type0_to_type3": row(0, 3, 1),
           "L3->R3_type1_to_type2": row(1, 2, 2), "L4->R4_type0_to_type1": row(0, 1, 3)}
    ok = cnt >= 20
    out["null_pairs_types_in_strips"] = {
        "n_tests": int(np.sum(ok) * 12),
        "fraction_p_below_0.05_expression_null": _r(np.mean(pc[:, :, 4:][ok] < 0.05), 3),
        "fraction_p_below_0.05_label_null": _r(np.mean(pl[:, :, 4:][ok] < 0.05), 3),
        "smallest_possible_p": _r(1 / (n_perm + 1), 4)}
    return {"item": "089-ligand-receptor-contact-permutation", "seed": seed, **out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
