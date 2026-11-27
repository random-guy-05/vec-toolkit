"""Toolkit 008: the truth-sampling noise floor of a local proxy, estimated by split halves of
the proxy truth, checked against a closed form, and the proxy-truth size needed to resolve
a given gain.

A local proxy truth is a finite sample of cells. Two candidates' score difference Delta then
has sampling noise from the truth alone. Disjoint halves of the truth are independent samples
of size N/2, so for a statistic whose variance scales as 1/N,
    sd(Delta at N) = sd(Delta_halfA - Delta_halfB) / 2.
For the pseudobulk metric S(c) = mean_g (m_c,g - m_t,g)^2 the difference is linear in the truth
mean, so sd(Delta) = (2/G) sqrt((m1 - m2)' Sigma (m1 - m2) / N) exactly.
"""
import argparse
import json
import math

import numpy as np


def _clean(o, nd=4):
    if isinstance(o, dict):
        return {k: _clean(v, nd) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_clean(v, nd) for v in o]
    if isinstance(o, np.ndarray):
        return _clean(o.tolist(), nd)
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (int, np.integer)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return round(float(o), nd)
    return o


def pseudobulk_score(cand_mean, truth_cells):
    """Illustrative pseudobulk error (lower is better)."""
    return float(np.mean((cand_mean - truth_cells.mean(0)) ** 2))


def delta(c1, c2, truth_cells):
    return pseudobulk_score(c1, truth_cells) - pseudobulk_score(c2, truth_cells)


def split_half_sd(c1, c2, truth_cells, rng, n_splits=200, score_diff=delta):
    """Estimate sd of Delta at the full truth size from random disjoint half splits."""
    n = len(truth_cells)
    d = []
    for _ in range(n_splits):
        perm = rng.permutation(n)
        a, b = truth_cells[perm[: n // 2]], truth_cells[perm[n // 2: 2 * (n // 2)]]
        d.append(score_diff(c1, c2, a) - score_diff(c1, c2, b))
    return float(np.std(d, ddof=1) / 2.0)


def closed_form_sd(c1, c2, sigma, n):
    v = c1 - c2
    return float(2.0 / len(v) * math.sqrt(v @ sigma @ v / n))


class Population:
    """Cells = type mean + N(0, within^2 I); 4 types with fixed proportions."""

    def __init__(self, rng, genes=40, types=4, within=1.0):
        self.rng = rng
        self.mu = rng.normal(0, 1.5, (types, genes))
        self.pi = rng.dirichlet(np.full(types, 3.0))
        self.within = within
        mbar = self.pi @ self.mu
        dev = self.mu - mbar
        self.sigma = within ** 2 * np.eye(genes) + (dev.T * self.pi) @ dev
        self.mean = mbar

    def sample(self, n):
        t = self.rng.choice(len(self.pi), n, p=self.pi)
        return self.mu[t] + self.rng.normal(0, self.within, (n, self.mu.shape[1]))


def required_n(delta_obs, sd_at_n, n, z=2.0):
    """Truth size at which |Delta| = z * sd, using sd proportional to 1/sqrt(N)."""
    return int(math.ceil(n * (z * sd_at_n / abs(delta_obs)) ** 2))


def simulate(seed, n_truth=400, mc=300):
    rng = np.random.default_rng(seed)
    pop = Population(rng)
    g = pop.mean.size
    c1 = pop.mean + rng.normal(0, 0.30, g)            # candidate 1
    c2 = c1 + rng.normal(0, 0.10, g)                  # a small tweak of candidate 1
    truth = pop.sample(n_truth)
    d_obs = delta(c1, c2, truth)
    sh = split_half_sd(c1, c2, truth, rng)
    cf = closed_form_sd(c1, c2, pop.sigma, n_truth)
    mc_sd = float(np.std([delta(c1, c2, pop.sample(n_truth)) for _ in range(mc)], ddof=1))
    true_delta = float(np.mean((c1 - pop.mean) ** 2) - np.mean((c2 - pop.mean) ** 2)
                       - (0.0))  # sampling-free difference (the bias terms cancel in Delta)
    return {"n_truth": n_truth, "delta_observed": d_obs, "delta_population": true_delta,
            "sd_split_half": sh, "sd_closed_form": cf, "sd_monte_carlo_fresh_truths": mc_sd,
            "z_observed": d_obs / sh, "truth_cells_needed_for_z2": required_n(d_obs, sh, n_truth)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    print(json.dumps(_clean({"seed": args.seed, **simulate(args.seed)}, 6), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
