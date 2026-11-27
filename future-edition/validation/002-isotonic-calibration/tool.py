"""Toolkit 002: isotonic (monotone) calibration of a proxy onto real scores, compared with
a straight line by leave-one-out error, for few and many anchors.

A proxy is usually monotone in the real score but not linear (it saturates, or has a knee).
Isotonic regression (pool-adjacent-violators) fits any monotone shape, but it needs more
anchors and cannot extrapolate past the anchor range.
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


def pava(y, w=None):
    """Pool-adjacent-violators: least-squares non-decreasing fit to y (in given order)."""
    y = np.asarray(y, float)
    w = np.ones_like(y) if w is None else np.asarray(w, float)
    vals, wts, cnts = [], [], []
    for yi, wi in zip(y, w):
        vals.append(yi)
        wts.append(wi)
        cnts.append(1)
        while len(vals) > 1 and vals[-2] > vals[-1]:
            wsum = wts[-2] + wts[-1]
            v = (vals[-2] * wts[-2] + vals[-1] * wts[-1]) / wsum
            c = cnts[-2] + cnts[-1]
            vals[-2:] = [v]
            wts[-2:] = [wsum]
            cnts[-2:] = [c]
    return np.repeat(vals, cnts)


def fit_isotonic(x, y):
    """Returns (knots_x, fitted_y) for a non-decreasing map, ties in x pooled first."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    ux, inv = np.unique(x, return_inverse=True)
    sums = np.bincount(inv, weights=y)
    cnt = np.bincount(inv).astype(float)
    return ux, pava(sums / cnt, cnt)


def predict_isotonic(model, x_new):
    """Linear interpolation between knots; flat (no) extrapolation outside the anchor range."""
    kx, ky = model
    return np.interp(np.asarray(x_new, float), kx, ky)


def fit_linear(x, y):
    X = np.column_stack([np.ones(len(x)), x])
    c, *_ = np.linalg.lstsq(X, np.asarray(y, float), rcond=None)
    return c


def loo_mae(x, y, kind):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    err = []
    for i in range(len(x)):
        k = np.arange(len(x)) != i
        if kind == "linear":
            c = fit_linear(x[k], y[k])
            p = c[0] + c[1] * x[i]
        else:
            p = predict_isotonic(fit_isotonic(x[k], y[k]), x[i])
        err.append(abs(float(p) - y[i]))
    return float(np.mean(err))


def saturating_truth(x, scale=12.0):
    """Real score as a concave function of the proxy on [20, 70], spanning 50 -> 95.
    Small scale = strong curvature (sharp knee), large scale = nearly linear."""
    return 50 + 45 * (1 - np.exp(-(x - 20) / scale)) / (1 - np.exp(-50 / scale))


def simulate(seed, sizes=(6, 12, 24, 48), reps=40, noise=1.5, scale=12.0):
    rng = np.random.default_rng(seed)
    rows = []
    for n in sizes:
        lin, iso = [], []
        for _ in range(reps):
            x = rng.uniform(20, 70, n)
            y = saturating_truth(x, scale) + rng.normal(0, noise, n)
            lin.append(loo_mae(x, y, "linear"))
            iso.append(loo_mae(x, y, "isotonic"))
        rows.append({"n_anchors": n, "loo_mae_linear": float(np.mean(lin)),
                     "loo_mae_isotonic": float(np.mean(iso)),
                     "isotonic_wins_fraction": float(np.mean(np.array(iso) < np.array(lin)))})
    return rows


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    res = {"seed": args.seed,
           "truth": "real = 50 + 45 (1 - exp(-(proxy - 20)/s)) / (1 - exp(-50/s)) + N(0, 1.5^2), proxy in [20, 70]",
           "strong_curvature_s12": simulate(args.seed, scale=12.0),
           "mild_curvature_s40": simulate(args.seed + 1, scale=40.0)}
    print(json.dumps(_clean(res), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
