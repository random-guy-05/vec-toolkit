#!/usr/bin/env python3
"""Toolkit 036: cell-state composition distance (Jensen-Shannon) and its resolution floor.

Assign predicted and true cells to K states (nearest centroid of a k-means fit
on the truth), compare state proportions by JS divergence in bits. The JS of
two finite samples from the *same* composition is not zero: about (K-1)/(4n ln 2)
bits for two samples of n cells. Finer state resolution raises this floor, so
the choice of K decides whether a real composition shift is visible.
"""
import argparse
import json
import math

import numpy as np


def kmeans(x, k, rng, iters=50):
    c = [x[rng.integers(len(x))]]
    for _ in range(1, k):  # k-means++ seeding
        d = np.min([((x - ci) ** 2).sum(1) for ci in c], 0)
        c.append(x[rng.choice(len(x), p=d / d.sum())])
    c = np.array(c)
    for _ in range(iters):
        lab = assign(x, c)
        new = np.array([x[lab == j].mean(0) if np.any(lab == j) else c[j] for j in range(k)])
        if np.allclose(new, c):
            break
        c = new
    return c


def assign(x, c):
    return np.argmin(((x[:, None, :] - c[None]) ** 2).sum(2), 1)


def proportions(labels, k, pseudocount=0.0):
    p = np.bincount(labels, minlength=k) + pseudocount
    return p / p.sum()


def js_bits(p, q):
    m = 0.5 * (p + q)
    def kl(a):
        nz = a > 0
        return float(np.sum(a[nz] * np.log2(a[nz] / m[nz])))
    return 0.5 * kl(p) + 0.5 * kl(q)


def js_floor_bits(k, n):
    """Small-sample approximation of E[JS] for two independent n-cell samples, same composition."""
    return (k - 1) / (4 * n * math.log(2))


def cells(rng, n, props, centres, sd=1.0):
    lab = rng.choice(len(props), n, p=props)
    return centres[lab] + sd * rng.normal(size=(n, centres.shape[1]))


def run(seed=7, n=600):
    rng = np.random.default_rng(seed)
    centres = rng.normal(size=(8, 10)) * 3.0
    props = np.array([0.25, 0.2, 0.15, 0.12, 0.1, 0.08, 0.06, 0.04])
    shifted = props.copy()
    shifted[0] -= 0.08
    shifted[7] += 0.08
    truth = cells(rng, n, props, centres)
    rep = cells(rng, n, props, centres)
    shf = cells(rng, n, shifted, centres)
    rows = []
    for k in (2, 4, 8, 16, 32):
        c = kmeans(truth, k, rng)
        pt = proportions(assign(truth, c), k)
        jr = js_bits(proportions(assign(rep, c), k), pt)
        js = js_bits(proportions(assign(shf, c), k), pt)
        rows.append({"K": k, "js_replicate": round(jr, 5), "js_shifted_8pct": round(js, 5),
                     "floor_approx": round(js_floor_bits(k, n), 5),
                     "shift_over_floor": round(js / js_floor_bits(k, n), 2)})
    return {"item": "036-composition-js-distance", "seed": seed, "n_cells": n,
            "true_states": 8, "by_K": rows,
            "note": "illustrative reimplementation; check veckit for the official definition of any composition metric"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
