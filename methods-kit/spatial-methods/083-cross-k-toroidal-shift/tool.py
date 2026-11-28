#!/usr/bin/env python3
"""Methods Kit 083: cross-type K function with a toroidal-shift null.

Question: are cells of type A found near cells of type B more (or less) often
than chance? The null must keep each type's own spatial structure and destroy
only the relationship between them. Shuffling labels across the pooled cells
does not do that: if A and B are each clustered, shuffled labels spread the
clustering of one type over the other and the test rejects too often. The
toroidal shift (Lotwick & Silverman, 1982) translates the whole B pattern by a
random vector, wrapping around the window, which keeps A and B intact. K is
computed with periodic distances so the wrap needs no edge correction.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def torus_dist(A, B, window):
    L = np.asarray(window, float)
    d = np.abs(A[:, None, :] - B[None, :, :])
    d = np.minimum(d, L - d)
    return np.sqrt((d * d).sum(2))


def cross_k_torus(A, B, window, r):
    """K_AB(r) = area / (nA nB) * #{(i, j): periodic distance <= r}. Needs r <= min(window)/2."""
    r = np.asarray(r, float)
    if r.max() > min(window) / 2 + 1e-12:
        raise ValueError("r must not exceed half the shorter window side")
    d = np.sort(torus_dist(A, B, window).ravel())
    return window[0] * window[1] * np.searchsorted(d, r, side="right") / (len(A) * len(B))


def shifted(B, window, rng):
    return np.mod(B + rng.random(2) * np.asarray(window), window)


def _stat_p(obs, nulls):
    c = nulls.mean(0)
    t_obs = np.max(np.abs(obs - c))
    t_null = np.max(np.abs(nulls - c), axis=1)
    return (1 + np.sum(t_null >= t_obs)) / (len(nulls) + 1), float(np.mean(obs - c))


def cross_k_test(A, B, window, r, n_null, rng, null="shift"):
    """Monte Carlo test on L_AB(r) = sqrt(K_AB / pi). null: 'shift' (toroidal
    shift of B) or 'labels' (random relabelling of the pooled cells with
    the same counts). Returns p-value, sign of the mean deviation, and curves."""
    L = lambda a, b: np.sqrt(cross_k_torus(a, b, window, r) / np.pi)
    obs = L(A, B)
    nulls = []
    P = np.vstack([A, B])
    for _ in range(n_null):
        if null == "shift":
            nulls.append(L(A, shifted(B, window, rng)))
        elif null == "labels":
            idx = rng.permutation(len(P))
            nulls.append(L(P[idx[:len(A)]], P[idx[len(A):]]))
        else:
            raise ValueError("null must be 'shift' or 'labels'")
    nulls = np.array(nulls)
    p, sign = _stat_p(obs, nulls)
    return {"p": float(p), "mean_dev": sign, "obs": obs, "null_mean": nulls.mean(0)}


def thomas(kappa, mu, sigma, window, rng):
    """Cluster process on the torus (offspring wrapped), so it is stationary."""
    n_par = rng.poisson(kappa * window[0] * window[1])
    par = rng.random((n_par, 2)) * window
    k = rng.poisson(mu, n_par)
    pts = np.repeat(par, k, axis=0) + rng.normal(0, sigma, (int(k.sum()), 2))
    return par, np.mod(pts, window)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    window = np.array([1.5, 1.0])
    r = np.linspace(0.03, 0.2, 6)

    def scenario(name):
        if name == "independent_clustered":
            return thomas(20, 8, 0.04, window, rng)[1], thomas(20, 8, 0.04, window, rng)[1]
        if name == "independent_uniform":
            return rng.random((250, 2)) * window, rng.random((250, 2)) * window
        par, off = thomas(25, 8, 0.03, window, rng)            # B clustered around A
        if name == "attraction":
            return par, off
        far = rng.random((600, 2)) * window                      # avoidance: B kept away from A
        far = far[torus_dist(far, par, window).min(1) > 0.07]
        return par, far

    rows = {}
    for name in ("independent_uniform", "independent_clustered", "attraction", "avoidance"):
        rej = {"shift": 0, "labels": 0}
        reps = 14
        for _ in range(reps):
            A, B = scenario(name)
            for nl in rej:
                rej[nl] += cross_k_test(A, B, window, r, 39, rng, nl)["p"] <= 0.05
        A, B = scenario(name)
        t = cross_k_test(A, B, window, r, 99, rng, "shift")
        rows[name] = {"rejection_rate_shift_null": _r(rej["shift"] / reps, 2),
                      "rejection_rate_label_shuffle_null": _r(rej["labels"] / reps, 2),
                      "example_p_shift": _r(t["p"], 3),
                      "example_mean_L_dev": _r(t["mean_dev"], 4)}
    return {"item": "083-cross-k-toroidal-shift", "seed": seed, "window": window.tolist(),
            "replicates_per_scenario": 14, "nominal_level": 0.05, "scenarios": rows}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
