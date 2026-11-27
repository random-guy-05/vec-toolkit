"""Toolkit 007: detect where a proxy saturates: the local real-points-per-proxy-point gain
around each candidate, estimated from anchors with a local line over the nearest anchors.

Proxies often flatten near the top (a ceiling) exactly where finalists live. There a small
proxy difference corresponds to a large real difference, and the proxy's own noise swamps
real gaps. The tool reports dy/dx near each candidate, the implied real-score noise
(proxy noise * dy/dx), and flags candidates in the flat region.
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


def local_gain(x_anchor, y_anchor, x_at, k=7):
    """Least-squares slope dy/dx of real on proxy over the k anchors nearest to x_at (in proxy)."""
    x = np.asarray(x_anchor, float)
    y = np.asarray(y_anchor, float)
    k = min(k, len(x))
    idx = np.argsort(np.abs(x - x_at), kind="stable")[:k]
    X = np.column_stack([np.ones(k), x[idx]])
    c, *_ = np.linalg.lstsq(X, y[idx], rcond=None)
    return float(c[1])


def global_gain(x_anchor, y_anchor):
    X = np.column_stack([np.ones(len(x_anchor)), x_anchor])
    c, *_ = np.linalg.lstsq(X, np.asarray(y_anchor, float), rcond=None)
    return float(c[1])


def saturation_report(x_anchor, y_anchor, x_candidates, proxy_noise_sd, k=7, ratio=2.5):
    """Flag a candidate when its local gain exceeds ratio x the global (all-anchor) gain."""
    x = np.asarray(x_anchor, float)
    g0 = global_gain(x, y_anchor)
    rows = []
    for xc in np.asarray(x_candidates, float):
        g = local_gain(x, y_anchor, xc, k)
        rows.append({"proxy": float(xc), "local_gain": g, "implied_real_sd": abs(g) * proxy_noise_sd,
                     "saturated": bool(abs(g) > ratio * abs(g0))})
    return {"global_gain": g0, "k_nearest": k, "flag_ratio": ratio, "candidates": rows}


def proxy_of_real(y, cap=80.0, floor=40.0, y0=50.0, tau=10.0):
    """Synthetic proxy that rises with the real score and flattens toward a ceiling."""
    return cap - (cap - floor) * np.exp(-(y - y0) / tau)


def true_gain(y, cap=80.0, floor=40.0, y0=50.0, tau=10.0):
    """Analytic dy/dx for proxy_of_real (inverse of its derivative)."""
    return 1.0 / ((cap - floor) / tau * np.exp(-(y - y0) / tau))


def simulate(seed, n_anchors=20, noise=0.4):
    rng = np.random.default_rng(seed)
    y = rng.uniform(52, 92, n_anchors)
    x = proxy_of_real(y) + rng.normal(0, noise, n_anchors)
    cand_real = np.array([60.0, 70.0, 80.0, 88.0])
    cand_proxy = proxy_of_real(cand_real)
    rep = saturation_report(x, y, cand_proxy, noise)
    for r, yr in zip(rep["candidates"], cand_real):
        r["hidden_real"] = float(yr)
        r["analytic_gain"] = float(true_gain(yr))
    return rep


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    print(json.dumps(_clean({"seed": args.seed, "proxy_noise_sd": 0.4, **simulate(args.seed)}), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
