#!/usr/bin/env python3
"""Methods Kit 164: clock and wavefront, somite size from period and front speed.

Cells along the body axis carry a molecular oscillator (the segmentation
clock). A determination front sweeps along the axis at speed v. When the
front reaches a cell, the cell freezes its clock phase; cells that freeze in
the same clock cycle form one segment. If all clocks are in phase the
segment length is v * T (front speed times clock period). If the clock phase
varies along the axis as a travelling wave, phi(x, t) = 2 pi (t - x / c) / T
(c > 0 means the wave travels in the direction the front moves), the length
becomes v T / (1 - v / c): a Doppler-like correction. Waves that run
against the front (c < 0) shorten segments.

Toy model: a one-dimensional row of independent phase oscillators and a front
of fixed speed. It has no cell-cell coupling, no growth and no gene network.
All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np


def _r(x, d=4):
    return float(round(float(x), d))


def predicted_somite_length(T, v, c=None):
    """v T for in-phase clocks; v T / (1 - v / c) for a phase wave of speed c."""
    return v * T if c is None else v * T / (1.0 - v / c)


def simulate_frozen_phases(rng, n_cells, dx, T, v, c=None, sd_period=0.0, dt=None):
    """Time-step the clocks and freeze each cell when the front passes it.

    Cell j sits at x_j = j dx. The front is at x_f(t) = v t. At time t every
    cell with x_j > x_f still oscillates: phi_j += (2 pi / T_j) dt, where T_j is
    that cell's period T (1 + sd_period * N(0, 1)). The initial phase is
    -2 pi x_j / (c T) for a phase wave of speed c, else 0. A cell stops when
    x_f >= x_j and keeps the phase it had. dt defaults to T / 400, which puts
    the freezing time (and so the segment edge) within v T / 400 of exact.
    Returns the frozen phases in cycles (phase / 2 pi).
    """
    dt = T / 400.0 if dt is None else dt
    x = np.arange(n_cells) * dx
    Tj = T * (1.0 + sd_period * rng.standard_normal(n_cells))
    phase = np.zeros(n_cells) if c is None else -x / (c * T)       # cycles
    active = np.ones(n_cells, bool)
    t = 0.0
    t_end = x[-1] / v + dt
    while t <= t_end and active.any():
        front = v * t
        active &= x > front
        phase[active] += dt / Tj[active]
        t += dt
    return phase


def segment_edges(frozen_cycles, dx):
    """Positions where the integer part of the frozen phase (cycle number)
    changes, i.e. the segment boundaries."""
    k = np.floor(frozen_cycles).astype(int)
    idx = np.nonzero(np.diff(k) != 0)[0]
    return (idx + 0.5) * dx


def segment_lengths(frozen_cycles, dx):
    e = segment_edges(frozen_cycles, dx)
    return np.diff(e)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    T, v, dx, n = 30.0, 2.0, 0.25, 2400                  # minutes, um/min, um, cells (600 um body axis)
    out = {"item": "164-clock-and-wavefront-somites", "seed": seed, "period_min": T,
           "front_speed_um_per_min": v, "cell_size_um": dx, "axis_um": n * dx}

    rows = {}
    for label, TT, vv, cc in (("base", T, v, None), ("front_twice_as_fast", T, 2 * v, None),
                              ("clock_period_halved", T / 2, v, None),
                              ("wave_with_front_c=+10", T, v, 10.0),
                              ("wave_against_front_c=-10", T, v, -10.0)):
        f = simulate_frozen_phases(rng, n, dx, TT, vv, cc)
        L = segment_lengths(f, dx)[1:-1]
        rows[label] = {"mean_length_um": _r(L.mean(), 3), "predicted_um": _r(predicted_somite_length(TT, vv, cc), 3),
                       "n_segments": int(len(L) + 2)}
    out["segment_length"] = rows

    noise = {}
    ideal = int(np.ceil(n * dx / predicted_somite_length(T, v))) - 1
    for sd in (0.0, 0.005, 0.02, 0.05):
        edges = []
        for _ in range(10):
            f = simulate_frozen_phases(rng, n, dx, T, v, sd_period=sd, dt=T / 100)
            edges.append(len(segment_edges(f, dx)))
        noise["sd_period=%.3f" % sd] = {"mean_edges_found": _r(np.mean(edges), 2), "ideal_edges": ideal}
    out["period_variation_between_uncoupled_cells"] = noise
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
