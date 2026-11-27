"""Toolkit 155: forking paths. Trying many analysis pipelines and reporting the best one.

Transform (raw / log1p / sqrt) x cell filter (none / drop 10% / drop 20%
lowest-depth cells) x statistic (mean difference / fraction above pooled
median) gives 18 reasonable pipelines. On data with no real difference,
reporting whichever pipeline gives the smallest p inflates the false-positive
rate several-fold. The Westfall-Young max-T permutation adjustment shuffles
labels once, recomputes every pipeline, and compares the observed maximum
standardised statistic with the permutation maxima. That restores error
control without assuming the pipelines are independent.
"""
import argparse
import json

import numpy as np

TRANSFORMS = {"raw": lambda c: c, "log1p": np.log1p, "sqrt": np.sqrt}
FILTERS = {"none": 0.0, "drop10": 0.1, "drop20": 0.2}
STATS = ("mean_diff", "frac_above_median")


def pipeline_values(counts, depth):
    """Yield (name, cell_keep_mask, per-cell value vector, stat kind) for every pipeline."""
    for tname, tf in TRANSFORMS.items():
        v = tf(counts)
        for fname, frac in FILTERS.items():
            keep = depth >= np.quantile(depth, frac) if frac > 0 else np.ones(depth.size, bool)
            for st in STATS:
                if st == "frac_above_median":
                    x = (v > np.median(v[keep])).astype(float)
                else:
                    x = v
                yield f"{tname}|{fname}|{st}", keep, x


def multiverse_stats(counts, depth, labels, perm_labels):
    """Observed and permutation statistics for all pipelines.

    labels: (N,) bool; perm_labels: (B, N) bool. Returns names, obs (K,), perm (B, K).
    Each statistic is a difference of group means of the pipeline's per-cell values.
    """
    names, obs, perm = [], [], []
    for name, keep, x in pipeline_values(counts, depth):
        xk = x[keep]
        L = labels[keep].astype(float)
        P = perm_labels[:, keep].astype(float)
        diff = lambda M: (M @ xk) / M.sum(-1) - ((1 - M) @ xk) / (1 - M).sum(-1)
        names.append(name)
        obs.append(diff(L))
        perm.append(diff(P))
    return names, np.array(obs), np.array(perm).T


def per_path_p(obs, perm):
    """Two-sided permutation p per pipeline, (1 + count) / (1 + B)."""
    return (1 + np.sum(np.abs(perm) >= np.abs(obs)[None, :] - 1e-12, axis=0)) / (1 + perm.shape[0])


def westfall_young_maxt(obs, perm):
    """Single-step max-T adjusted p-values. Statistics are standardised by their permutation SD."""
    sd = perm.std(0)
    sd = np.where(sd > 0, sd, 1.0)
    t_obs = np.abs(obs) / sd
    t_max = np.max(np.abs(perm) / sd, axis=1)
    return (1 + np.sum(t_max[:, None] >= t_obs[None, :] - 1e-12, axis=0)) / (1 + perm.shape[0])


def simulate_cells(rng, n=200, effect=0.0):
    """Gamma-Poisson counts with variable depth; optional multiplicative effect in group 1."""
    labels = np.arange(n) < n // 2
    depth = rng.lognormal(0, 0.5, n)
    lam = rng.gamma(2.0, 0.5 * 3.0 * depth * np.where(labels, np.exp(effect), 1.0))
    return rng.poisson(lam).astype(float), depth, labels


def random_label_perms(rng, labels, n_perm):
    keys = rng.random((n_perm, labels.size))
    order = np.argsort(keys, axis=1)
    return labels[order]


def study(rng, sims=200, n_perm=199, effect=0.0, alpha=0.05):
    first, best, wy, corr = 0, 0, 0, []
    for _ in range(sims):
        counts, depth, labels = simulate_cells(rng, effect=effect)
        names, obs, perm = multiverse_stats(counts, depth, labels, random_label_perms(rng, labels, n_perm))
        p = per_path_p(obs, perm)
        first += p[names.index("log1p|none|mean_diff")] <= alpha
        best += p.min() <= alpha
        wy += westfall_young_maxt(obs, perm).min() <= alpha
        c = np.corrcoef(perm.T)
        corr.append(c[np.triu_indices_from(c, 1)].mean())
    return {"single_prespecified_path": first / sims, "best_of_18_paths": best / sims,
            "westfall_young_adjusted_best": wy / sims, "mean_null_corr_between_paths": float(np.mean(corr)),
            "n_paths": len(names)}


def demo(seed=7):
    rng = np.random.default_rng(seed)
    null = study(rng)
    alt = study(rng, effect=0.25)
    r = lambda d: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()}
    return {"cells": 200, "sims": 200, "permutations": 199, "alpha": 0.05,
            "no_effect_rejection_rates": r(null), "effect_0.25_rejection_rates": r(alt)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
