"""Toolkit 003: calibrate each metric separately and then aggregate, versus calibrating the
aggregate proxy directly.

The real board aggregates per-metric skill scores. A local proxy aggregate weights metrics
by how strongly each proxy responds (its slope), not by the board's weights. Calibrating the
aggregate in one step is then wrong for files whose metric profile differs from the anchors.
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


def _fit(x, y):
    X = np.column_stack([np.ones(len(x)), x])
    c, *_ = np.linalg.lstsq(X, y, rcond=None)
    return c


def loo_aggregate(Xp, Y, weights=None):
    """LOO predictions of the real aggregate from the proxy aggregate (one-step calibration).
    Xp, Y: (n_files, n_metrics) proxy and real per-metric scores."""
    w = np.full(Y.shape[1], 1 / Y.shape[1]) if weights is None else np.asarray(weights, float)
    xa, ya = Xp @ w, Y @ w
    n = len(ya)
    pred = np.empty(n)
    for i in range(n):
        k = np.arange(n) != i
        c = _fit(xa[k], ya[k])
        pred[i] = c[0] + c[1] * xa[i]
    return pred, ya


def loo_per_metric(Xp, Y, weights=None):
    """LOO predictions of the real aggregate from per-metric calibrations, then aggregated."""
    w = np.full(Y.shape[1], 1 / Y.shape[1]) if weights is None else np.asarray(weights, float)
    n, m = Y.shape
    P = np.empty((n, m))
    for j in range(m):
        for i in range(n):
            k = np.arange(n) != i
            c = _fit(Xp[k, j], Y[k, j])
            P[i, j] = c[0] + c[1] * Xp[i, j]
    return P @ w, Y @ w


def effective_proxy_weights(slopes, weights=None):
    """Share of the proxy aggregate's variation coming from each metric when the real metrics
    move by one point each: w_m * b_m / sum(w * b)."""
    b = np.asarray(slopes, float)
    w = np.full(b.size, 1 / b.size) if weights is None else np.asarray(weights, float)
    return w * b / np.sum(w * b)


def make_files(rng, n, slopes, intercepts, profile_sd=6.0, noise_sd=0.8):
    base = rng.uniform(58, 78, n)[:, None]
    Y = base + rng.normal(0, profile_sd, (n, len(slopes)))
    Xp = np.asarray(intercepts) + Y * np.asarray(slopes) + rng.normal(0, noise_sd, Y.shape)
    return Xp, Y


def simulate(seed, n=10, reps=30):
    rng = np.random.default_rng(seed)
    slopes = np.array([0.3, 1.6, 0.8, 0.5, 1.2])
    inter = np.array([40.0, -30.0, 10.0, 30.0, -5.0])
    out = {}
    for label, sl in (("unequal_slopes", slopes), ("equal_slopes", np.full(5, slopes.mean()))):
        agg, per = [], []
        for _ in range(reps):
            Xp, Y = make_files(rng, n, sl, inter)
            pa, ya = loo_aggregate(Xp, Y)
            pp, _ = loo_per_metric(Xp, Y)
            agg.append(np.mean(np.abs(pa - ya)))
            per.append(np.mean(np.abs(pp - ya)))
        out[label] = {"loo_mae_aggregate_calibration": float(np.mean(agg)),
                      "loo_mae_per_metric_calibration": float(np.mean(per)),
                      "effective_proxy_weights": effective_proxy_weights(sl).tolist()}
    return {"n_anchors": n, "metrics": 5, "board_weights": "equal", **out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    print(json.dumps(_clean({"seed": args.seed, **simulate(args.seed)}), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
