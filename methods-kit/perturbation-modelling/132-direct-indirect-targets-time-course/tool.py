#!/usr/bin/env python3
"""Methods Kit 132: direct versus indirect targets from a knockdown time course.

After a fast, inducible loss of a regulator (a degron, an inducible CRISPRi
system), genes that the regulator controls directly start to change first.
Genes that depend on those targets follow later because the change has to pass
through one more step of transcription and RNA turnover. For a first-order
response to a step, the time to half of the final change is ln(2) / k, and
each extra step of a cascade adds delay. This item measures the half-response
time of every responding gene on a time grid and splits genes into early
(direct) and late (indirect) groups with a one-dimensional two-means split of
log half-times.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np


def _r(x, d=3):
    return float(round(float(x), d))


def half_time(times, curve, plateau):
    """First time the normalised curve curve/plateau crosses 0.5 (linear interpolation).
    NaN if it never does."""
    c = curve / plateau
    i = np.nonzero(c >= 0.5)[0]
    if len(i) == 0:
        return float("nan")
    i = int(i[0])
    if i == 0:
        return float(times[0] * 0.5 / max(c[0], 1e-12))
    t0, t1, c0, c1 = times[i - 1], times[i], c[i - 1], c[i]
    return float(t0 + (0.5 - c0) * (t1 - t0) / (c1 - c0))


def two_means_1d(v):
    """Best split of sorted 1D values into two groups minimising within-group squared error.
    Returns (threshold, labels with 0 for the lower group)."""
    o = np.argsort(v)
    s = v[o]
    best, cut = np.inf, 1
    for c in range(1, len(s)):
        sse = ((s[:c] - s[:c].mean()) ** 2).sum() + ((s[c:] - s[c:].mean()) ** 2).sum()
        if sse < best:
            best, cut = sse, c
    thr = 0.5 * (s[cut - 1] + s[cut])
    return float(thr), (v > thr).astype(int)


def simulate_cascade(times, k_direct, k_indirect, effect_direct, effect_indirect, dt=0.01):
    """Step loss of the regulator at t = 0. A direct target relaxes to its new level at rate k.
    An indirect target relaxes at rate k_i towards a level that tracks its (direct) regulator.
    Euler integration on a fine grid, sampled at `times`."""
    T = times.max()
    steps = int(T / dt) + 1
    grid = np.arange(steps) * dt
    xd = np.zeros((steps, len(k_direct)))
    xi = np.zeros((steps, len(k_indirect)))
    for s in range(1, steps):
        xd[s] = xd[s - 1] + dt * k_direct * (effect_direct - xd[s - 1])
        # each indirect gene follows direct gene (index j % n_direct), scaled
        reg = xd[s - 1][np.arange(len(k_indirect)) % len(k_direct)] / effect_direct[np.arange(len(k_indirect)) % len(k_direct)]
        xi[s] = xi[s - 1] + dt * k_indirect * (effect_indirect * reg - xi[s - 1])
    idx = np.round(times / dt).astype(int)
    return xd[idx], xi[idx]


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    times = np.arange(0.5, 24.01, 0.5)
    n_d, n_i, n_null = 30, 30, 60
    kd = rng.uniform(0.6, 1.0, n_d)
    ki = rng.uniform(0.6, 1.0, n_i)
    ed = rng.choice([-1.0, 1.0], n_d) * rng.uniform(1.0, 2.0, n_d)
    ei = rng.choice([-1.0, 1.0], n_i) * rng.uniform(1.0, 2.0, n_i)
    xd, xi = simulate_cascade(times, kd, ki, ed, ei)
    noise = 0.1
    Y = np.hstack([xd, xi, np.zeros((len(times), n_null))]) + rng.normal(0, noise, (len(times), n_d + n_i + n_null))
    truth = np.array([0] * n_d + [1] * n_i + [-1] * n_null)
    plateau = Y[-6:].mean(0)
    responding = np.abs(plateau) > 5 * noise / math.sqrt(6)
    # smooth with a 3-point moving average before locating the half-time
    Ys = np.vstack([Y[:1], (Y[:-2] + Y[1:-1] + Y[2:]) / 3, Y[-1:]])
    th = np.array([half_time(times, Ys[:, g], plateau[g]) if responding[g] else np.nan for g in range(Y.shape[1])])
    ok = responding & ~np.isnan(th)
    thr, lab = two_means_1d(np.log(th[ok]))
    pred = np.full(len(truth), -1)
    pred[ok] = lab
    sel = truth >= 0
    return {"item": "132-direct-indirect-targets-time-course", "seed": seed,
            "genes": {"direct": n_d, "indirect": n_i, "unchanged": n_null},
            "responding_called": int(responding.sum()),
            "unchanged_called_responding": int(responding[truth < 0].sum()),
            "median_half_time_hours": {"direct": _r(np.nanmedian(th[truth == 0])), "indirect": _r(np.nanmedian(th[truth == 1])),
                                       "first_order_prediction_median_direct": _r(np.median(math.log(2) / kd))},
            "split_threshold_hours": _r(math.exp(thr)),
            "classification_accuracy_on_changed_genes": _r((pred[sel] == truth[sel]).mean())}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
