"""Toolkit 181: a first submission, end to end, on a synthetic embryo.

Everything here is a TOY. The "challenge", the baselines and the score are
invented to teach the workflow (load -> baseline -> self-check -> local
score -> save). The official data formats, limits and metrics are defined on
virtualembryo.ai/challenge and in veckit; check those, not this file.
"""
import argparse
import json
import os

import numpy as np

TYPE_NAMES = ["typeA", "typeB", "typeC"]
COMP0 = np.array([0.6, 0.3, 0.1])        # toy composition at stage 1
COMP_SLOPE = np.array([-0.12, 0.04, 0.08])  # per stage unit


def _r(x, d=4):
    return float(round(float(x), d))


def expected_composition(stage):
    p = COMP0 + COMP_SLOPE * (stage - 1.0)
    p = np.clip(p, 1e-6, None)
    return p / p.sum()


def make_toy_challenge(seed, n_cells=1000, n_genes=40):
    """Two training stages (1, 2) and a hidden toy truth at stage 3."""
    rng = np.random.default_rng(seed)
    k = len(TYPE_NAMES)
    profiles = np.exp(rng.normal(0.0, 1.0, (k, n_genes)) + 0.5)
    drift = rng.normal(0.0, 0.3, (k, n_genes))

    def sample(stage, n):
        labels = rng.choice(k, size=n, p=expected_composition(stage))
        mu = profiles[labels] * np.exp(drift[labels] * (stage - 1.0))
        lib = rng.lognormal(0.0, 0.3, n)[:, None]
        return rng.poisson(mu * lib).astype(np.int64), labels

    train = {1.0: sample(1.0, n_cells), 2.0: sample(2.0, n_cells)}
    truth = sample(3.0, n_cells)
    return {
        "train_stages": [1.0, 2.0],
        "target_stage": 3.0,
        "train": train,
        "truth": truth,  # hidden in a real challenge; used only for the toy score
        "gene_names": [f"g{i:03d}" for i in range(n_genes)],
        "cell_limit": 1500,
    }


def baseline_copy_last(ch):
    X, labels = ch["train"][ch["train_stages"][-1]]
    return X.copy(), labels.copy()


def baseline_trend(ch, rng, n_cells=None):
    """Extrapolate type fractions and per-type gene means linearly in stage.

    Donor cells are drawn from the last training stage within each type; each
    new cell keeps its donor's sequencing depth and gets fresh Poisson counts
    around the extrapolated per-type gene means.
    """
    s1, s2 = ch["train_stages"]
    X1, l1 = ch["train"][s1]
    X2, l2 = ch["train"][s2]
    k = len(TYPE_NAMES)
    n = n_cells or X2.shape[0]
    f1 = np.bincount(l1, minlength=k) / len(l1)
    f2 = np.bincount(l2, minlength=k) / len(l2)
    step = (ch["target_stage"] - s2) / (s2 - s1)
    f3 = np.clip(f2 + step * (f2 - f1), 0.0, None)
    f3 = f3 / f3.sum()
    counts = rng.multinomial(n, f3)
    out_X, out_l = [], []
    for t in range(k):
        if counts[t] == 0:
            continue
        m1 = X1[l1 == t].mean(0) + 0.1
        m2 = X2[l2 == t].mean(0) + 0.1
        m3 = m2 * (m2 / m1) ** step
        pool = np.flatnonzero(l2 == t)
        pick = rng.choice(pool, size=counts[t], replace=True)
        lib = X2[pick].sum(1, keepdims=True)
        size = lib / max(X2[pool].sum(1).mean(), 1.0)  # keep each donor cell's depth
        out_X.append(rng.poisson(m3 * size))
        out_l.append(np.full(counts[t], t))
    return np.vstack(out_X).astype(np.int64), np.concatenate(out_l)


