#!/usr/bin/env python3
"""Methods Kit 053: hierarchical annotation on a cell-type ontology with fall-back to the parent.

Cell types form a tree: heart cells split into atrial and ventricular cardiomyocytes, the
heart sits under mesoderm, and so on. A flat classifier must name a leaf every time, so a
cell from a type missing in the reference gets a wrong sibling's name. A hierarchical
annotator classifies level by level and stops at the deepest node it is confident about,
returning the parent when the children cannot be told apart. This item implements a
top-down scheme with Gaussian child posteriors (a simple variant of the local-classifier-per-
parent idea reviewed by Silla & Freitas, Data Mining and Knowledge Discovery 2011) and scores
it with ancestor-aware metrics.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


PARENT = {"mesoderm": "root", "ectoderm": "root",
          "cardiac": "mesoderm", "paraxial": "mesoderm",
          "atrial_CM": "cardiac", "ventricular_CM": "cardiac", "pacemaker_CM": "cardiac",
          "somite": "paraxial", "PSM": "paraxial",
          "neural": "ectoderm", "surface": "ectoderm"}
KNOWN_LEAVES = ["atrial_CM", "ventricular_CM", "somite", "PSM", "neural", "surface"]
NOVEL_LEAF = "pacemaker_CM"       # a real child of 'cardiac' that the reference does not contain


def children(tree):
    out = {}
    for c, p in tree.items():
        out.setdefault(p, []).append(c)
    return out


def ancestors(node, tree):
    """node, parent, ..., root."""
    path = [node]
    while path[-1] in tree:
        path.append(tree[path[-1]])
    return path


def depth(node, tree):
    return len(ancestors(node, tree)) - 1


def node_means(rng, tree, dim=20, scales=(3.0, 2.0, 1.0)):
    """Each node's mean = parent's mean + a random offset whose size shrinks with depth."""
    mean = {"root": np.zeros(dim)}
    for node in sorted(tree, key=lambda v: depth(v, tree)):
        s = scales[min(depth(node, tree) - 1, len(scales) - 1)]
        mean[node] = mean[tree[node]] + rng.normal(0, s, dim)
    return mean


def sample_cells(rng, mean, leaves, n_per, sd=1.0):
    X = np.vstack([mean[l] + rng.normal(0, sd, (n_per, len(mean[l]))) for l in leaves])
    return X, np.repeat(np.array(leaves, dtype=object), n_per)


def leaves_under(node, tree, known):
    return [l for l in known if node in ancestors(l, tree)]


def fit_tree(Xref, yref, tree, sd2=None):
    """Child centroids at every internal node (from the reference cells below each child) and the
    shared within-leaf variance."""
    kids = children(tree)
    known = sorted(set(yref))
    cent = {}
    for node, cs in kids.items():
        for c in cs:
            m = np.isin(yref, leaves_under(c, tree, known))
            if m.any():
                cent[c] = Xref[m].mean(0)
    if sd2 is None:
        res = [(Xref[yref == l] - Xref[yref == l].mean(0)) for l in known]
        sd2 = float(np.mean(np.concatenate(res) ** 2))
    return {"tree": tree, "kids": kids, "cent": cent, "sd2": sd2}


def child_posterior(model, node, x):
    """Posterior over the children of `node` that have reference cells (equal priors,
    equal spherical variance): softmax(-|x - mu_c|^2 / (2 sd2))."""
    cs = [c for c in model["kids"].get(node, []) if c in model["cent"]]
    d2 = np.array([((x - model["cent"][c]) ** 2).sum() for c in cs])
    z = -d2 / (2 * model["sd2"])
    p = np.exp(z - z.max())
    return cs, p / p.sum()


def annotate_cell(model, x, tau):
    """Descend from the root while the best child has posterior >= tau; return the last node."""
    node = "root"
    while True:
        cs, p = child_posterior(model, node, x)
        if not cs or p.max() < tau:
            return node
        node = cs[int(p.argmax())]
        if node not in model["kids"] or not any(c in model["cent"] for c in model["kids"][node]):
            return node


def annotate(model, X, tau):
    return np.array([annotate_cell(model, x, tau) for x in X], dtype=object)


def flat_annotate(model, X):
    """Baseline: the best-scoring known leaf, no hierarchy and no rejection."""
    leaves = [c for c in model["cent"] if c not in model["kids"]]
    C = np.stack([model["cent"][l] for l in leaves])
    d2 = ((X[:, None, :] - C[None]) ** 2).sum(2)
    return np.array(leaves, dtype=object)[d2.argmin(1)]


def score(pred, truth, tree):
    """consistent: prediction is the true leaf or one of its ancestors ('root' is consistent but
    says nothing); exact: prediction equals the true leaf; mean_depth of the predictions."""
    cons = np.array([p in ancestors(t, tree) for p, t in zip(pred, truth)])
    exact = np.array([p == t for p, t in zip(pred, truth)])
    return {"consistent": float(cons.mean()), "exact_leaf": float(exact.mean()),
            "mean_depth": float(np.mean([depth(p, tree) for p in pred]))}


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    mean = node_means(rng, PARENT)
    Xr, yr = sample_cells(rng, mean, KNOWN_LEAVES, 60)
    model = fit_tree(Xr, yr, PARENT)
    Xk, yk = sample_cells(rng, mean, KNOWN_LEAVES, 40)
    Xn, yn = sample_cells(rng, mean, [NOVEL_LEAF], 40)
    X, y = np.vstack([Xk, Xn]), np.concatenate([yk, yn])
    flat = flat_annotate(model, X)
    out = {"item": "053-hierarchical-annotation", "seed": seed, "query_cells": int(len(y)),
           "novel_cells": int(len(yn)), "novel_leaf_parent": PARENT[NOVEL_LEAF]}
    f = score(flat, y, PARENT)
    out["flat_leaf_classifier"] = {"consistent": _r(f["consistent"], 3), "exact_leaf": _r(f["exact_leaf"], 3),
                                   "novel_cells_called_atrial_or_ventricular": _r(np.mean(np.isin(flat[len(yk):], ["atrial_CM", "ventricular_CM"])), 3)}
    rows = {}
    for tau in (0.0, 0.9, 0.99, 0.999):
        pred = annotate(model, X, tau)
        s = score(pred, y, PARENT)
        rows["tau_%g" % tau] = {"consistent": _r(s["consistent"], 3), "exact_leaf_known_cells": _r(np.mean(pred[:len(yk)] == yk), 3),
                                  "mean_depth": _r(s["mean_depth"], 2),
                                  "novel_cells_stopped_at_cardiac": _r(np.mean(pred[len(yk):] == "cardiac"), 3)}
    out["hierarchical_by_threshold"] = rows
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
