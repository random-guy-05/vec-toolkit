"""Toolkit 149: is your test calibrated? Diagnostics for a vector of null p-values.

Before trusting a DE pipeline, run it on data where nothing changed (label
shuffles, split-halves of one condition) and check the p-values. This item
reports the genomic-control inflation factor lambda_GC, a Kolmogorov-Smirnov
test against Uniform(0,1), observed/expected tail ratios and QQ points, and
gives a one-word verdict.
"""
import argparse
import json
import math

import numpy as np

_erfc = np.vectorize(math.erfc, otypes=[float])
_A = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
      1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
_B = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
      6.680131188771972e+01, -1.328068155288572e+01]
_C = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
      -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
_D = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
      3.754408661907416e+00]
CHI2_1_MEDIAN = 0.45493642311957283


def norm_ppf(q):
    """Standard normal quantile (Acklam's approximation + one Halley step)."""
    q = np.clip(np.asarray(q, dtype=float), 1e-300, 1 - 1e-16)
    x = np.empty_like(q)
    lo, hi = q < 0.02425, q > 1 - 0.02425
    mid = ~(lo | hi)
    r = q[mid] - 0.5
    s = r * r
    x[mid] = (((((_A[0] * s + _A[1]) * s + _A[2]) * s + _A[3]) * s + _A[4]) * s + _A[5]) * r / \
             (((((_B[0] * s + _B[1]) * s + _B[2]) * s + _B[3]) * s + _B[4]) * s + 1)
    for m, sign, qq in ((lo, 1.0, q[lo]), (hi, -1.0, 1 - q[hi])):
        t = np.sqrt(-2 * np.log(qq))
        x[m] = sign * (((((_C[0] * t + _C[1]) * t + _C[2]) * t + _C[3]) * t + _C[4]) * t + _C[5]) / \
               ((((_D[0] * t + _D[1]) * t + _D[2]) * t + _D[3]) * t + 1)
    e = 0.5 * _erfc(-x / math.sqrt(2)) - q
    u = e * math.sqrt(2 * math.pi) * np.exp(x * x / 2)
    return x - u / (1 + x * u / 2)


def lambda_gc(p):
    """median chi2_1 statistic implied by two-sided p, divided by its null median."""
    z = norm_ppf(np.asarray(p, float) / 2.0)
    return float(np.median(z * z) / CHI2_1_MEDIAN)


def kolmogorov_sf(lam):
    k = np.arange(1, 101)
    return float(np.clip(2 * np.sum((-1.0) ** (k - 1) * np.exp(-2 * k * k * lam * lam)), 0, 1))


def ks_uniform(p):
    """One-sample KS test against U(0,1) with Stephens' small-n correction."""
    s = np.sort(np.asarray(p, float))
    n = s.size
    i = np.arange(1, n + 1)
    d = float(max(np.max(i / n - s), np.max(s - (i - 1) / n)))
    sq = math.sqrt(n)
    return d, kolmogorov_sf((sq + 0.12 + 0.11 / sq) * d)


def calibration_report(p, thresholds=(0.05, 0.01, 0.001)):
    p = np.asarray(p, float)
    lam = lambda_gc(p)
    d, ks_p = ks_uniform(p)
    ratios = {str(t): round(float(np.mean(p <= t) / t), 3) for t in thresholds}
    qs = np.array([0.5, 0.1, 0.01, 0.001])
    qq = {str(q): round(float(np.quantile(p, q)), 5) for q in qs}
    if lam > 1.1:
        verdict = "inflated"
    elif lam < 0.9:
        verdict = "deflated"
    elif ks_p < 0.001:
        verdict = "non-uniform (signal or discreteness)"
    else:
        verdict = "calibrated"
    return {"lambda_gc": round(lam, 4), "ks_d": round(d, 4), "ks_p": round(ks_p, 6),
            "observed_over_expected_tail": ratios, "quantiles": qq, "verdict": verdict}


def generators(rng, m=5000):
    z = rng.normal(size=m)
    p_from_z = lambda zz: np.minimum(1.0, _erfc(np.abs(zz) / math.sqrt(2)))
    # discrete: Monte Carlo permutation p with B=19 has support {1/20, ..., 1}
    discrete = (1 + rng.binomial(19, rng.random(m))) / 20.0
    mix = z.copy()
    mix[: m // 20] += 3.0
    return {
        "calibrated_null": p_from_z(z),
        "inflated_sd_1.4": p_from_z(1.4 * rng.normal(size=m)),
        "deflated_sd_0.7": p_from_z(0.7 * rng.normal(size=m)),
        "discrete_perm_B19": discrete,
        "null_plus_5pct_signal": p_from_z(mix),
    }


def demo(seed=7):
    rng = np.random.default_rng(seed)
    return {name: calibration_report(p) for name, p in generators(rng).items()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
