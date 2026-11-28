#!/usr/bin/env python3
"""Methods Kit 167: neutral clonal drift and clone-size distributions.

Two toy models of a tissue maintained by equipotent progenitors.

1. Critical birth-death of progenitors (the core of the single-progenitor
   model of Clayton et al., Nature 2007). Each progenitor divides into two
   progenitors at rate r and is lost (differentiates or dies) at the same rate
   r. Starting from one labelled progenitor, with x = r t,

       P(clone extinct by t)          = x / (1 + x)
       P(n progenitors at t), n >= 1  = x^(n-1) / (1 + x)^(n+1)
       mean size of surviving clones  = 1 + x            (linear growth)
       mean size over all clones      = 1                (neutral, conserved)

   so survivors' sizes are geometric and n / <n> tends to an exponential
   distribution: the "scaling" signature of neutral drift. The simulation is
   an exact Gillespie algorithm, vectorised across clones (no time step).

2. A Moran process of N stem cells on a ring, as in a model of an intestinal
   crypt niche (Lopez-Garcia et al., Science 2010; Snippert et al., Cell 2010).
   At each event one stem cell is lost and replaced by a copy of one of its two
   ring neighbours. Every cell's clone eventually takes over the crypt or
   disappears; each initial clone wins with probability 1/N and the crypt
   drifts to monoclonality.

Toy models: no differentiated-cell compartment, no spatial tissue beyond the
ring, no fitness differences. Synthetic data, NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


# --------------------------------------------------------------------------
# 1. critical birth-death clones
# --------------------------------------------------------------------------
def clone_size_pmf(n, x):
    """Closed-form P(n | x = r t) for a critical birth-death clone from one cell."""
    n = np.asarray(n)
    p0 = x / (1.0 + x)
    m = np.maximum(n, 1).astype(float)               # log form avoids overflow for large n
    pos = np.where(n >= 1, np.exp((m - 1) * np.log(x) - (m + 1) * np.log1p(x)), 0.0)
    return np.where(n == 0, p0, pos)


def simulate_clones(rng, n_clones, r, obs_times, n0=1):
    """Exact Gillespie simulation of independent critical birth-death clones.

    Each clone of size n waits an Exp(2 r n) time, then gains or loses one cell
    with probability 1/2. All clones are advanced together; a clone is dropped
    once extinct or once its next event lies past the last observation time.

    Returns an (len(obs_times), n_clones) int array of clone sizes.
    """
    obs = np.sort(np.asarray(obs_times, float))
    n = np.full(n_clones, int(n0), np.int64)
    t = np.zeros(n_clones)
    ptr = np.zeros(n_clones, np.int64)               # next observation index per clone
    sizes = np.zeros((len(obs), n_clones), np.int64)
    active = np.arange(n_clones)
    while active.size:
        na = n[active]
        t_new = t[active] + rng.exponential(1.0 / (2.0 * r * na))
        # record the pre-event size at every observation time passed by this jump
        for _ in range(len(obs)):
            p = ptr[active]
            hit = (p < len(obs)) & (t_new > obs[np.minimum(p, len(obs) - 1)])
            if not hit.any():
                break
            sizes[p[hit], active[hit]] = na[hit]
            ptr[active[hit]] += 1
        t[active] = t_new
        keep = ptr[active] < len(obs)
        active = active[keep]
        step = np.where(rng.random(active.size) < 0.5, 1, -1)
        n[active] += step
        active = active[n[active] > 0]               # extinct clones keep size 0 for later times
    return sizes


def clone_statistics(sizes, x):
    """Compare one column of simulated sizes with the closed forms at x = r t."""
    surv = sizes[sizes > 0]
    mean_surv = surv.mean() if surv.size else 0.0
    nmax = 30
    emp = np.bincount(np.minimum(sizes, nmax), minlength=nmax + 1)[: nmax + 1] / sizes.size
    th = clone_size_pmf(np.arange(nmax + 1), x)
    th[-1] = 1.0 - th[:-1].sum()                     # lump the tail
    return {"surviving_fraction": float(surv.size / sizes.size), "surviving_fraction_theory": 1.0 / (1.0 + x),
            "mean_surviving_size": float(mean_surv), "mean_surviving_size_theory": 1.0 + x,
            "mean_size_all_clones": float(sizes.mean()),
            "max_abs_pmf_error": float(np.max(np.abs(emp - th))),
            "cv_surviving_sizes": float(surv.std() / mean_surv) if surv.size else 0.0,
            "cv_surviving_sizes_theory": float(np.sqrt(x / (1.0 + x)))}


# --------------------------------------------------------------------------
# 2. Moran ring of stem cells
# --------------------------------------------------------------------------
def moran_ring(rng, n_crypts, n_stem, max_events, record_every):
    """Neutral Moran dynamics on a ring of n_stem stem cells in each of n_crypts.

    Cells start with distinct labels 0..n_stem-1. At each event, in every crypt,
    a uniformly chosen cell is replaced by a copy of its left or right neighbour.
    Returns (labels, trace) where trace is a list of
    (events per stem cell, mean number of clones, fraction monoclonal,
     mean fraction of cells carrying label 0).
    """
    lab = np.tile(np.arange(n_stem), (n_crypts, 1))
    rows = np.arange(n_crypts)
    trace = []

    def snap(ev):
        srt = np.sort(lab, axis=1)
        nclones = 1 + np.sum(srt[:, 1:] != srt[:, :-1], axis=1)
        trace.append((ev / n_stem, float(nclones.mean()), float(np.mean(nclones == 1)), float(np.mean(lab == 0))))
        return nclones

    snap(0)
    for ev in range(1, max_events + 1):
        die = rng.integers(0, n_stem, n_crypts)
        src = (die + np.where(rng.random(n_crypts) < 0.5, 1, -1)) % n_stem
        lab[rows, die] = lab[rows, src]
        if ev % record_every == 0:
            if np.all(snap(ev) == 1):
                break
    return lab, trace


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    r = 1.0
    xs = [1.0, 2.0, 5.0, 10.0, 20.0]
    sizes = simulate_clones(rng, 20000, r, xs)
    out = {"item": "167-neutral-clonal-drift", "seed": seed, "clones": 20000, "division_rate_r": r, "loss_rate": r}
    tab = {}
    for i, x in enumerate(xs):
        s = clone_statistics(sizes[i], x)
        tab["rt=%g" % x] = {k: _r(v, 4) for k, v in s.items()}
    out["critical_birth_death"] = tab

    n_stem = 8
    lab, trace = moran_ring(rng, 4000, n_stem, 200000, 40)
    fixed = lab[:, 0]
    counts = np.bincount(fixed, minlength=n_stem)
    pick = [0, 2, 5, 10, 20, 40]
    tr = {}
    for target in pick:
        row = min(trace, key=lambda q: abs(q[0] - target))
        tr["%g" % row[0]] = {"mean_clones": _r(row[1], 3), "fraction_monoclonal": _r(row[2], 3),
                             "mean_fraction_label0": _r(row[3], 4)}
    out["moran_ring_crypts"] = {
        "crypts": 4000, "stem_cells_per_crypt": n_stem,
        "trace_by_replacements_per_stem_cell": tr,
        "all_monoclonal_after_replacements_per_stem_cell": _r(trace[-1][0], 1),
        "winning_label_counts": counts.tolist(),
        "fixation_probability_label0": _r(counts[0] / 4000, 4),
        "binomial_se": _r(np.sqrt(counts[0] / 4000 * (1 - counts[0] / 4000) / 4000), 4),
        "theory_1_over_N": _r(1 / n_stem, 4)}
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
