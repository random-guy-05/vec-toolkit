#!/usr/bin/env python3
"""Methods Kit 135: perturbations that change variability, not the mean.

Some perturbations leave a gene's average alone but make cells more (or less)
alike: a lost feedback loop, a weakened enhancer that fires in bursts, a
mosaic effect. A test of the mean misses these. Two tests of spread:

1. Brown-Forsythe: compare the absolute deviations |x - median of own group|
   between groups with a t-type statistic. Robust, but on log-normalised counts
   a pure mean shift also changes the spread, because Poisson noise and the log
   transform tie variance to the mean.
2. Dispersion test for counts: the negative-binomial overdispersion
   phi = (var - mean) / mean^2 separates spread from the mean-driven Poisson
   part. Each cell contributes r = ((x - m)^2 - x) / m^2 with m its own group's
   mean, so E[r] = phi in each group regardless of the mean. A Welch t test on
   r compares dispersions between groups. (A label-permutation test of the
   dispersion is not valid here: when means differ, labels are not
   exchangeable, and mean-only genes would be called.)

The demo plants mean-only, dispersion-only and null genes and reports the
fraction called by each test.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=3):
    return float(round(float(x), d))


def norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2.0))


def welch_t(a, b):
    """Welch t statistics per column for two samples (cells x genes)."""
    va, vb = a.var(0, ddof=1) / len(a), b.var(0, ddof=1) / len(b)
    return (a.mean(0) - b.mean(0)) / np.sqrt(va + vb + 1e-300)


def two_sided_p_normal(t):
    """Two-sided p-value from a large-sample normal approximation."""
    return np.array([2 * norm_sf(abs(float(v))) for v in np.atleast_1d(t)])


def brown_forsythe_t(a, b):
    """Brown-Forsythe statistic per gene: Welch t on absolute deviations from each group's median.
    With two groups this is the square root of the Brown-Forsythe F test."""
    da = np.abs(a - np.median(a, 0))
    db = np.abs(b - np.median(b, 0))
    return welch_t(da, db)


def nb_dispersion(x, floor=1e-3):
    """Method-of-moments negative-binomial dispersion per gene: (var - mean) / mean^2, floored."""
    m = x.mean(0)
    v = x.var(0, ddof=1)
    return np.maximum((v - m) / np.maximum(m, 1e-12) ** 2, floor)


def dispersion_terms(x):
    """Per-cell moment contributions to the NB dispersion, centred on the group's own mean:
    r = ((x - m)^2 - x) / m^2. Their average is (n-1)/n var/m^2 - 1/m = the moment estimate of phi
    up to the ddof factor, and E[r] ~ phi whatever the mean, so mean shifts drop out."""
    x = np.asarray(x, float)
    m = np.maximum(x.mean(0), 1e-12)
    return ((x - m) ** 2 - x) / m ** 2


def dispersion_test(a, b):
    """Welch t (normal approximation) comparing per-cell dispersion terms of groups a and b
    (cells x genes counts). Returns (phi_a, phi_b, t, two-sided p)."""
    ra, rb = dispersion_terms(a), dispersion_terms(b)
    t = welch_t(ra, rb)
    return ra.mean(0), rb.mean(0), t, two_sided_p_normal(t)


def simulate(rng, n_cells=400, n_genes=(60, 60, 180), mu_range=(1.0, 6.0), phi0=0.1, phi1=0.6, fold=1.8):
    """Control and perturbed count matrices with mean-only, dispersion-only and null genes.
    Returns (ctrl, pert, labels) with labels 'mean', 'disp', 'null'."""
    n_mean, n_disp, n_null = n_genes
    G = n_mean + n_disp + n_null
    mu = rng.uniform(*mu_range, G)
    lab = np.array(["mean"] * n_mean + ["disp"] * n_disp + ["null"] * n_null)
    mu1 = np.where(lab == "mean", mu * fold, mu)
    ph1 = np.where(lab == "disp", phi1, phi0)

    def draw(m, ph):
        lam = rng.gamma(1.0 / ph, m * ph, (n_cells, G))
        return rng.poisson(lam)
    return draw(mu, np.full(G, phi0)), draw(mu1, ph1), lab


def bh(p, q=0.05):
    """Benjamini-Hochberg rejections (boolean array)."""
    p = np.asarray(p)
    o = np.argsort(p)
    thr = q * np.arange(1, len(p) + 1) / len(p)
    ok = p[o] <= thr
    k = (np.nonzero(ok)[0].max() + 1) if ok.any() else 0
    rej = np.zeros(len(p), bool)
    rej[o[:k]] = True
    return rej


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    ctrl, pert, lab = simulate(rng)
    # library-size normalisation is unnecessary here (equal depth); log1p for the mean and BF tests
    lc, lp = np.log1p(ctrl), np.log1p(pert)
    calls = {
        "mean_test_welch_on_counts": bh(two_sided_p_normal(welch_t(pert.astype(float), ctrl.astype(float)))),
        "mean_test_welch_on_log": bh(two_sided_p_normal(welch_t(lp, lc))),
        "brown_forsythe_on_log": bh(two_sided_p_normal(brown_forsythe_t(lp, lc))),
    }
    phi_p, phi_c, _, p_disp = dispersion_test(pert, ctrl)
    calls["nb_dispersion_test"] = bh(p_disp)
    stat = np.log(np.maximum(phi_p, 1e-3) / np.maximum(phi_c, 1e-3))
    frac = {name: {g: _r(c[lab == g].mean()) for g in ("mean", "disp", "null")} for name, c in calls.items()}
    return {"item": "135-variability-not-mean", "seed": seed,
            "setting": {"cells_per_group": 400, "genes": {"mean_only": 60, "dispersion_only": 60, "null": 180},
                        "mean_fold": 1.8, "dispersion_control": 0.1, "dispersion_perturbed": 0.6, "bh_q": 0.05},
            "fraction_called_by_gene_type": frac,
            "median_log_dispersion_ratio": {g: _r(np.median(stat[lab == g])) for g in ("mean", "disp", "null")},
            "true_log_dispersion_ratio_disp_genes": _r(math.log(6.0))}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
