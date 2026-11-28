#!/usr/bin/env python3
"""Methods Kit 081: Ripley's K and L with edge correction and simulation envelopes.

K(r) is the average number of other cells within distance r of a cell, divided
by the overall density. Under complete spatial randomness (CSR) K(r) = pi r^2;
clustering raises it, regular spacing lowers it. Cells near the edge of the
tissue window lose neighbours outside the window, so a naive estimate is biased
low. This item implements Ripley's isotropic edge correction for a rectangle
(exact circle-arc geometry, including corners), the variance-stabilised
L(r) = sqrt(K / pi), and a Monte Carlo envelope test against CSR.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def circle_fraction_inside(x, y, d, W, H):
    """Fraction of the circle of radius d around (x, y) that lies in [0,W] x [0,H].

    Each side closer than d removes an angular interval of half-width
    arccos(a/d); adjacent sides whose corner is inside the circle overlap by
    alpha1 + alpha2 - pi/2, which is added back. Valid for d <= min(W, H) / 2.
    """
    x, y, d = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(d, float))
    ds = np.maximum(d, 1e-12)
    al = lambda a: np.arccos(np.minimum(a / ds, 1.0))
    a0, a1, b0, b1 = al(x), al(W - x), al(y), al(H - y)
    out = 2 * (a0 + a1 + b0 + b1)
    for a in (a0, a1):
        for b in (b0, b1):
            out = out - np.maximum(0.0, a + b - np.pi / 2)
    return 1.0 - out / (2 * np.pi)


def pair_table(X, window, rmax):
    """Distances d_ij <= rmax (i != j) and their Ripley weights 1 / fraction-inside."""
    W, H = window
    if rmax > min(W, H) / 2 + 1e-12:
        raise ValueError("r must not exceed half the shorter window side")
    X = np.asarray(X, float)
    D = np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(2))
    i, j = np.nonzero((D <= rmax) & ~np.eye(len(X), dtype=bool))
    d = D[i, j]
    w = 1.0 / circle_fraction_inside(X[i, 0], X[i, 1], d, W, H)
    return d, w


def ripley_k(X, window, r, edge_correction=True):
    """K-hat(r) = A / (n (n-1)) * sum_{i != j} w_ij 1[d_ij <= r]."""
    r = np.asarray(r, float)
    n = len(X)
    d, w = pair_table(X, window, float(r.max()))
    if not edge_correction:
        w = np.ones_like(w)
    o = np.argsort(d)
    cs = np.concatenate([[0.0], np.cumsum(w[o])])
    cnt = cs[np.searchsorted(d[o], r, side="right")]
    return window[0] * window[1] * cnt / (n * (n - 1))


def l_function(K):
    return np.sqrt(np.maximum(K, 0.0) / np.pi)


def csr(n, window, rng):
    return rng.random((n, 2)) * np.asarray(window)


def thomas(kappa, mu, sigma, window, rng):
    """Thomas cluster process: Poisson parents (intensity kappa), Poisson(mu)
    offspring with isotropic Gaussian displacement sigma; parents are drawn in a
    margin around the window so the process is stationary inside it."""
    W, H = window
    m = 4 * sigma
    n_par = rng.poisson(kappa * (W + 2 * m) * (H + 2 * m))
    par = rng.random((n_par, 2)) * [W + 2 * m, H + 2 * m] - m
    k = rng.poisson(mu, n_par)
    pts = np.repeat(par, k, axis=0) + rng.normal(0, sigma, (int(k.sum()), 2))
    keep = (pts[:, 0] >= 0) & (pts[:, 0] <= W) & (pts[:, 1] >= 0) & (pts[:, 1] <= H)
    return pts[keep]


def thomas_k(r, kappa, sigma):
    """Closed form K(r) = pi r^2 + (1 - exp(-r^2 / (4 sigma^2))) / kappa."""
    r = np.asarray(r, float)
    return np.pi * r ** 2 + (1 - np.exp(-r ** 2 / (4 * sigma ** 2))) / kappa


def hard_core(n, dmin, window, rng, max_tries=200000):
    """Random sequential inhibition: no two points closer than dmin."""
    pts = np.zeros((0, 2))
    cand = rng.random((max_tries, 2)) * np.asarray(window)
    for c in cand:
        if len(pts) == 0 or np.min(((pts - c) ** 2).sum(1)) >= dmin ** 2:
            pts = np.vstack([pts, c])
            if len(pts) == n:
                break
    return pts


def envelope_test(X, window, r, n_sim, rng):
    """Monte Carlo test of CSR (n fixed). Returns observed L - r, the pointwise
    envelope of n_sim simulations, and the p-value of T = max_r |L - r|
    (valid because the observation is exchangeable with the simulations
    under the null: p = (1 + #{T_sim >= T_obs}) / (n_sim + 1))."""
    r = np.asarray(r, float)
    obs = l_function(ripley_k(X, window, r)) - r
    sims = np.array([l_function(ripley_k(csr(len(X), window, rng), window, r)) - r for _ in range(n_sim)])
    t_obs = np.max(np.abs(obs))
    t_sim = np.max(np.abs(sims), axis=1)
    p = (1 + np.sum(t_sim >= t_obs)) / (n_sim + 1)
    return {"obs": obs, "lo": sims.min(0), "hi": sims.max(0), "p": float(p)}


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    window = (2.0, 1.0)
    r = np.linspace(0.02, 0.2, 7)
    kappa, mu, sigma = 20.0, 8.0, 0.03
    patterns = {
        "csr": csr(300, window, rng),
        "clustered": thomas(kappa, mu, sigma, window, rng),
        "regular": hard_core(300, 0.035, window, rng),
    }
    res = {}
    for name, X in patterns.items():
        t = envelope_test(X, window, r, 99, rng)
        res[name] = {"n": int(len(X)),
                     "L_minus_r": [_r(v, 4) for v in t["obs"]],
                     "envelope_lo": [_r(v, 4) for v in t["lo"]],
                     "envelope_hi": [_r(v, 4) for v in t["hi"]],
                     "monte_carlo_p": _r(t["p"], 3)}
    # edge-correction bias on CSR: mean K-hat / (pi r^2) over many patterns
    ra = np.array([0.1, 0.2, 0.25])
    ks_c, ks_n = [], []
    for _ in range(60):
        X = csr(150, window, rng)
        ks_c.append(ripley_k(X, window, ra) / (np.pi * ra ** 2))
        ks_n.append(ripley_k(X, window, ra, edge_correction=False) / (np.pi * ra ** 2))
    bias = {"r": [float(v) for v in ra],
            "corrected_ratio": [_r(v, 3) for v in np.mean(ks_c, 0)],
            "naive_ratio": [_r(v, 3) for v in np.mean(ks_n, 0)]}
    # clustered process against its closed form
    Ks = np.mean([ripley_k(thomas(kappa, mu, sigma, window, rng), window, r) for _ in range(30)], axis=0)
    thomas_check = {"estimated_K": [_r(v, 4) for v in Ks],
                    "closed_form_K": [_r(v, 4) for v in thomas_k(r, kappa, sigma)]}
    return {"item": "081-ripley-k-l-envelopes", "seed": seed, "window": list(window),
            "r": [_r(v, 3) for v in r], "patterns": res,
            "mean_K_over_pi_r2_for_CSR": bias, "thomas_process_check": thomas_check}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