def check_prediction(X, n_genes, cell_limit):
    """Cheap self-checks before you save anything (not an official validator)."""
    X = np.asarray(X)
    ok2d = X.ndim == 2
    checks = {
        "is_2d": bool(ok2d),
        "gene_count_matches": bool(ok2d and X.shape[1] == n_genes),
        "all_finite": bool(np.all(np.isfinite(X))) if X.dtype.kind == "f" else True,
        "non_negative": bool(np.all(np.nan_to_num(X, nan=0.0) >= 0)),
        "integer_valued": bool(np.all(np.nan_to_num(X) == np.round(np.nan_to_num(X)))),
        "within_cell_limit": bool(ok2d and X.shape[0] <= cell_limit),
        "no_empty_cells": bool(ok2d and np.all(np.nan_to_num(X).sum(1) > 0)),
    }
    checks["all_pass"] = all(checks.values())
    return checks


def toy_distance(Xa, Xb):
    """Toy distance: per-gene mean and sd of log1p(counts per 1e3)."""
    def summ(X):
        X = np.asarray(X, float)
        lib = X.sum(1, keepdims=True)
        L = np.log1p(1e3 * X / np.maximum(lib, 1.0))
        return L.mean(0), L.std(0)
    ma, sa = summ(Xa)
    mb, sb = summ(Xb)
    return float(np.sqrt(np.mean((ma - mb) ** 2) + np.mean((sa - sb) ** 2)))


def toy_skill(d, d_floor, d_ceiling):
    """50 at the floor, 100 at the ceiling (linear; toy, unclipped)."""
    return 50.0 + 50.0 * (d_floor - d) / (d_floor - d_ceiling)


def toy_score_setup(ch, rng):
    """Split the toy truth in halves; floor = copy of the FIRST stage."""
    X, _ = ch["truth"]
    idx = rng.permutation(X.shape[0])
    half_a, half_b = X[idx[: len(idx) // 2]], X[idx[len(idx) // 2:]]
    d_ceiling = toy_distance(half_a, half_b)
    d_floor = toy_distance(ch["train"][ch["train_stages"][0]][0], half_b)
    return half_a, half_b, d_floor, d_ceiling


def save_bundle(path, X, gene_names, stage):
    np.savez_compressed(path, X=np.asarray(X, dtype=np.int32),
                        gene_names=np.array(gene_names), stage=np.array(stage))
    return path


def composition_error(labels, stage):
    k = len(TYPE_NAMES)
    f = np.bincount(labels, minlength=k) / len(labels)
    return float(np.abs(f - expected_composition(stage)).sum())


def run(seed, out=None):
    ch = make_toy_challenge(seed)
    rng = np.random.default_rng(seed + 1000)
    n_genes = len(ch["gene_names"])
    preds = {"copy_last": baseline_copy_last(ch), "trend": baseline_trend(ch, rng)}
    half_a, half_b, d_floor, d_ceiling = toy_score_setup(ch, rng)
    report = {}
    for name, (X, lab) in preds.items():
        d = toy_distance(X, half_b)
        report[name] = {
            "n_cells": int(X.shape[0]),
            "checks_all_pass": check_prediction(X, n_genes, ch["cell_limit"])["all_pass"],
            "composition_L1_error": _r(composition_error(lab, ch["target_stage"])),
            "toy_distance": _r(d),
            "toy_skill": _r(toy_skill(d, d_floor, d_ceiling), 2),
        }
    bad = preds["trend"][0].astype(float)
    bad[0, 0] = np.nan
    broken = check_prediction(bad, n_genes, ch["cell_limit"])
    saved = None
    if out:
        saved = save_bundle(out, preds["trend"][0], ch["gene_names"], ch["target_stage"])
    return {
        "seed": seed,
        "step1_data": {"train_stages": ch["train_stages"], "target_stage": ch["target_stage"],
                       "cells_per_stage": int(ch["train"][1.0][0].shape[0]), "genes": n_genes},
        "step3_score_anchors": {"floor_distance(copy_first_stage)": _r(d_floor),
                                "ceiling_distance(split_half)": _r(d_ceiling)},
        "step2_4_baselines": report,
        "step3_broken_file_checks": {k: v for k, v in broken.items() if not v},
        "step5_saved": saved,
        "note": "toy challenge and toy score; see the official site for real formats and metrics",
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", default=None, help="optional .npz path for the trend prediction")
    a = ap.parse_args(argv)
    print(json.dumps(run(a.seed, a.out), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
