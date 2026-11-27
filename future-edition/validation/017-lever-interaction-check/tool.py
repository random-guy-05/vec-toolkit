"""Toolkit 017: check whether separately measured lever gains add up, with a full factorial
run on your local proxy, before you quote "base + gain1 + gain2 + ..." as an expected score.

Two improvements that fix the same underlying error overlap: each alone gains, together they
over-correct. For k binary levers a 2^k factorial design gives every main effect and every
pairwise interaction. For the quadratic error model score(z) = 100 - c ||e - sum_i z_i d_i||^2
the coefficients are exact:
    main_i = 2c e.d_i - c ||d_i||^2,   interaction_ij = -2c d_i.d_j,
so overlapping levers (d_i.d_j > 0) are sub-additive. The tool reports the sum of individual
gains, the measured all-on gain, and the best subset.
"""
import argparse
import itertools
import json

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


def factorial_design(k):
    return np.array(list(itertools.product([0, 1], repeat=k)), dtype=float)


def fit_effects(design, scores):
    """Least squares on [1, z_i, z_i z_j]. Exact for any function of binary z with no 3-way terms."""
    k = design.shape[1]
    pairs = list(itertools.combinations(range(k), 2))
    X = np.column_stack([np.ones(len(design)), design] + [design[:, i] * design[:, j] for i, j in pairs])
    coef, *_ = np.linalg.lstsq(X, scores, rcond=None)
    inter = np.zeros((k, k))
    for (i, j), c in zip(pairs, coef[1 + k:]):
        inter[i, j] = inter[j, i] = c
    return coef[0], coef[1:1 + k], inter


def additivity_report(score_fn, k):
    D = factorial_design(k)
    s = np.array([score_fn(z) for z in D])
    base = s[0]
    single = np.array([s[int(np.where((D.sum(1) == 1) & (D[:, i] == 1))[0][0])] - base for i in range(k)])
    all_on = s[-1] - base
    b = int(np.argmax(s))
    icpt, main, inter = fit_effects(D, s)
    return {"base": base, "individual_gains": single, "sum_of_individual_gains": single.sum(),
            "measured_all_on_gain": all_on, "overestimate_if_summed": single.sum() - all_on,
            "best_subset": D[b].astype(int).tolist(), "best_subset_gain": s[b] - base,
            "pairwise_interactions": inter}


class QuadraticWorld:
    """score(z) = 100 - c ||e - sum z_i d_i||^2 (+ optional proxy noise)."""

    def __init__(self, rng, k=4, dim=30, c=None, overlap=0.5, noise=0.0):
        self.rng = rng
        self.e = rng.normal(0, 1, dim)
        u = self.e / np.linalg.norm(self.e)
        D = []
        for _ in range(k):
            r = rng.normal(0, 1, dim)
            r -= (r @ u) * u
            r /= np.linalg.norm(r)
            D.append((overlap * u + (1 - overlap) * r) * np.linalg.norm(self.e) * rng.uniform(0.15, 0.3))
        self.d = np.array(D)
        self.c = 30.0 / (self.e @ self.e) if c is None else c   # base score 70
        self.noise = noise

    def score(self, z):
        resid = self.e - np.asarray(z, float) @ self.d
        return 100.0 - self.c * resid @ resid + (self.noise * self.rng.standard_normal() if self.noise else 0.0)

    def exact_effects(self):
        main = 2 * self.c * self.d @ self.e - self.c * np.sum(self.d ** 2, 1)
        inter = -2 * self.c * self.d @ self.d.T
        np.fill_diagonal(inter, 0.0)
        return main, inter


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    args = p.parse_args(argv)
    rng = np.random.default_rng(args.seed)
    w = QuadraticWorld(rng)
    rep = additivity_report(w.score, 4)
    wn = QuadraticWorld(np.random.default_rng(args.seed), noise=0.5)
    noisy = additivity_report(wn.score, 4)
    out = {"seed": args.seed, "levers": 4, "noise_free": rep,
           "with_proxy_noise_sd_0.5": {k: noisy[k] for k in ("sum_of_individual_gains", "measured_all_on_gain",
                                                              "best_subset")}}
    print(json.dumps(_clean(out, 3), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
