#!/usr/bin/env python3
"""Methods Kit 007: estimating the ambient RNA profile and subtracting contamination.

In droplet data, free RNA from lysed cells ends up in every droplet. The ambient
profile is easy to measure: it is what empty droplets contain. The contamination
fraction rho of a cell is harder, but marker genes give it away: a gene that one
cell type never expresses still shows up in those cells at the rate rho * n_c *
p_g, where p_g is the gene's share of the ambient profile. This item estimates the
profile and rho, subtracts the expected contamination, and checks all three on
planted contamination.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def ambient_profile(counts, empty_mask, pseudo=0.0):
    """Normalised gene shares of the pooled empty droplets."""
    s = counts[empty_mask].sum(0) + pseudo
    return s / s.sum()


def estimate_contamination(X, p_amb, absent_genes, absent_cells):
    """Contamination fraction rho from genes a cell group does not express.

    In `absent_cells` the true expression of `absent_genes` is zero, so every
    observed count is ambient and E[x_cg] = rho * n_c * p_g. The maximum
    likelihood (Poisson) estimate is  rho = sum x / sum (n_c p_g).
    """
    n = X.sum(1)[absent_cells]
    obs = X[np.ix_(absent_cells, absent_genes)].sum()
    exp = (n[:, None] * p_amb[absent_genes][None, :]).sum()
    return float(obs / exp)


def estimate_rho_by_group(X, p_amb, marker_sets, groups):
    """Pool rho over every (cell group, marker set of OTHER groups) pair; returns pooled rho and per-group values."""
    per, num, den = {}, 0.0, 0.0
    for g, cells in groups.items():
        genes = np.concatenate([marker_sets[h] for h in marker_sets if h != g])
        n = X.sum(1)[cells]
        o = X[np.ix_(cells, genes)].sum()
        e = (n[:, None] * p_amb[genes][None, :]).sum()
        per[g] = o / e
        num += o
        den += e
    return float(num / den), per


def subtract_ambient(X, p_amb, rho, labels, seed=0, integer=True):
    """Remove the expected ambient counts, gene by gene within each cell group.

    For a group k and gene g the expected ambient total is S = rho * sum_c n_c p_g.
    A fraction f = min(1, S / sum_c x_cg) of that group's counts of g is taken to be
    ambient. With integer=True each count is thinned with Binomial(x, 1 - f) (the
    result is still a count matrix); otherwise counts are multiplied by 1 - f.
    Subtracting per entry would fail for rare genes, where the expected ambient count
    in a cell is well below 1.
    """
    X = np.asarray(X, float)
    rng = np.random.default_rng(seed)
    out = X.copy()
    n = X.sum(1)
    for k in np.unique(labels):
        idx = np.nonzero(labels == k)[0]
        S = rho * n[idx].sum() * p_amb
        tot = X[idx].sum(0)
        f = np.where(tot > 0, np.minimum(1.0, S / np.where(tot > 0, tot, 1.0)), 0.0)
        if integer:
            out[idx] = rng.binomial(X[idx].astype(np.int64), 1.0 - f[None, :]).astype(float)
        else:
            out[idx] = X[idx] * (1.0 - f)[None, :]
    return out


def simulate(seed, rho=0.1, n_genes=300, n_per_type=200, n_types=3, n_empty=3000):
    """Cells of several types, each with its own marker genes, contaminated by a soup.

    The soup is the pooled expression of all cells in the sample (the usual situation);
    empty droplets contain only soup. Observed cell counts = (1 - rho) own + rho soup.
    """
    rng = np.random.default_rng(seed)
    base = np.exp(rng.normal(np.log(0.3), 0.8, n_genes))
    markers = {}
    prof = []
    free = list(rng.permutation(n_genes))
    for t in range(n_types):
        m = np.array(sorted(free[t * 20:(t + 1) * 20]))
        markers[t] = m
        q = base.copy()
        q[m] *= 40.0
        prof.append(q)
    prof = np.array(prof)
    for t in range(n_types):                           # each marker set is silent in the other types
        for h in range(n_types):
            if h != t:
                prof[t, markers[h]] = 0.0
    prof = prof / prof.sum(1, keepdims=True)
    typ = np.repeat(np.arange(n_types), n_per_type)
    depth = np.exp(rng.normal(np.log(3000), 0.3, len(typ)))
    soup = prof.mean(0)                                # equal-size types: soup is their average
    # the cell's own RNA is the rest of its droplet; total expected counts stay depth
    mean = depth[:, None] * ((1 - rho) * prof[typ] + rho * soup[None, :])
    X = rng.poisson(mean).astype(float)
    n_e = np.maximum(rng.poisson(40, n_empty), 1)
    E = np.array([rng.multinomial(k, soup) for k in n_e]).astype(float)
    counts = np.vstack([X, E])
    empty = np.r_[np.zeros(len(X), bool), np.ones(n_empty, bool)]
    return counts, empty, typ, markers, soup, prof


def run_demo(seed=7):
    out = {"item": "007-ambient-rna-profile-and-subtraction", "seed": seed}
    rows = []
    for rho in (0.0, 0.05, 0.1, 0.2):
        counts, empty, typ, markers, soup, prof = simulate(seed, rho=rho)
        X = counts[~empty]
        p = ambient_profile(counts, empty, pseudo=0.5)
        groups = {t: np.nonzero(typ == t)[0] for t in markers}
        rho_hat, per = estimate_rho_by_group(X, p, markers, groups)
        Xc = subtract_ambient(X, p, rho_hat, typ, seed=seed)
        leak_before = leak_after = 0.0
        for t in markers:
            other = np.concatenate([markers[h] for h in markers if h != t])
            leak_before += X[np.ix_(groups[t], other)].sum()
            leak_after += Xc[np.ix_(groups[t], other)].sum()
        own_before = sum(X[np.ix_(groups[t], markers[t])].sum() for t in markers)
        own_after = sum(Xc[np.ix_(groups[t], markers[t])].sum() for t in markers)
        rows.append({"true_rho": rho, "estimated_rho": _r(rho_hat, 4),
                     "profile_l1_error_vs_true_soup": _r(np.abs(p - soup).sum(), 4),
                     "off_type_marker_counts_before": int(leak_before), "off_type_marker_counts_after": int(leak_after),
                     "own_marker_counts_kept_fraction": _r(own_after / own_before, 4)})
    out["by_true_contamination"] = rows
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
