"""Explain what changed between two versions of a prediction, aligned by cell id and gene name.

Reports added/removed cells and genes, whether the files differ only by row/column order,
which genes changed (and by how much), how many cells changed, and for coordinates the
common translation, the rms residual after removing it, and the change in rms radius.
Useful before re-submitting: confirm the only differences are the ones you intended.
NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _index(names):
    names = [str(s) for s in names]
    if len(set(names)) != len(names):
        raise ValueError("names must be unique to diff by name")
    return {s: i for i, s in enumerate(names)}


def diff_submissions(A, genes_a, cells_a, B, genes_b, cells_b, coords_a=None, coords_b=None, *, atol=1e-6, top=10):
    ga, gb, ca, cb = _index(genes_a), _index(genes_b), _index(cells_a), _index(cells_b)
    common_g = [g for g in genes_a if g in gb]
    common_c = [c for c in cells_a if c in cb]
    ia_g = np.array([ga[g] for g in common_g], dtype=np.int64); ib_g = np.array([gb[g] for g in common_g], dtype=np.int64)
    ia_c = np.array([ca[c] for c in common_c], dtype=np.int64); ib_c = np.array([cb[c] for c in common_c], dtype=np.int64)
    XA = np.asarray(A, dtype=np.float64)[np.ix_(ia_c, ia_g)]
    XB = np.asarray(B, dtype=np.float64)[np.ix_(ib_c, ib_g)]
    D = XB - XA
    changed_entry = np.abs(D) > atol
    gene_changed = changed_entry.any(0)
    sd = np.sqrt((XA.var(0) + XB.var(0)) / 2)
    shift = D.mean(0)
    eff = np.abs(shift) / np.where(sd > 0, sd, 1)
    order = np.argsort(-eff)
    top_genes = [{"gene": common_g[j], "mean_shift": float(shift[j]), "std_shift": float(eff[j]),
                  "frac_cells_changed": float(changed_entry[:, j].mean())}
                 for j in order[:top] if gene_changed[j]]
    rep = {
        "cells_added": [c for c in cells_b if c not in ca], "cells_removed": [c for c in cells_a if c not in cb],
        "genes_added": [g for g in genes_b if g not in ga], "genes_removed": [g for g in genes_a if g not in gb],
        "n_common_cells": len(common_c), "n_common_genes": len(common_g),
        "cell_order_changed": [c for c in cells_a if c in cb] != [c for c in cells_b if c in ca],
        "gene_order_changed": [g for g in genes_a if g in gb] != [g for g in genes_b if g in ga],
        "n_genes_changed": int(gene_changed.sum()), "n_cells_changed": int(changed_entry.any(1).sum()),
        "max_abs_diff": float(np.abs(D).max()) if D.size else 0.0, "top_changed_genes": top_genes,
    }
    same_sets = not (rep["cells_added"] or rep["cells_removed"] or rep["genes_added"] or rep["genes_removed"])
    if coords_a is not None and coords_b is not None:
        PA = np.asarray(coords_a, dtype=np.float64)[ia_c]; PB = np.asarray(coords_b, dtype=np.float64)[ib_c]
        disp = PB - PA
        t = disp.mean(0)
        resid = disp - t
        rad = lambda P: float(np.sqrt(((P - P.mean(0)) ** 2).sum(1).mean()))
        moved = np.sqrt((disp ** 2).sum(1)) > atol
        rep["coords"] = {"mean_translation": t.tolist(),
                         "rms_residual_after_translation": float(np.sqrt((resid ** 2).sum(1).mean())),
                         "rms_radius_ratio": rad(PB) / rad(PA) if rad(PA) > 0 else None,
                         "n_cells_moved": int(moved.sum())}
        coords_same = not moved.any()
    else:
        coords_same = True
    rep["identical_content"] = bool(same_sets and rep["n_genes_changed"] == 0 and coords_same)
    rep["only_reordered"] = bool(rep["identical_content"] and (rep["cell_order_changed"] or rep["gene_order_changed"]))
    return rep


def make_v1(rng, n=600, g=60):
    X = rng.gamma(1.0, 1.0, (n, g))
    genes = [f"G{j:03d}" for j in range(g)]
    cells = [f"c{i:05d}" for i in range(n)]
    C = rng.normal(0, 100, (n, 3))
    return X, genes, cells, C


def make_v2(rng, X, genes, cells, C, k_genes=4, n_drop=12, n_new=5, shift=(5.0, -3.0, 0.0)):
    n, g = X.shape
    keep = np.sort(rng.choice(n, n - n_drop, replace=False))
    mod = np.sort(rng.choice(g, k_genes, replace=False))
    X2 = X.copy(); X2[:, mod] *= 1.5
    C2 = C + np.array(shift)
    perm = rng.permutation(len(keep)); gperm = rng.permutation(g)
    Xn = X2[keep][perm][:, gperm]; Cn = C2[keep][perm]
    cn = [cells[i] for i in keep[perm]]; gn = [genes[j] for j in gperm]
    Xn = np.vstack([Xn, rng.gamma(1.0, 1.0, (n_new, g))]); Cn = np.vstack([Cn, rng.normal(0, 100, (n_new, 3))])
    cn += [f"new{i:03d}" for i in range(n_new)]
    return Xn, gn, cn, Cn, {"modified_genes": [genes[j] for j in mod], "dropped": [cells[i] for i in sorted(set(range(n)) - set(keep))]}


def _j(o):
    if isinstance(o, dict):
        return {str(k): _j(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_j(v) for v in o]
    if isinstance(o, np.generic):
        o = o.item()
    if isinstance(o, float):
        return float(f"{o:.6g}") if math.isfinite(o) else None
    return o


def run(seed=7):
    rng = np.random.default_rng(seed)
    X, g, c, C = make_v1(rng)
    X2, g2, c2, C2, truth = make_v2(rng, X, g, c, C)
    rep = diff_submissions(X, g, c, X2, g2, c2, C, C2)
    rep["cells_removed"] = {"n": len(rep["cells_removed"]), "match_truth": rep["cells_removed"] == truth["dropped"]}
    p = rng.permutation(len(c))
    reorder = diff_submissions(X, g, c, X[p], g, [c[i] for i in p], C, C[p])
    return _j({"seed": seed, "truth_modified_genes": truth["modified_genes"], "diff": rep,
               "reorder_only_case": {"identical_content": reorder["identical_content"],
                                     "only_reordered": reorder["only_reordered"]}})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
