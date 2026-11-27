"""Toolkit 004: jackknife+ prediction intervals for an anchor-calibrated score, a coverage
simulation against the naive in-sample interval, and a one-paragraph validation claim.

With 5-10 anchors, residuals of the fitted line are smaller than the errors you will make on
a new file. Jackknife+ (Barber, Candes, Ramdas, Tibshirani 2021) builds the interval from LOO
fits, so its coverage holds (>= 1 - 2 alpha in theory, close to 1 - alpha in practice).
"""
import argparse
import json
import math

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


def jackknife_plus(x, y, x_new, alpha=0.2):
    """Jackknife+ interval for the real score of a file with proxy x_new.
    Returns dict(point, lo, hi, guarantee_valid)."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    lo_vals, hi_vals = np.empty(n), np.empty(n)
    for i in range(n):
        k = np.arange(n) != i
        c = _fit(x[k], y[k])
        r = abs(y[i] - (c[0] + c[1] * x[i]))
        mu = c[0] + c[1] * x_new
        lo_vals[i], hi_vals[i] = mu - r, mu + r
    k_hi = math.ceil((1 - alpha) * (n + 1))
    k_lo = math.floor(alpha * (n + 1))
    valid = 1 <= k_lo and k_hi <= n
    k_hi, k_lo = min(max(k_hi, 1), n), min(max(k_lo, 1), n)
    c = _fit(x, y)
    return {"point": float(c[0] + c[1] * x_new), "lo": float(np.sort(lo_vals)[k_lo - 1]),
            "hi": float(np.sort(hi_vals)[k_hi - 1]), "guarantee_valid": bool(valid)}


def naive_interval(x, y, x_new, alpha=0.2):
    """Fit on all anchors, +/- the (1 - alpha) quantile of in-sample absolute residuals."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    c = _fit(x, y)
    q = np.quantile(np.abs(y - (c[0] + c[1] * x)), 1 - alpha)
    p = c[0] + c[1] * x_new
    return {"point": float(p), "lo": float(p - q), "hi": float(p + q)}


def _draw(rng, n, slope=1.6, noise=2.0):
    x = rng.uniform(30, 60, n + 1)
    y = 10 + slope * x + rng.normal(0, noise, n + 1)
    return x[:n], y[:n], x[n], y[n]


def coverage_simulation(rng, n=8, alpha=0.2, reps=400):
    hit_j, hit_n, w_j, w_n = 0, 0, [], []
    for _ in range(reps):
        x, y, xn, yn = _draw(rng, n)
        j = jackknife_plus(x, y, xn, alpha)
        v = naive_interval(x, y, xn, alpha)
        hit_j += j["lo"] <= yn <= j["hi"]
        hit_n += v["lo"] <= yn <= v["hi"]
        w_j.append(j["hi"] - j["lo"])
        w_n.append(v["hi"] - v["lo"])
    return {"n_anchors": n, "nominal": 1 - alpha, "coverage_jackknife_plus": hit_j / reps,
            "coverage_naive": hit_n / reps, "mean_width_jackknife_plus": float(np.mean(w_j)),
            "mean_width_naive": float(np.mean(w_n))}


def claim_report(x, y, x_new, alpha=0.2, simulated_coverage=None):
    """A short, checkable validation claim for a write-up."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    loo = []
    for i in range(len(x)):
        k = np.arange(len(x)) != i
        c = _fit(x[k], y[k])
        loo.append(abs(y[i] - (c[0] + c[1] * x[i])))
    iv = jackknife_plus(x, y, x_new, alpha)
    text = (f"Linear calibration on {len(x)} exactly known anchors; LOO MAE {np.mean(loo):.2f}, "
            f"LOO max error {np.max(loo):.2f}. Predicted real score {iv['point']:.2f}, "
            f"{100 * (1 - alpha):.0f}% jackknife+ interval [{iv['lo']:.2f}, {iv['hi']:.2f}] "
            f"(theory guarantees >= {100 * (1 - 2 * alpha):.0f}% coverage if anchors and file are exchangeable")
    if simulated_coverage is not None:
        text += f"; simulated coverage {100 * simulated_coverage:.0f}%"
    text += "). Not valid for a file unlike every anchor."
    return {"loo_mae": float(np.mean(loo)), "loo_max": float(np.max(loo)), "interval": iv, "claim": text}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--alpha", type=float, default=0.2)
    args = p.parse_args(argv)
    rng = np.random.default_rng(args.seed)
    sims = [coverage_simulation(rng, n, args.alpha) for n in (6, 8, 12)]
    x, y, xn, yn = _draw(rng, 8)
    rep = claim_report(x, y, xn, args.alpha, sims[1]["coverage_jackknife_plus"])
    rep["hidden_true_score"] = float(yn)
    print(json.dumps(_clean({"seed": args.seed, "coverage": sims, "example": rep}), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
