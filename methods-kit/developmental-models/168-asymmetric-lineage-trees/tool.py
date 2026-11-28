#!/usr/bin/env python3
"""Methods Kit 168: lineage trees with asymmetric divisions and timed fate commitment.

Three small, exactly solvable lineage models, each simulated both as explicit
trees (exportable as Newick strings) and as fast population counts.

1. Stem-cell division modes. In each generation every stem cell divides
   symmetrically into two stem cells (prob p_ss), asymmetrically into one stem
   and one differentiated cell (p_as) or symmetrically into two differentiated
   cells (p_dd). Differentiated cells stop dividing. Then

       E[stem cells after g generations] = (1 + p_ss - p_dd)^g,

   so the pool is in balance when p_ss = p_dd. In balance the mean stays 1 but
   each lineage is a critical branching process: the probability that a
   lineage has lost all stem cells by generation g is q_g = f(q_{g-1}), q_0 = 0,
   with offspring generating function f(s) = p_dd + p_as s + p_ss s^2.

2. Progenitor timers. A progenitor that divides exactly k times and then
   commits gives 2^k terminal cells. If instead it commits with probability q
   at every cycle (and otherwise divides), the mean number of terminal cells is
   q / (2q - 1), finite only for q > 1/2, and the clone size varies widely.

3. Timed fate choice. If the 2^c descendants present at generation c each pick
   fate A with probability p and pass it to all their descendants, the fraction
   of A cells in a clone is a multiple of 2^-c with variance p(1-p) / 2^c.
   The spread of clone compositions therefore tells you when fate was decided
   (estimate c = log2(p(1-p) / var)), a standard argument in lineage tracing.

Synchronous generations, synthetic data, NumPy + stdlib only.
"""
import argparse
import json
import math
import re

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


# --------------------------------------------------------------------------
# explicit trees
# --------------------------------------------------------------------------
class Node:
    __slots__ = ("label", "children")

    def __init__(self, label, children=None):
        self.label = label
        self.children = children or []


def newick(node):
    """Newick string of a tree; leaves are labelled by cell type."""
    def subtree(branch):
        if not branch.children:
            return branch.label
        return "(" + ",".join(subtree(child) for child in branch.children) + ")" + branch.label

    return subtree(node) + ";"


def leaf_counts(node):
    """Dictionary {label: number of leaves} by walking the tree."""
    out, stack = {}, [node]
    while stack:
        n = stack.pop()
        if n.children:
            stack.extend(n.children)
        else:
            out[n.label] = out.get(n.label, 0) + 1
    return out


def leaf_counts_from_newick(s):
    """Leaf labels are the names directly after '(' or ',' or at the start."""
    out = {}
    for lab in re.findall(r"(?:^|[(,])([A-Za-z]+)", s):
        out[lab] = out.get(lab, 0) + 1
    return out


def tree_depth(node):
    return 0 if not node.children else 1 + max(tree_depth(c) for c in node.children)


def stem_tree(rng, p_ss, p_as, p_dd, generations):
    """Explicit lineage of one stem cell. Internal nodes and dividing leaves are
    'S'; differentiated cells are terminal leaves 'D'."""
    root = Node("S")
    front = [root]
    for _ in range(generations):
        nxt = []
        for cell in front:
            u = rng.random()
            if u < p_ss:
                kids = [Node("S"), Node("S")]
            elif u < p_ss + p_as:
                kids = [Node("S"), Node("D")]
            else:
                kids = [Node("D"), Node("D")]
            cell.children = kids
            nxt.extend(k for k in kids if k.label == "S")
        front = nxt
    return root


def timer_tree(k):
    """Progenitor 'P' that divides exactly k times; leaves are terminal 'T'."""
    if k == 0:
        return Node("T")
    return Node("P", [timer_tree(k - 1), timer_tree(k - 1)])


def stochastic_commitment_tree(rng, q, max_depth=200):
    """Each cycle a progenitor commits (becomes leaf 'T') with probability q,
    otherwise it divides. Iterative to avoid recursion limits."""
    root = Node("P")
    stack = [(root, 0)]
    while stack:
        node, d = stack.pop()
        if d >= max_depth or rng.random() < q:
            node.label = "T"
        else:
            node.children = [Node("P"), Node("P")]
            stack.extend((c, d + 1) for c in node.children)
    return root


# --------------------------------------------------------------------------
# fast population counts
# --------------------------------------------------------------------------
def stem_counts(rng, p_ss, p_as, p_dd, generations, n_lineages):
    """Stem and differentiated counts per lineage, generation by generation.
    Returns (S, D) arrays of shape (generations + 1, n_lineages)."""
    p = np.array([p_ss, p_as, p_dd], float)
    S = np.ones(n_lineages, np.int64)
    D = np.zeros(n_lineages, np.int64)
    Ss, Ds = [S.copy()], [D.copy()]
    for _ in range(generations):
        m = rng.multinomial(S, p)
        S = 2 * m[:, 0] + m[:, 1]
        D = D + m[:, 1] + 2 * m[:, 2]
        Ss.append(S.copy())
        Ds.append(D.copy())
    return np.array(Ss), np.array(Ds)


