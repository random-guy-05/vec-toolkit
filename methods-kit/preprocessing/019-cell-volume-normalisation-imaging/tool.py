#!/usr/bin/env python3
"""Methods Kit 019: normalising imaging-based gene panels by cell volume.

In imaging-based spatial transcriptomics (MERFISH-style panels of a few hundred genes) the
number of transcripts counted in a cell grows with the cell's volume. Dividing by total counts,
the scRNA-seq default, is unreliable on a small targeted panel: a cell type that strongly
expresses a few panel markers has a large total for biological reasons. Dividing by the
segmented volume avoids that, but inherits every segmentation error and misses per-cell
detection differences. This item implements total-count, volume, fitted-power-of-volume and a
hybrid normaliser, and measures each against the known per-cell scale.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=3):
    return float(round(float(x), d))


def _geo_one(f):
    """Rescale positive factors to geometric mean 1."""
    f = np.asarray(f, float)
    return f / np.exp(np.log(f).mean())


def library_size_factors(X):
    """Total counts per cell (geometric mean 1)."""
    return _geo_one(X.sum(1))


def volume_factors(volume, b=1.0):
    """volume ** b (geometric mean 1). b = 1 assumes counts proportional to volume."""
    return _geo_one(np.asarray(volume, float) ** b)


def fit_volume_exponent(X, volume, labels):
    """Pooled within-type OLS slope of log(total counts) on log(volume).

    Centring both variables within each type stops differences in expression between types
    from leaking into the slope. With noisy volumes the slope is attenuated by the classical
    factor var(log V) / (var(log V) + var(error)) (regression dilution).
    """
    lt, lv = np.log(X.sum(1).astype(float)), np.log(np.asarray(volume, float))
    for t in np.unique(labels):
        m = labels == t
        lt[m] -= lt[m].mean()
        lv[m] -= lv[m].mean()
    return float((lt * lv).sum() / (lv * lv).sum())


def hybrid_factors(X, volume, labels, b=1.0):
    """Total counts within each type, rescaled so that each type's geometric mean matches volume**b.

    Within a type, totals track per-cell detection and size with little noise; between types,
    volume sets the scale so the composition of the panel does not.
    """
    lt, lv = np.log(X.sum(1).astype(float)), b * np.log(np.asarray(volume, float))
    out = lt.copy()
    for t in np.unique(labels):
        m = labels == t
        out[m] += (lv[m] - lt[m]).mean()
    return _geo_one(np.exp(out))


def evaluate(f, s_true, labels):
    """Log error of factors against the true per-cell scale, after removing a common constant.

    type_range_log: largest minus smallest type mean of the log error (0 = no bias between
    types). within_type_log_sd: pooled within-type sd of the log error.
    """
    e = np.log(f) - np.log(s_true)
    e -= e.mean()
    means = np.array([e[labels == t].mean() for t in np.unique(labels)])
    resid = np.concatenate([e[labels == t] - e[labels == t].mean() for t in np.unique(labels)])
    return {"type_range_log": float(means.max() - means.min()), "within_type_log_sd": float(resid.std())}


def simulate(seed, n_cells=1500, n_genes=150, vol_log_sd=0.35, eff_sd=0.15, vol_error_sd=0.0, b=1.0):
    """Counts ~ Poisson(efficiency * volume**b * concentration[type]).

    Types A, B, C have median volumes 1.0, 2.0 and 0.7 (arbitrary units). Type C expresses
    10 panel genes 20-fold, so its total per unit volume is much higher. Gene 0 is a
    housekeeping gene with the same concentration in every type. The measured volume carries
    log-normal segmentation error with sd `vol_error_sd`.
    Returns dict with X, volume (measured), volume_true, s_true (= efficiency * volume**b),
    labels and conc (type x gene concentrations).
    """
    rng = np.random.default_rng(seed)
    labels = rng.choice(3, n_cells, p=[0.45, 0.35, 0.20])
    vol_true = np.array([1.0, 2.0, 0.7])[labels] * np.exp(rng.normal(0, vol_log_sd, n_cells))
    eff = np.exp(rng.normal(0, eff_sd, n_cells))
    base = np.exp(rng.normal(np.log(0.6), 1.0, n_genes))
    conc = np.tile(base, (3, 1))
    for t in range(3):
        conc[t, 1 + 15 * t:16 + 15 * t] *= 4.0
    conc[2, 50:60] *= 20.0
    conc[:, 0] = 10.0
    s_true = eff * vol_true ** b
    X = rng.poisson(s_true[:, None] * conc[labels])
    volume = vol_true * np.exp(rng.normal(0, vol_error_sd, n_cells))
    return {"X": X, "volume": volume, "volume_true": vol_true, "s_true": s_true, "labels": labels, "conc": conc}


def predicted_bias(sim, b=1.0):
    """Closed-form expected type ranges for no normalisation and for total counts."""
    lab, conc = sim["labels"], sim["conc"]
    types = np.unique(lab)
    none = np.array([b * np.log(sim["volume_true"][lab == t]).mean() for t in types])
    total = np.log(conc.sum(1))[types]
    return {"none": float(np.ptp(-none)), "total_counts": float(np.ptp(total))}


def compare(sim):
    X, V, lab, s = sim["X"], sim["volume"], sim["labels"], sim["s_true"]
    b_hat = fit_volume_exponent(X, V, lab)
    methods = {"none": np.ones(len(X)), "total_counts": library_size_factors(X), "volume": volume_factors(V),
               "volume_fitted_power": volume_factors(V, b_hat), "hybrid": hybrid_factors(X, V, lab)}
    res = {k: {kk: _r(vv) for kk, vv in evaluate(f, s, lab).items()} for k, f in methods.items()}
    hk = {}
    for k, f in methods.items():                       # housekeeping gene: equal concentration in all types
        m = [np.mean(X[lab == t, 0] / f[lab == t]) for t in np.unique(lab)]
        hk[k] = _r(np.log(max(m) / min(m)))
    return b_hat, res, hk


def run_demo(seed=7):
    tissue_seed = int(np.random.default_rng(seed).integers(1 << 31))
    out = {"item": "019-cell-volume-normalisation-imaging", "seed": seed, "cells": 1500, "panel_genes": 150,
           "true_volume_exponent": 1.0, "within_type_log_volume_sd": 0.35, "efficiency_log_sd": 0.15}
    for name, err in (("exact_volume", 0.0), ("noisy_segmentation", 0.25)):
        sim = simulate(tissue_seed, vol_error_sd=err)        # same cells and counts, only the volume error differs
        b_hat, res, hk = compare(sim)
        pred = predicted_bias(sim)
        out[name] = {"volume_error_log_sd": err,
                     "fitted_exponent": _r(b_hat),
                     "predicted_exponent_after_dilution": _r(0.35 ** 2 / (0.35 ** 2 + err ** 2)),
                     "predicted_type_range_log": {k: _r(v) for k, v in pred.items()},
                     "predicted_volume_within_sd": _r(np.sqrt(0.15 ** 2 + err ** 2)),
                     "factor_error": res,
                     "housekeeping_type_ratio_log": hk}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
