"""Toolkit 150: compare two methods on the same seeds/truths with a paired analysis.

When methods A and B are scored on the same set of truth replicates (seeds,
held-out stages, specimens), most of the score variance is shared
difficulty. An unpaired test leaves that variance in; a paired test removes
it. This item gives paired t, an exact sign-flip test, an unpaired Welch
test for contrast, and a seeds-needed calculator for both designs.
"""
import argparse
import itertools
import json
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


def betainc(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                     + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def t_two_sided_p(t, df):
    return min(1.0, betainc(df / 2.0, 0.5, df / (df + t * t)))


def t_ppf_upper(alpha_two_sided, df):
    """t such that P(|T| > t) = alpha_two_sided (bisection)."""
    lo, hi = 0.0, 1e4
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if t_two_sided_p(mid, df) > alpha_two_sided:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def paired_t(a, b, level=0.95):
    """Paired t on d = b - a: mean, CI, t, p."""
    d = np.asarray(b, float) - np.asarray(a, float)
    n = d.size
    se = d.std(ddof=1) / math.sqrt(n)
    t = d.mean() / se if se > 0 else 0.0
    h = t_ppf_upper(1 - level, n - 1) * se
    return {"mean_diff": float(d.mean()), "ci": [float(d.mean() - h), float(d.mean() + h)],
            "t": float(t), "p": t_two_sided_p(t, n - 1)}


def welch_p(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    va, vb = a.var(ddof=1) / a.size, b.var(ddof=1) / b.size
    t = (b.mean() - a.mean()) / math.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (a.size - 1) + vb ** 2 / (b.size - 1))
    return t_two_sided_p(t, df)


def sign_flip_p(a, b, rng=None, n_mc=20000):
    """Two-sided sign-flip (paired permutation) test on mean(d); exact for n <= 16."""
    d = np.asarray(b, float) - np.asarray(a, float)
    obs = abs(d.mean())
    if d.size <= 16:
        signs = np.array(list(itertools.product((-1.0, 1.0), repeat=d.size)))
        return float(np.mean(np.abs(signs @ d / d.size) >= obs - 1e-12))
    rng = rng or np.random.default_rng(0)
    signs = rng.choice((-1.0, 1.0), size=(n_mc, d.size))
    k = np.sum(np.abs(signs @ d / d.size) >= obs - 1e-12)
    return float((1 + k) / (1 + n_mc))   # +1 rule: a Monte Carlo p-value is never 0


def seeds_needed(delta, sd, alpha=0.05, power=0.8, paired=True, n_max=10000):
    """Smallest n (pairs, or runs per method if unpaired) for a t test to reach `power`.

    paired: sd is the SD of the per-seed difference. unpaired: sd is the
    per-run SD of a single method's score. Uses the standard t-quantile
    approximation n = ((t_{a/2} + t_{b}) sd_eff / delta)^2, iterated.
    """
    for n in range(2, n_max):
        df = n - 1 if paired else 2 * n - 2
        se = sd / math.sqrt(n) if paired else sd * math.sqrt(2.0 / n)
        if (t_ppf_upper(alpha, df) + t_ppf_upper(2 * (1 - power), df)) * se <= delta:
            return n
    return n_max


def simulate_scores(rng, n_seeds=8, difficulty_sd=2.0, noise_sd=0.4, gain=0.5, base=70.0):
    """score[method, seed] = base + difficulty[seed] + gain * (method B) + noise."""
    diff = rng.normal(0, difficulty_sd, n_seeds)
    a = base + diff + rng.normal(0, noise_sd, n_seeds)
    b = base + diff + gain + rng.normal(0, noise_sd, n_seeds)
    return a, b


def demo(seed=7, sims=400):
    rng = np.random.default_rng(seed)
    a, b = simulate_scores(rng)
    pt = paired_t(a, b)
    hit_p, hit_u, hit_s = 0, 0, 0
    for _ in range(sims):
        x, y = simulate_scores(rng)
        hit_p += paired_t(x, y)["p"] < 0.05
        hit_u += welch_p(x, y) < 0.05
        hit_s += sign_flip_p(x, y) < 0.05
    r = lambda v: round(float(v), 4)
    sd_diff = math.sqrt(2) * 0.4
    sd_run = math.sqrt(2.0 ** 2 + 0.4 ** 2)
    return {
        "setting": {"seeds": 8, "difficulty_sd": 2.0, "noise_sd": 0.4, "true_gain": 0.5},
        "one_experiment": {
            "corr_A_B": r(np.corrcoef(a, b)[0, 1]),
            "paired_mean_diff": r(pt["mean_diff"]), "paired_ci95": [r(v) for v in pt["ci"]],
            "paired_t_p": r(pt["p"]), "sign_flip_exact_p": r(sign_flip_p(a, b)),
            "unpaired_welch_p": r(welch_p(a, b))},
        "power_over_sims": {"paired_t": r(hit_p / sims), "sign_flip": r(hit_s / sims),
                            "unpaired_welch": r(hit_u / sims)},
        "seeds_needed_for_80pct_power": {
            "paired": seeds_needed(0.5, sd_diff), "unpaired_per_method": seeds_needed(0.5, sd_run, paired=False)},
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
