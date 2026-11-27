"""Toolkit 152: which interval to report from 3-8 seeds? A coverage harness.

Reruns of a stochastic method (seeds, subsamples) are expensive, so people
report 3-5 of them. At that size the normal-z interval and the percentile
bootstrap both undercover badly; min-max ranges cover the mean only
1 - 2^(1-n) of the time for symmetric noise. This item measures actual
coverage of any interval procedure by simulation, and shows the t interval
is the one that holds up for small n (for roughly symmetric noise).
"""
import argparse
import json
import functools
import math

import numpy as np


def _betacf(a, b, x, itmax=300, eps=3e-14):
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
    h = d
    for m in range(1, itmax + 1):
        m2 = 2 * m
        for aa in (m * (b - m) * x / ((qam + m2) * (a + m2)),
                   -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))):
            d = 1.0 + aa * d
            d = 1.0 / (d if abs(d) > 1e-300 else 1e-300)
            c = 1.0 + aa / c if abs(c) > 1e-300 else 1e300
            delta = d * c
            h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def _betainc(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                     + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


@functools.lru_cache(maxsize=None)
def t_crit(level, df):
    """Two-sided critical value of Student t (bisection on the tail probability)."""
    alpha = 1 - level
    lo, hi = 0.0, 1e4
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if _betainc(df / 2.0, 0.5, df / (df + mid * mid)) > alpha:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def z_interval(x, rng=None, level=0.95):
    h = 1.959963985 * x.std(ddof=1) / math.sqrt(x.size)
    return x.mean() - h, x.mean() + h


def t_interval(x, rng=None, level=0.95):
    h = t_crit(level, x.size - 1) * x.std(ddof=1) / math.sqrt(x.size)
    return x.mean() - h, x.mean() + h


def percentile_bootstrap(x, rng, level=0.95, n_boot=500):
    m = x[rng.integers(0, x.size, (n_boot, x.size))].mean(1)
    lo, hi = np.quantile(m, [(1 - level) / 2, (1 + level) / 2])
    return lo, hi


def min_max(x, rng=None, level=None):
    return x.min(), x.max()


METHODS = {"z_interval": z_interval, "t_interval": t_interval,
           "percentile_bootstrap": percentile_bootstrap, "min_max_range": min_max}


def coverage(ci_fn, sampler, true_mean, n, reps, rng):
    """Fraction of `reps` simulated samples of size n whose interval covers true_mean,
    plus mean interval width. sampler(rng, n) -> array."""
    hit, width = 0, 0.0
    for _ in range(reps):
        lo, hi = ci_fn(sampler(rng, n), rng)
        hit += lo <= true_mean <= hi
        width += hi - lo
    return hit / reps, width / reps


SAMPLERS = {
    # score noise across seeds, mean 0
    "normal": (lambda rng, n: rng.normal(0, 1, n), 0.0),
    "right_skewed_lognormal": (lambda rng, n: rng.lognormal(0, 0.8, n) - math.exp(0.32), 0.0),
}


def demo(seed=7, ns=(3, 5, 8, 20), reps=1500):
    rng = np.random.default_rng(seed)
    out = {"nominal": 0.95, "reps": reps, "coverage": {}}
    for sname, (sampler, mu) in SAMPLERS.items():
        out["coverage"][sname] = {
            m: {str(n): round(coverage(fn, sampler, mu, n, reps, rng)[0], 4) for n in ns}
            for m, fn in METHODS.items()}
    out["t_crit_95"] = {str(n): round(t_crit(0.95, n - 1), 3) for n in ns}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
