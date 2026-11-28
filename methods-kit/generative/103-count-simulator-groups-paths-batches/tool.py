#!/usr/bin/env python3
"""Methods Kit 103: a count simulator with groups, paths and batch effects.

A simulator with a known generating model is the quickest way to test an analysis step:
you can ask whether a method recovers a planted marker, a planted trajectory or a planted
batch shift. This item generates counts from

    log mu_ig = log s_i + b_g + group_effect[g, group_i] + path_effect_g(t_i) + batch_effect[g, batch_i]
    x_ig ~ NB(mu_ig, theta_g)

where cells in the "path" group also carry a pseudotime t_i in [0, 1] and each path gene
follows a smooth sigmoid or bump along t. The true mean matrix is returned, so estimators can
be checked against the model that produced the data.

NumPy + stdlib only. All data are synthetic.
"""
import argparse
import json

import numpy as np


def simulate_counts(rng, n_cells=600, n_genes=200, n_groups=3, n_batches=2, markers_per_group=15,
                    n_path_genes=30, lfc_marker=1.5, path_amp=2.0, batch_sd=0.4, theta_median=5.0,
                    mean_log_depth=0.0, path_group=0):
    """Return dict with counts (n_cells, n_genes), true mean mu and the cell/gene truth tables.

    Group 0 (by default) is a continuous path: its cells get a pseudotime t in [0, 1] and the
    path genes respond to it. All other cells have t = nan.
    """
    group = rng.integers(0, n_groups, n_cells)
    batch = rng.integers(0, n_batches, n_cells)
    t = np.full(n_cells, np.nan)
    on_path = group == path_group
    t[on_path] = rng.random(on_path.sum())

    base = rng.normal(np.log(0.8), 1.0, n_genes)                      # log mean of a typical cell
    theta = np.exp(rng.normal(np.log(theta_median), 0.5, n_genes))   # per-gene size

    group_eff = np.zeros((n_groups, n_genes))
    marker_of = np.full(n_genes, -1)
    perm = rng.permutation(n_genes)
    for k in range(n_groups):
        idx = perm[k * markers_per_group:(k + 1) * markers_per_group]
        group_eff[k, idx] = lfc_marker
        marker_of[idx] = k

    path_genes = perm[n_groups * markers_per_group:n_groups * markers_per_group + n_path_genes]
    kind = rng.integers(0, 2, len(path_genes))                           # 0 = sigmoid, 1 = bump
    sign = rng.choice([-1.0, 1.0], len(path_genes))
    center = rng.uniform(0.3, 0.7, len(path_genes))
    path_eff = np.zeros((n_cells, n_genes))
    tt = np.where(on_path, t, 0.0)[:, None]
    sig = 1.0 / (1.0 + np.exp(-12.0 * (tt - center)))
    bump = np.exp(-((tt - center) ** 2) / (2 * 0.15 ** 2))
    resp = np.where(kind[None, :] == 0, sig - 0.5, bump - 0.3)
    path_eff[:, path_genes] = path_amp * sign[None, :] * resp * on_path[:, None]

    batch_eff = rng.normal(0.0, batch_sd, (n_batches, n_genes))
    batch_depth = rng.normal(0.0, 0.3, n_batches)                         # whole-library batch effect
    log_s = mean_log_depth + rng.normal(0.0, 0.3, n_cells) + batch_depth[batch]
    size = np.exp(log_s)

    log_mu = log_s[:, None] + base[None, :] + group_eff[group] + path_eff + batch_eff[batch]
    mu = np.exp(log_mu)
    x = rng.poisson(rng.gamma(theta[None, :], mu / theta[None, :])).astype(float)
    return {"counts": x, "mu": mu, "group": group, "batch": batch, "t": t, "size": size,
            "theta": theta, "marker_of": marker_of, "path_genes": path_genes, "path_sign": sign,
            "batch_effect": batch_eff, "base": base}


def mean_lfc(x, size, mask_a, mask_b, eps=0.05):
    """Per-gene log fold change of size-normalised means, group a over group b."""
    a = x[mask_a].sum(0) / size[mask_a].sum()
    b = x[mask_b].sum(0) / size[mask_b].sum()
    return np.log((a + eps / size.mean()) / (b + eps / size.mean()))


def rank(a):
    r = np.empty(len(a))
    r[np.argsort(a, kind="stable")] = np.arange(len(a))
    return r


def spearman(a, b):
    return float(np.corrcoef(rank(a), rank(b))[0, 1])


def run_demo(seed):
    rng = np.random.default_rng(seed)
    sim = simulate_counts(rng, n_cells=900, n_genes=200)
    x, g, b, t, size = sim["counts"], sim["group"], sim["batch"], sim["t"], sim["size"]
    mk = sim["marker_of"]

    # markers: group 1 against the rest
    lfc = mean_lfc(x, size, g == 1, g != 1)
    is_m = mk == 1
    marker = {"planted_lfc": 1.5, "median_estimated_lfc_marker_genes": round(float(np.median(lfc[is_m])), 3),
              "median_estimated_lfc_other_genes": round(float(np.median(lfc[~is_m & (mk < 0)])), 3)}

    # path: rank correlation of each path gene with pseudotime inside the path group
    p = (g == 0)
    rho = []
    for gene, sg in zip(sim["path_genes"], sim["path_sign"]):
        rho.append(spearman(t[p], x[p, gene] / size[p]))
    non_path = [j for j in range(x.shape[1]) if j not in set(sim["path_genes"]) and mk[j] < 0][:60]
    rho0 = [abs(spearman(t[p], x[p, j] / size[p])) for j in non_path]

    # batch: shift of group-1 cells between batches
    s1 = g == 1
    lfc_b = mean_lfc(x, size, s1 & (b == 1), s1 & (b == 0))
    true_b = sim["batch_effect"][1] - sim["batch_effect"][0]
    batch = {"batch_sd_planted": 0.4, "corr_estimated_vs_planted_shift": round(float(np.corrcoef(lfc_b, true_b)[0, 1]), 3)}

    # mean-variance: relative to the true mean, counts have variance mu + mu^2 / theta
    z = (x - sim["mu"]) ** 2 / (sim["mu"] + sim["mu"] ** 2 / sim["theta"][None, :])
    return {"item": "103-count-simulator-groups-paths-batches", "seed": seed,
            "shape": list(x.shape), "zero_fraction": round(float((x == 0).mean()), 3),
            "group_sizes": [int((g == k).sum()) for k in range(3)],
            "marker_recovery": marker,
            "path_recovery": {"median_abs_spearman_path_genes": round(float(np.median(np.abs(rho))), 3),
                              "median_abs_spearman_other_genes": round(float(np.median(rho0)), 3)},
            "batch_recovery": batch,
            "standardised_squared_residual_mean": round(float(z.mean()), 3)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
