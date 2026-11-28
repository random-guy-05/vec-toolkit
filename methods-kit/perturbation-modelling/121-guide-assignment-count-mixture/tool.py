#!/usr/bin/env python3
"""Methods Kit 121: assigning guides to cells with a two-component count mixture.

In a Perturb-seq or CROP-seq experiment each cell carries guide-RNA UMIs. A
cell that truly holds guide g has many UMIs for g, but every cell also has a
few from ambient RNA and barcode swapping. A fixed cut-off ("at least 1 UMI")
lets ambient counts create false assignments; a cut-off that is too high loses
real cells. This item fits, per guide, a mixture of two Poisson components
(ambient and true) by EM, with an optional per-cell depth factor, and calls a
cell positive when the posterior probability of the true component is high.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def fit_poisson_mixture(counts, size=None, n_iter=500, tol=1e-10):
    """EM for  y_i ~ (1-pi) Poisson(s_i * lam_bg) + pi Poisson(s_i * lam_sig).

    counts: (n,) non-negative integers. size: (n,) positive exposure per cell
    (default 1). Returns a dict with lam_bg < lam_sig, pi, post (posterior of
    the signal component per cell) and the log-likelihood trace.
    """
    y = np.asarray(counts, float)
    s = np.ones_like(y) if size is None else np.asarray(size, float)
    rate = y / s
    lam0 = max(float(np.median(rate)), 0.05)
    lam1 = max(float(np.quantile(rate, 0.98)), 2.0 * lam0)
    pi = 0.1
    lg = np.array([math.lgamma(v + 1.0) for v in y])
    trace = []
    for _ in range(n_iter):
        a = np.log1p(-pi) + y * np.log(s * lam0) - s * lam0 - lg
        b = np.log(pi) + y * np.log(s * lam1) - s * lam1 - lg
        m = np.maximum(a, b)
        tot = m + np.log(np.exp(a - m) + np.exp(b - m))
        post = np.exp(b - tot)
        trace.append(float(tot.sum()))
        pi = float(np.clip(post.mean(), 1e-6, 1 - 1e-6))
        lam1 = float((post * y).sum() / max((post * s).sum(), 1e-12))
        lam0 = max(float(((1 - post) * y).sum() / max(((1 - post) * s).sum(), 1e-12)), 1e-6)
        if len(trace) > 1 and abs(trace[-1] - trace[-2]) < tol * abs(trace[-1]):
            break
    if lam0 > lam1:   # keep the components ordered
        lam0, lam1, pi, post = lam1, lam0, 1 - pi, 1 - post
    return {"lam_bg": lam0, "lam_sig": lam1, "pi": pi, "post": post, "loglik": trace}


def assign_guides(C, size=None, threshold=0.5):
    """C: (cells, guides) UMI counts. Returns posterior (cells, guides) and a
    boolean call matrix; a guide is called when posterior > threshold."""
    post = np.zeros(C.shape)
    fits = []
    for g in range(C.shape[1]):
        f = fit_poisson_mixture(C[:, g], size)
        post[:, g] = f["post"]
        fits.append(f)
    return post, post > threshold, fits


def precision_recall(call, truth):
    tp = float(np.sum(call & truth))
    return tp / max(call.sum(), 1), tp / max(truth.sum(), 1)


def simulate(rng, n=4000, G=8, p_second=0.15, ambient=2.0, sig=(15, 60)):
    truth = np.zeros((n, G), bool)
    truth[np.arange(n), rng.integers(0, G, n)] = True
    two = rng.random(n) < p_second
    truth[np.arange(n)[two], rng.integers(0, G, two.sum())] = True
    depth = np.exp(rng.normal(0, 0.35, n))
    amb = ambient * rng.uniform(0.5, 1.5, G)
    lam_sig = rng.uniform(*sig, G)
    lam = np.where(truth, lam_sig, amb) * depth[:, None]
    return rng.poisson(lam), truth, depth, amb, lam_sig


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    C, truth, depth, amb, lam_sig = simulate(rng)
    post, call, fits = assign_guides(C, depth)
    p, r = precision_recall(call, truth)
    out = {"mixture": {"precision": _r(p), "recall": _r(r)}}
    for k in (1, 5, 10):
        p, r = precision_recall(C >= k, truth)
        out["threshold_ge_%d_umi" % k] = {"precision": _r(p), "recall": _r(r)}
    out["fitted_vs_true"] = [{"guide": g,
                              "ambient_true": _r(amb[g], 2), "ambient_fit": _r(fits[g]["lam_bg"], 2),
                              "signal_true": _r(lam_sig[g], 1), "signal_fit": _r(fits[g]["lam_sig"], 1),
                              "pi_true": _r(truth[:, g].mean()), "pi_fit": _r(fits[g]["pi"])}
                             for g in range(C.shape[1])]
    out["cells_with_exactly_one_guide_called"] = _r((call.sum(1) == 1).mean())
    out["cells_with_exactly_one_guide_true"] = _r((truth.sum(1) == 1).mean())
    return {"item": "121-guide-assignment-count-mixture", "seed": seed, "n_cells": int(C.shape[0]), **out}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
