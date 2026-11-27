"""Toolkit 156: peeking at a significance test after every new seed, and boundaries that allow it.

Running one more seed, checking the test, and stopping as soon as p < 0.05
raises the false-positive rate far above 5%. Group-sequential designs fix
this by using a stricter boundary at each look, calibrated so that the
probability of ever crossing it under the null is alpha. This item
calibrates Pocock (constant) and O'Brien-Fleming (c * sqrt(K / k)) z-boundaries
by simulation for any look schedule and compares error, power and the
average number of seeds used.
Assumes the per-seed noise SD is known (for example from a pilot run).
"""
import argparse
import json

import numpy as np

Z975 = 1.959963985


def z_paths(rng, n_sims, looks, effect=0.0, sigma=1.0):
    """Standardised cumulative z at each look: z_k = sum(d_1..d_{n_k}) / (sigma sqrt(n_k))."""
    looks = np.asarray(looks)
    d = rng.normal(effect, sigma, (n_sims, looks.max()))
    s = np.cumsum(d, axis=1)[:, looks - 1]
    return s / (sigma * np.sqrt(looks))


def boundary_shape(looks, kind):
    looks = np.asarray(looks, float)
    if kind == "pocock":
        return np.ones(looks.size)
    if kind == "obrien_fleming":
        return np.sqrt(looks[-1] / looks)
    raise ValueError(kind)


def calibrate(looks, kind, alpha=0.05, n_sims=40000, rng=None):
    """Find c such that P(any |z_k| >= c * shape_k) = alpha under H0 (simulation quantile)."""
    rng = rng or np.random.default_rng(12345)
    z = z_paths(rng, n_sims, looks)
    ratio = np.max(np.abs(z) / boundary_shape(looks, kind)[None, :], axis=1)
    return float(np.quantile(ratio, 1 - alpha))


def run_design(z, looks, bounds):
    """Return (reject rate, mean seeds used) for boundaries `bounds` on z (sims, K)."""
    cross = np.abs(z) >= bounds[None, :]
    any_cross = cross.any(1)
    first = np.where(any_cross, cross.argmax(1), len(looks) - 1)
    return float(any_cross.mean()), float(np.asarray(looks)[first].mean())


def compare(rng, looks, effect, n_sims=20000, alpha=0.05):
    z = z_paths(rng, n_sims, looks, effect)
    k = len(looks)
    designs = {
        "naive_peek_every_look": np.full(k, Z975),
        "single_look_at_end": np.r_[np.full(k - 1, np.inf), Z975],
        "bonferroni_over_looks": np.full(k, _z_upper(alpha / (2 * k))),
        "pocock": calibrate(looks, "pocock", alpha) * boundary_shape(looks, "pocock"),
        "obrien_fleming": calibrate(looks, "obrien_fleming", alpha) * boundary_shape(looks, "obrien_fleming"),
    }
    return {name: dict(zip(("reject_rate", "mean_seeds_used"), run_design(z, looks, b)))
            for name, b in designs.items()}


def _z_upper(p):
    """Upper-tail normal quantile by bisection on erfc (adequate for p > 1e-12)."""
    import math
    lo, hi = 0.0, 10.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if 0.5 * math.erfc(mid / math.sqrt(2)) > p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def demo(seed=7):
    rng = np.random.default_rng(seed)
    looks = list(range(3, 31))
    r = lambda d: {k: {kk: round(vv, 4) for kk, vv in v.items()} for k, v in d.items()}
    return {
        "looks": "after every seed from 3 to 30 (28 looks)",
        "boundaries_z": {"pocock_constant": round(calibrate(looks, "pocock"), 4),
                         "obrien_fleming_final": round(calibrate(looks, "obrien_fleming"), 4),
                         "obrien_fleming_first_look": round(calibrate(looks, "obrien_fleming") * np.sqrt(30 / 3), 4)},
        "no_effect": r(compare(rng, looks, 0.0)),
        "effect_0.5_sd": r(compare(rng, looks, 0.5)),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
