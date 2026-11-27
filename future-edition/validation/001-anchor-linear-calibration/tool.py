"""Toolkit 001: per-metric linear calibration of a local proxy onto real board scores,
with leave-one-out (LOO) error reporting.

An "anchor" is a file whose real board score is known exactly. With a handful of anchors
you fit real = a + b * proxy per metric and report the LOO error, which is the honest
estimate of how wrong a prediction for a new file will be.
"""
import argparse
import json

import numpy as np


def _clean(o, nd=4):
    if isinstance(o, dict):
        return {k: _clean(v, nd) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v, nd) for v in o]
    if isinstance(o, np.ndarray):
        return _clean(o.tolist(), nd)
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (int, np.integer)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return round(float(o), nd)
    return o


def _design(x):
    x = np.asarray(x, float)
    return np.column_stack([np.ones_like(x), x])


def fit_linear(x, y):
    """Least-squares fit y = a + b x. Returns (a, b)."""
    coef, *_ = np.linalg.lstsq(_design(x), np.asarray(y, float), rcond=None)
    return float(coef[0]), float(coef[1])


def loo_predictions(x, y):
    """LOO predictions by explicit refitting without each anchor."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    out = np.empty(n)
    for i in range(n):
        keep = np.arange(n) != i
        a, b = fit_linear(x[keep], y[keep])
        out[i] = a + b * x[i]
    return out


def press_residuals(x, y):
    """Closed-form LOO residuals e_i / (1 - h_ii) (PRESS). Equal to y - loo_predictions."""
    X = _design(x)
    y = np.asarray(y, float)
    H = X @ np.linalg.pinv(X.T @ X) @ X.T
    e = y - H @ y
    return e / (1.0 - np.diag(H))


def calibrate(x_anchor, y_anchor, x_new=None):
    """Fit one metric's map and report LOO error. x = local proxy, y = real board score."""
    x = np.asarray(x_anchor, float)
    y = np.asarray(y_anchor, float)
    if len(x) < 3:
        raise ValueError("need at least 3 anchors for a line plus a LOO error")
    a, b = fit_linear(x, y)
    loo = loo_predictions(x, y)
    res = {
        "n_anchors": len(x),
        "intercept": a,
        "slope": b,
        "raw_mae": float(np.mean(np.abs(x - y))),
        "in_sample_mae": float(np.mean(np.abs(y - (a + b * x)))),
        "loo_mae": float(np.mean(np.abs(y - loo))),
        "loo_max_abs_error": float(np.max(np.abs(y - loo))),
    }
    if x_new is not None:
        res["predictions"] = (a + b * np.asarray(x_new, float)).tolist()
    return res


# Synthetic proxies: proxy = a + b * real + file-specific mismatch (sd)
METRICS = {
    "de_score": (30.0, 0.55, 1.2),
    "mmd": (-20.0, 1.35, 2.5),
    "variogram": (12.0, 0.80, 1.0),
    "neighbourhood": (45.0, 0.35, 0.8),
}


def simulate(seed, n_anchors=8, n_candidates=3):
    rng = np.random.default_rng(seed)
    out = {}
    for name, (a, b, sd) in METRICS.items():
        y = rng.uniform(55, 85, n_anchors + n_candidates)
        x = a + b * y + rng.normal(0, sd, y.size)
        cal = calibrate(x[:n_anchors], y[:n_anchors], x[n_anchors:])
        pred = np.array(cal.pop("predictions"))
        cal["candidate_abs_error_mean"] = float(np.mean(np.abs(pred - y[n_anchors:])))
        cal["candidate_raw_abs_error_mean"] = float(np.mean(np.abs(x[n_anchors:] - y[n_anchors:])))
        out[name] = cal
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--anchors", type=int, default=8)
    args = p.parse_args(argv)
    res = {"seed": args.seed, "n_anchors": args.anchors, "metrics": simulate(args.seed, args.anchors)}
    print(json.dumps(_clean(res), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
