"""Toolkit 144: estimate how many genes are truly changed, not just how many pass BH.

The number of BH discoveries is a power-limited count; it is not the number
of truly changed genes. Storey's estimator uses the flat right tail of the
p-value histogram: pi0_hat(lambda) = #{p > lambda} / (m (1 - lambda)).
m (1 - pi0_hat) is a conservative (biased-low) estimate of the number of
non-null genes, and pi0_hat * BH gives Storey q-values.
"""
import argparse
import json
import math

import numpy as np

_erfc = np.vectorize(math.erfc, otypes=[float])


def two_sided_p(z):
    return np.minimum(1.0, _erfc(np.abs(np.asarray(z, dtype=float)) / math.sqrt(2.0)))


def bh_adjust(p):
    p = np.asarray(p, dtype=float)
    m = p.size
    order = np.argsort(p, kind="mergesort")
    q = np.minimum.accumulate((p[order] * m / np.arange(1, m + 1))[::-1])[::-1]
    out = np.empty(m)
    out[order] = np.minimum(q, 1.0)
    return out


def storey_pi0(p, lam=0.5):
    """pi0_hat(lambda), clipped to [1/m, 1]."""
    p = np.asarray(p, dtype=float)
    est = np.mean(p > lam) / (1.0 - lam)
    return float(min(1.0, max(est, 1.0 / p.size)))


def storey_pi0_bootstrap(p, rng, lambdas=np.arange(0.05, 0.96, 0.05), n_boot=200):
    """Storey, Taylor & Siegmund (2004): pick lambda minimising bootstrap MSE
    around the minimum pi0_hat over the grid."""
    p = np.asarray(p, dtype=float)
    est = np.array([storey_pi0(p, l) for l in lambdas])
    ref = est.min()
    idx = rng.integers(0, p.size, size=(n_boot, p.size))
    boots = np.array([[min(1.0, np.mean(p[i] > l) / (1 - l)) for l in lambdas] for i in idx])
    mse = np.mean((boots - ref) ** 2, axis=0)
    best = int(np.argmin(mse))
    return float(est[best]), float(lambdas[best])


def storey_q(p, pi0):
    return np.minimum(1.0, pi0 * bh_adjust(p))


def simulate_pvalues(rng, m=2000, frac_nonnull=0.2, effect_sd=2.0):
    """Non-null z-effects are |N(0, effect_sd)|: a mix of strong and weak changes."""
    nonnull = rng.random(m) < frac_nonnull
    mu = np.abs(rng.normal(0, effect_sd, m)) * nonnull
    return two_sided_p(mu + rng.normal(size=m)), nonnull


def demo(seed=7):
    rng = np.random.default_rng(seed)
    p, nonnull = simulate_pvalues(rng)
    pi0_half = storey_pi0(p, 0.5)
    pi0_boot, lam_boot = storey_pi0_bootstrap(p, rng)
    p0 = rng.random(2000)
    r = lambda v: round(float(v), 4)
    return {
        "genes": int(p.size),
        "true_nonnull_genes": int(nonnull.sum()),
        "true_pi0": r(1 - nonnull.mean()),
        "bh_discoveries_q0.05": int(np.sum(bh_adjust(p) < 0.05)),
        "storey_discoveries_q0.05": int(np.sum(storey_q(p, pi0_boot) < 0.05)),
        "pi0_hat_lambda_0.5": r(pi0_half),
        "pi0_hat_bootstrap": r(pi0_boot),
        "bootstrap_lambda": r(lam_boot),
        "estimated_nonnull_lambda_0.5": r(p.size * (1 - pi0_half)),
        "estimated_nonnull_bootstrap": r(p.size * (1 - pi0_boot)),
        "all_null_panel_pi0_hat": r(storey_pi0(p0, 0.5)),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