def stem_loss_probability(p_ss, p_as, p_dd, generations):
    """q_g = P(no stem cells left after g generations), by iterating f(s)."""
    q, out = 0.0, [0.0]
    for _ in range(generations):
        q = p_dd + p_as * q + p_ss * q * q
        out.append(q)
    return np.array(out)


def mean_differentiated(p_ss, p_as, p_dd, g):
    """E[D_g] = (p_as + 2 p_dd) * sum_{j<g} m^j with m = 1 + p_ss - p_dd."""
    m = 1.0 + p_ss - p_dd
    geo = g if abs(m - 1.0) < 1e-12 else (m ** g - 1.0) / (m - 1.0)
    return (p_as + 2.0 * p_dd) * geo


def timed_fate_fractions(rng, n_clones, p, c, G):
    """Fraction of fate-A cells in clones of 2^G cells whose fate was drawn
    independently by each of the 2^c cells alive at generation c (c <= G)."""
    choice = rng.random((n_clones, 2 ** c)) < p
    cells = np.repeat(choice, 2 ** (G - c), axis=1)       # inherited by all descendants
    return cells.mean(axis=1)


def estimate_commitment_generation(fractions):
    """c_hat = log2(p(1-p) / var) using the clone-mean p and between-clone variance."""
    p = float(np.mean(fractions))
    v = float(np.var(fractions, ddof=1))
    return math.log2(p * (1 - p) / v)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    out = {"item": "168-asymmetric-lineage-trees", "seed": seed}

    g = 10
    modes = {}
    for name, p in (("expanding_0.4_0.4_0.2", (0.4, 0.4, 0.2)), ("balanced_0.2_0.6_0.2", (0.2, 0.6, 0.2)),
                    ("depleting_0.1_0.6_0.3", (0.1, 0.6, 0.3)), ("pure_asymmetric_0_1_0", (0.0, 1.0, 0.0))):
        S, D = stem_counts(rng, *p, g, 20000)
        modes[name] = {"mean_stem_after_10": _r(S[-1].mean(), 3), "theory": _r((1 + p[0] - p[2]) ** g, 3),
                       "fraction_lineages_without_stem_cells": _r(np.mean(S[-1] == 0), 4),
                       "theory_loss_probability": _r(stem_loss_probability(*p, g)[-1], 4),
                       "mean_differentiated_after_10": _r(D[-1].mean(), 3),
                       "theory_differentiated": _r(mean_differentiated(*p, g), 3)}
    out["stem_division_modes_20000_lineages"] = modes

    for s in range(seed, seed + 1000):                   # first balanced tree that still has stem cells
        t = stem_tree(np.random.default_rng(s), 0.2, 0.6, 0.2, 4)
        if "S" in leaf_counts(t):
            break
    nw = newick(t)
    out["example_balanced_tree_4_generations"] = {"newick": nw, "leaf_counts": leaf_counts(t),
                                                  "leaf_counts_parsed_from_newick": leaf_counts_from_newick(nw)}

    tt = timer_tree(5)
    out["timer_k=5"] = {"terminal_cells": leaf_counts(tt).get("T", 0), "theory_2_pow_k": 32, "depth": tree_depth(tt)}
    sc = {}
    for q in (0.55, 0.6, 0.75, 0.9):
        sizes = np.array([leaf_counts(stochastic_commitment_tree(rng, q))["T"] for _ in range(4000)])
        sc["q=%g" % q] = {"mean_terminal_cells": _r(sizes.mean(), 3), "theory_q_over_2q_minus_1": _r(q / (2 * q - 1), 3),
                          "sd_terminal_cells": _r(sizes.std(ddof=1), 3), "max_terminal_cells": int(sizes.max())}
    out["stochastic_commitment_4000_trees"] = sc

    G, p = 8, 0.3
    tf = {}
    for c in (1, 3, 5, 8):
        f = timed_fate_fractions(rng, 3000, p, c, G)
        tf["decided_at_generation_%d" % c] = {
            "distinct_fractions": int(np.unique(f).size), "all_multiples_of_2^-c": bool(np.allclose(f * 2 ** c, np.round(f * 2 ** c))),
            "variance": _r(np.var(f, ddof=1), 5), "theory_p(1-p)/2^c": _r(p * (1 - p) / 2 ** c, 5),
            "estimated_c": _r(estimate_commitment_generation(f), 2)}
    out["timed_fate_choice_p=0.3_clones_of_256"] = tf
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
