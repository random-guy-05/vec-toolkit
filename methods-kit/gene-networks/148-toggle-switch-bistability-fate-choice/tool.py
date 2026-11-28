#!/usr/bin/env python3
"""Methods Kit 148: toggle-switch bistability and noise-driven fate choice (teach).

Two genes that repress each other form a toggle switch:
    dx/dt = a (1 + beta) / (1 + y^n) - x,      dy/dt = a / (1 + x^n) - y.
With weak repression the cell has one state with both genes at the same level. Past a critical
strength the symmetric state turns into a saddle and two stable states appear, one for each
fate. This is the minimal model of a binary lineage decision, such as two competing lineage
transcription factors in a progenitor cell. The item finds all fixed points and their stability
exactly, gives the closed form of the bifurcation, and simulates noisy cells to show fate choice,
the effect of a small bias, and noise-driven switching.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def fixed_points(a, n=2.0, beta=0.0, grid=20001):
    """All fixed points (x, y, stable) of the toggle switch.

    With f(u) = a / (1 + u^n), a fixed point has y = f(x) and x = (1 + beta) f(y). That is one
    equation in one unknown, g(x) = (1 + beta) f(f(x)) - x = 0, whose roots are found by a
    sign-change scan plus bisection.
    """
    f = lambda u: a / (1.0 + u ** n)
    g = lambda x: (1.0 + beta) * f(f(x)) - x
    xs = np.linspace(0.0, a * (1.0 + beta), grid)
    gv = g(xs)
    roots = []
    for k in np.nonzero(gv[:-1] * gv[1:] <= 0)[0]:
        lo, hi = xs[k], xs[k + 1]
        for _ in range(80):
            mid = 0.5 * (lo + hi)
            if g(lo) * g(mid) <= 0:
                hi = mid
            else:
                lo = mid
        roots.append(0.5 * (lo + hi))
    roots = [r for i, r in enumerate(roots) if i == 0 or r - roots[i - 1] > 1e-9]   # grid-point roots appear twice
    out = []
    for x in roots:
        y = f(x)
        ev = jacobian_eigenvalues(x, y, a, n, beta)
        out.append((float(x), float(y), bool(np.all(ev.real < 0))))
    return out


def jacobian_eigenvalues(x, y, a, n=2.0, beta=0.0):
    """Eigenvalues -1 +/- sqrt(sx sy) of the 2x2 Jacobian at (x, y)."""
    sx = a * n * x ** (n - 1) / (1 + x ** n) ** 2        # |d y-production / d x|
    sy = (1 + beta) * a * n * y ** (n - 1) / (1 + y ** n) ** 2
    return np.linalg.eigvals(np.array([[-1.0, -sy], [-sx, -1.0]]))


def symmetric_fixed_point(a, n=2.0):
    """Root of x (1 + x^n) = a by bisection (the point with x = y when beta = 0)."""
    lo, hi = 0.0, a
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if mid * (1 + mid ** n) < a:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def critical_strength(n=2.0):
    """Closed-form production rate a_c at which the symmetric state loses stability.

    There the loop gain n x^n / (1 + x^n) equals 1, so x_c^n = 1 / (n - 1) and a_c = x_c (1 + x_c^n).
    """
    xc = (1.0 / (n - 1.0)) ** (1.0 / n)
    return xc * (1.0 + xc ** n)


def simulate_cells(a, n, beta, sigma, n_cells, t_end, dt, rng, start=None):
    """Euler-Maruyama with additive noise; each cell has independent noise. Returns (x, y)."""
    if start is None:
        x = np.full(n_cells, symmetric_fixed_point(a, n))
        y = x.copy()
    else:
        x = np.full(n_cells, float(start[0]))
        y = np.full(n_cells, float(start[1]))
    sq = sigma * np.sqrt(dt)
    for _ in range(int(round(t_end / dt))):
        dx = a * (1 + beta) / (1 + y ** n) - x
        dy = a / (1 + x ** n) - y
        x = np.maximum(x + dx * dt + sq * rng.normal(size=n_cells), 0.0)
        y = np.maximum(y + dy * dt + sq * rng.normal(size=n_cells), 0.0)
    return x, y


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n = 2.0
    out = {"item": "148-toggle-switch-bistability-fate-choice", "seed": seed, "hill_coefficient": n,
           "critical_a_closed_form": _r(critical_strength(n))}
    fp = {}
    for a in (1.5, 2.5, 4.0):
        pts = fixed_points(a, n)
        fp["a=%.1f" % a] = [{"x": _r(x, 3), "y": _r(y, 3), "stable": s} for x, y, s in pts]
    out["fixed_points"] = fp
    a = 3.0
    xs, ys = simulate_cells(a, n, 0.0, 0.25, 600, 40.0, 0.02, rng)
    out["fate_choice_from_symmetric_state_a=3"] = {
        "fraction_x_high": _r((xs > ys).mean(), 3),
        "mean_gap_abs_x_minus_y": _r(np.abs(xs - ys).mean(), 3),
        "fraction_undecided_gap_below_0.5": _r((np.abs(xs - ys) < 0.5).mean(), 3)}
    bias = {}
    for beta in (-0.1, -0.03, 0.0, 0.03, 0.1):
        x, y = simulate_cells(a, n, beta, 0.25, 600, 40.0, 0.02, rng)
        bias["beta=%+.2f" % beta] = _r((x > y).mean(), 3)
    out["fraction_x_high_by_bias"] = bias
    x, y = simulate_cells(1.5, n, 0.0, 0.25, 600, 40.0, 0.02, rng)
    out["monostable_a=1.5_mean_abs_gap"] = _r(np.abs(x - y).mean(), 3)
    stable = [p for p in fixed_points(a, n) if p[2]]
    xh = max(stable, key=lambda p: p[0])
    sw = {}
    for sigma in (0.1, 0.2, 0.3, 0.4):
        x, y = simulate_cells(a, n, 0.0, sigma, 400, 100.0, 0.02, rng, start=(xh[0], xh[1]))
        sw["sigma=%.1f" % sigma] = _r((y > x).mean(), 3)
    out["fraction_switched_after_t_100_from_x_high"] = sw
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
