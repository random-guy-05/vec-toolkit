"""Identify what state an expression matrix is in: raw counts, total-normalised, log1p, log2p,
log of normalised values, z-scored, or an unrecognised continuous output.

Uses exact signatures, not heuristics on magnitude: integer-ness (with a dtype-aware
tolerance), constant row sums, integer-ness or constant row sums after expm1 / 2^x - 1,
negatives and per-gene centring. Reports the inferred normalisation target. It only
identifies the state; whether the scorer expects that state is a question for the official
rules. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _int_frac(v, x_for_tol=None, eps=0.0):
    v = np.asarray(v, dtype=np.float64)
    nz = v != 0
    if not nz.any():
        return 1.0
    v = v[nz]
    # float rounding of x (relative eps/2) moves expm1(x) by about (1+v)*x*eps/2; allow 4x that
    tol = 1e-6 + 2 * eps * (1 + np.abs(v)) * (1 + (np.asarray(x_for_tol)[nz] if x_for_tol is not None else 0))
    informative = tol < 0.05          # a random value lands within 0.05 of an integer only 10% of the time
    if informative.sum() < min(30, v.size):
        return float("nan")
    return float((np.abs(v - np.round(v))[informative] <= tol[informative]).mean())


def _cv(v):
    v = np.asarray(v, dtype=np.float64)
    m = v.mean()
    return float(v.std() / m) if m > 0 else float("inf")


def detect_state(X, *, int_thresh=0.999, cv_thresh=1e-3):
    X = np.asarray(X)
    eps = float(np.finfo(X.dtype).eps) if X.dtype.kind == "f" else 0.0
    Xd = X.astype(np.float64)
    feats = {"dtype": X.dtype.name, "min": float(Xd.min()), "max": float(Xd.max())}
    if not np.isfinite(Xd).all():
        return {"state": "non_finite", "target_sum": None, "features": feats}
    if Xd.min() < 0:
        mu, sd = Xd.mean(0), Xd.std(0)
        z = bool(np.all(np.abs(mu) < 1e-3) and np.all(np.abs(sd[sd > 0] - 1) < 1e-2))
        return {"state": "z_scored" if z else "has_negatives", "target_sum": None, "features": feats}
    feats["int_frac"] = _int_frac(Xd, eps=eps)
    rs = Xd.sum(1)
    feats["row_sum_cv"] = _cv(rs)
    if feats["int_frac"] >= int_thresh:
        return {"state": "raw_counts", "target_sum": None, "features": feats}
    if feats["row_sum_cv"] < cv_thresh:
        return {"state": "normalised_total", "target_sum": float(np.median(rs)), "features": feats}
    if Xd.max() < 60:
        for name, inv in (("log1p", np.expm1), ("log2p", lambda a: np.exp2(a) - 1), ("log10p", lambda a: 10 ** a - 1)):
            E = inv(Xd)
            fi = _int_frac(E, x_for_tol=Xd, eps=eps)
            cv = _cv(E.sum(1))
            feats[f"{name}_int_frac"], feats[f"{name}_row_sum_cv"] = fi, cv
            if fi == fi and fi >= int_thresh:
                return {"state": f"{name}_counts", "target_sum": None, "features": feats}
            if cv < cv_thresh:
                return {"state": f"{name}_normalised", "target_sum": float(np.median(E.sum(1))), "features": feats}
    return {"state": "unrecognised_continuous", "target_sum": None, "features": feats}


def make_states(rng, n=400, g=200, target=1e4):
    mu = rng.lognormal(-0.5, 1.4, g)
    size = rng.lognormal(0, 0.4, n)[:, None]
    C = rng.poisson(mu * size)
    C[:, 0] += 1
    C = C.astype(np.float64)
    norm = C / C.sum(1, keepdims=True) * target
    lg = np.log1p(norm)
    z = (lg - lg.mean(0)) / np.where(lg.std(0) > 0, lg.std(0), 1)
    z[:, lg.std(0) == 0] = 0
    model = rng.gamma(0.8, 1.5, (n, g))
    return {"raw_counts": C, "normalised_total": norm, "log1p_counts": np.log1p(C),
            "log1p_normalised": lg, "log2p_normalised": np.log2(norm + 1), "z_scored": z,
            "unrecognised_continuous": model}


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
    target = float(rng.choice([1e4, 1e6, 5e3]))
    rows = []
    for name, M in make_states(rng, target=target).items():
        for dt in (np.float64, np.float32):
            r = detect_state(M.astype(dt))
            rows.append({"true": name, "dtype": np.dtype(dt).name, "detected": r["state"],
                         "target_sum": r["target_sum"]})
    return _j({"seed": seed, "true_target_sum": target, "results": rows,
               "all_correct": all(r["true"] == r["detected"] for r in rows)})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
