"""Toolkit 006: the resolution of a proxy in real-score points: the smallest real gap the
proxy orders correctly 90% of the time, estimated from anchors.

If proxy = a + b * real + e with file-specific mismatch e ~ N(0, s^2), two files whose real
scores differ by g are ordered correctly with probability Phi(|b| g / (s sqrt 2)). The gap at
which this reaches 90% is Delta90 = 1.2816 * sqrt(2) * s / |b|. Differences between your own
candidates smaller than Delta90 are close to coin flips on the real board.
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


def norm_cdf(z):
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def norm_ppf(p, lo=-10.0, hi=10.0):
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if norm_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def model_concordance(gap, slope, noise_sd):
    return norm_cdf(abs(slope) * abs(gap) / (noise_sd * math.sqrt(2.0)))


def resolution(slope, noise_sd, p=0.9):
    return norm_ppf(p) * math.sqrt(2.0) * noise_sd / abs(slope)


def estimate_from_anchors(real, proxy, p=0.9):
    """Fit proxy = a + b real on anchors; s = residual sd (ddof 2); return b, s, Delta_p."""
    real = np.asarray(real, float)
    proxy = np.asarray(proxy, float)
    X = np.column_stack([np.ones_like(real), real])
    c, *_ = np.linalg.lstsq(X, proxy, rcond=None)
    s = math.sqrt(np.sum((proxy - X @ c) ** 2) / (len(real) - 2))
    return {"slope": float(c[1]), "noise_sd": s, "delta": resolution(c[1], s, p)}


def concordance_by_gap(real, proxy, edges):
    real = np.asarray(real, float)
    proxy = np.asarray(proxy, float)
    i, j = np.triu_indices(len(real), 1)
    gap = np.abs(real[i] - real[j])
    ok = np.sign(proxy[i] - proxy[j]) == np.sign(real[i] - real[j])
    rows = []
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (gap >= lo) & (gap < hi)
        if m.sum():
            rows.append({"gap_lo": lo, "gap_hi": hi, "pairs": int(m.sum()), "concordance": float(ok[m].mean())})
    return rows


def simulate(seed, slope=0.6, noise_sd=1.2, n_anchors=10, n_pool=300):
    rng = np.random.default_rng(seed)
    real_a = rng.uniform(55, 85, n_anchors)
    proxy_a = 20 + slope * real_a + rng.normal(0, noise_sd, n_anchors)
    est = estimate_from_anchors(real_a, proxy_a)
    real_p = rng.uniform(55, 85, n_pool)
    proxy_p = 20 + slope * real_p + rng.normal(0, noise_sd, n_pool)
    edges = [0, 1, 2, 3, 4, 6, 8, 12]
    table = concordance_by_gap(real_p, proxy_p, edges)
    for r in table:
        r["model"] = model_concordance(0.5 * (r["gap_lo"] + r["gap_hi"]), slope, noise_sd)
    return {"true_slope": slope, "true_noise_sd": noise_sd, "true_delta90": resolution(slope, noise_sd),
            "estimated_from_anchors": {"n_anchors": n_anchors, **est},
            "pool_check": table}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    print(json.dumps(_clean({"seed": args.seed, **simulate(args.seed)}), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
