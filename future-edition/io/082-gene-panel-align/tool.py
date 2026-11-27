"""Align a prediction's gene columns to a required panel by name, never by position.

Reports missing, extra and duplicate genes and near-misses (names that match only after
case-folding/stripping). Missing genes are an error by default; dropping or filling them
must be an explicit choice that is recorded in the report. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


class PanelError(ValueError):
    def __init__(self, msg, report):
        super().__init__(msg)
        self.report = report


def _dups(names):
    seen, d = set(), set()
    for s in names:
        (d if s in seen else seen).add(s)
    return sorted(d)


def align_to_panel(X, genes, panel, *, on_missing="error", fill_value=None):
    """Return (X_aligned, columns, report).

    X: cells x genes array whose columns are named by `genes`.
    panel: required gene order. on_missing: "error" | "drop" | "fill".
    "drop" returns only panel genes that are present (columns lists them, in panel order).
    "fill" requires an explicit fill_value; filled genes are listed in the report.
    """
    X = np.asarray(X)
    genes, panel = [str(s) for s in genes], [str(s) for s in panel]
    if X.ndim != 2 or X.shape[1] != len(genes):
        raise ValueError(f"X shape {X.shape} does not match {len(genes)} gene names")
    report = {"n_input": len(genes), "n_panel": len(panel),
              "duplicate_input": _dups(genes), "duplicate_panel": _dups(panel)}
    if report["duplicate_input"] or report["duplicate_panel"]:
        raise PanelError("duplicate gene names make name-based alignment ambiguous", report)
    pos = {s: i for i, s in enumerate(genes)}
    idx = np.array([pos.get(s, -1) for s in panel], dtype=np.int64)
    pset = set(panel)
    missing = [s for s, i in zip(panel, idx) if i < 0]
    extra = [s for s in genes if s not in pset]
    fold = {}
    for s in extra:
        fold.setdefault(s.strip().casefold(), []).append(s)
    near = {m: fold[m.casefold()] for m in missing if m.casefold() in fold}
    present = idx >= 0
    report.update({
        "n_matched": int(present.sum()), "missing": missing, "extra": extra,
        "near_miss": near,
        "order_was_identity": bool(not missing and not extra and np.array_equal(idx, np.arange(len(panel)))),
        "on_missing": on_missing, "filled": [],
    })
    if missing:
        if on_missing == "error":
            raise PanelError(f"{len(missing)} panel genes missing", report)
        if on_missing == "drop":
            cols = [s for s, ok in zip(panel, present) if ok]
            return X[:, idx[present]], cols, report
        if on_missing == "fill":
            if fill_value is None:
                raise ValueError("on_missing='fill' needs an explicit fill_value")
            out = np.full((X.shape[0], len(panel)), fill_value, dtype=np.result_type(X, np.asarray(fill_value)))
            out[:, present] = X[:, idx[present]]
            report["filled"] = missing
            return out, list(panel), report
        raise ValueError(f"unknown on_missing={on_missing!r}")
    return X[:, idx], list(panel), report


def gene_names(rng, g):
    syl = ["Ba", "Co", "Da", "Fe", "Gi", "Hu", "Ki", "Lo", "Mu", "Ne", "Po", "Ri", "Su", "Ta", "Vo", "Wn", "Xe", "Zo"]
    out, seen = [], set()
    while len(out) < g:
        s = rng.choice(syl) + rng.choice(syl).lower() + str(int(rng.integers(1, 30)))
        if s not in seen:
            seen.add(s); out.append(s)
    return out


def _colcorr(A, B):
    A = A - A.mean(0); B = B - B.mean(0)
    den = np.sqrt((A * A).sum(0) * (B * B).sum(0))
    return (A * B).sum(0) / np.where(den > 0, den, 1)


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


def run(seed=7, n=500, g=80):
    rng = np.random.default_rng(seed)
    panel = gene_names(rng, g)                      # official order, not alphabetical
    Z = rng.normal(size=(n, 6)) @ rng.normal(size=(6, g))
    truth = np.log1p(np.exp(Z / 2))
    pred = truth + rng.normal(0, 0.3, size=truth.shape)
    order = np.argsort(panel)                       # prediction written alphabetically
    pred_genes = [panel[i] for i in order]
    pred_X = pred[:, order]
    positional = _colcorr(pred_X, truth)
    aligned, cols, rep = align_to_panel(pred_X, pred_genes, panel)
    by_name = _colcorr(aligned, truth)
    # second case: three genes upper-cased, one extra gene
    g2 = list(pred_genes)
    hit = rng.choice(g, size=3, replace=False)
    for i in hit:
        g2[i] = g2[i].upper()
    X2 = np.hstack([pred_X, rng.random((n, 1))]); g2 = g2 + ["Extra1"]
    try:
        align_to_panel(X2, g2, panel)
        err = None
    except PanelError as e:
        err = e.report
    dropped, dcols, drep = align_to_panel(X2, g2, panel, on_missing="drop")
    return _j({
        "seed": seed, "n_cells": n, "n_panel": g,
        "positional_mean_gene_corr": float(positional.mean()),
        "name_aligned_mean_gene_corr": float(by_name.mean()),
        "aligned_equals_truth_order": bool(np.array_equal(aligned, pred)),
        "case_damaged": {"missing": err["missing"], "extra": err["extra"], "near_miss": err["near_miss"],
                         "default_raises": True, "drop_shape": list(dropped.shape)},
    })


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
