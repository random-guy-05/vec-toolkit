"""Toolkit 013: correct the optimism of the best-of-N pick on a local proxy (winner's curse)
with empirical-Bayes shrinkage, or by reporting the pick on an independent second proxy.

You score N variants with calibrated local estimates x_i = theta_i + e_i (e ~ N(0, s^2), s known
from LOO calibration error) and keep the top one. Its estimate is biased upward:
    E[x_max - theta_selected] = s^2 / sqrt(tau^2 + s^2) * e_N,
where tau is the true spread of the variants and e_N the expected maximum of N standard normals.
Shrinking every x toward the mean by tau^2 / (tau^2 + s^2), with tau^2 estimated as var(x) - s^2,
removes most of that bias. Scoring only the winner on an independent proxy removes it entirely.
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


def expected_max_std_normal(n, rng=None, draws=200000):
    rng = np.random.default_rng(0) if rng is None else rng
    return float(rng.standard_normal((draws, n)).max(1).mean()) if n > 1 else 0.0


def optimism_formula(n, tau, s, e_n=None):
    e_n = expected_max_std_normal(n) if e_n is None else e_n
    return s ** 2 / math.sqrt(tau ** 2 + s ** 2) * e_n


def eb_shrink(x, s):
    """Normal-normal empirical-Bayes posterior means for all variants."""
    x = np.asarray(x, float)
    m = x.mean()
    tau2 = max(x.var(ddof=1) - s ** 2, 0.0)
    return m + tau2 / (tau2 + s ** 2) * (x - m)


def one_round(rng, n, m, tau, s):
    theta = m + tau * rng.standard_normal(n)
    x = theta + s * rng.standard_normal(n)
    x2 = theta + s * rng.standard_normal(n)        # independent second proxy
    j = int(np.argmax(x))
    return {"naive": x[j], "eb": eb_shrink(x, s)[j], "holdout": x2[j], "true": theta[j],
            "picked_best": j == int(np.argmax(theta)), "regret": theta.max() - theta[j]}


def simulate(seed, ns=(2, 5, 10, 30), m=72.0, tau=1.0, s=1.5, reps=4000):
    rng = np.random.default_rng(seed)
    rows = []
    for n in ns:
        r = [one_round(rng, n, m, tau, s) for _ in range(reps)]
        bias = {k: float(np.mean([d[k] - d["true"] for d in r])) for k in ("naive", "eb", "holdout")}
        rows.append({"n_variants": n, "bias_naive": bias["naive"], "bias_eb_shrunk": bias["eb"],
                     "bias_independent_proxy": bias["holdout"],
                     "formula_naive_bias": optimism_formula(n, tau, s, expected_max_std_normal(n, rng, 50000)),
                     "p_picked_truly_best": float(np.mean([d["picked_best"] for d in r])),
                     "mean_regret": float(np.mean([d["regret"] for d in r]))})
    return rows


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    out = {"seed": args.seed, "true_spread_tau": 1.0, "proxy_error_s": 1.5, "rows": simulate(args.seed)}
    print(json.dumps(_clean(out), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
