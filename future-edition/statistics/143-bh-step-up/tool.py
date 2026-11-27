"""Toolkit 143: Benjamini-Hochberg step-up, its relatives, and what each one controls.

BH controls the false discovery rate (expected fraction of false calls among
calls). Holm and Bonferroni control the family-wise error rate (chance of any
false call). Benjamini-Yekutieli is BH made valid under arbitrary dependence.
This item implements all four from scratch and measures FDR, FWER and power
on simulated gene panels with independent and correlated test statistics.
"""
import argparse
import json
import math

import numpy as np

_erfc = np.vectorize(math.erfc, otypes=[float])


def two_sided_p(z):
    return np.minimum(1.0, _erfc(np.abs(np.asarray(z, dtype=float)) / math.sqrt(2.0)))


def bh_adjust(p):
    """BH adjusted p-values (q-values in the BH sense): q_(i) = min_{j>=i} p_(j) m / j."""
    p = np.asarray(p, dtype=float)
    m = p.size
    order = np.argsort(p, kind="mergesort")
    q = np.minimum.accumulate((p[order] * m / np.arange(1, m + 1))[::-1])[::-1]
    out = np.empty(m)
    out[order] = np.minimum(q, 1.0)
    return out


def by_adjust(p):
    """Benjamini-Yekutieli: BH times the harmonic number c(m) = sum 1/i."""
    m = np.asarray(p).size
    return np.minimum(1.0, bh_adjust(p) * np.sum(1.0 / np.arange(1, m + 1)))


def holm_adjust(p):
    """Holm step-down: q_(i) = max_{j<=i} (m - j + 1) p_(j)."""
    p = np.asarray(p, dtype=float)
    m = p.size
    order = np.argsort(p, kind="mergesort")
    q = np.maximum.accumulate(p[order] * (m - np.arange(m)))
    out = np.empty(m)
    out[order] = np.minimum(q, 1.0)
    return out


def bonferroni_adjust(p):
    p = np.asarray(p, dtype=float)
    return np.minimum(1.0, p * p.size)


def bh_reject_count(p, q=0.05):
    """Step-up definition: largest k with p_(k) <= k q / m (0 if none)."""
    s = np.sort(np.asarray(p, dtype=float))
    ok = np.flatnonzero(s <= np.arange(1, s.size + 1) * q / s.size)
    return int(ok[-1] + 1) if ok.size else 0


METHODS = {
    "unadjusted_p<0.05": lambda p: p,
    "bonferroni": bonferroni_adjust,
    "holm": holm_adjust,
    "bh": bh_adjust,
    "by": by_adjust,
}


def simulate(rng, m=1000, m1=100, effect=3.0, rho=0.0, reps=200, alpha=0.05):
    """z_g = effect * 1[g < m1] + sqrt(rho) * common + sqrt(1 - rho) * e_g."""
    truth = np.arange(m) < m1
    acc = {k: {"fdp": [], "any_false": [], "power": []} for k in METHODS}
    for _ in range(reps):
        z = effect * truth + math.sqrt(rho) * rng.normal() + math.sqrt(1 - rho) * rng.normal(size=m)
        p = two_sided_p(z)
        for name, fn in METHODS.items():
            rej = fn(p) < alpha if name != "unadjusted_p<0.05" else p < alpha
            v = np.sum(rej & ~truth)
            acc[name]["fdp"].append(v / max(rej.sum(), 1))
            acc[name]["any_false"].append(v > 0)
            acc[name]["power"].append(np.sum(rej & truth) / m1)
    return {k: {"fdr": round(float(np.mean(v["fdp"])), 4),
                "fwer": round(float(np.mean(v["any_false"])), 4),
                "power": round(float(np.mean(v["power"])), 4)} for k, v in acc.items()}


def demo(seed=7):
    rng = np.random.default_rng(seed)
    return {
        "setting": {"genes": 1000, "true_de": 100, "effect_z": 3.0, "alpha": 0.05, "reps": 200,
                    "fdr_bound_bh": round(0.05 * 900 / 1000, 4)},
        "independent": simulate(rng, rho=0.0),
        "equicorrelated_rho_0.5": simulate(rng, rho=0.5),
        "toy_example": {
            "p": [0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205],
            "bh_q": [round(float(v), 4) for v in bh_adjust([0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205])],
            "holm": [round(float(v), 4) for v in holm_adjust([0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205])],
        },
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
