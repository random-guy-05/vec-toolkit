#!/usr/bin/env python3
"""Methods Kit 151: feed-forward loop motifs, pulse and delay dynamics (teach).

A feed-forward loop (FFL) has a regulator X that controls a target Z both directly and through an
intermediate Y (X -> Y -> Z and X -> Z). Two forms are common in transcription networks:
  coherent type 1 (C1)   both paths activate Z. With AND logic Z switches on only after Y has
                         accumulated, so short input pulses are ignored (sign-sensitive delay,
                         persistence detection); with OR logic the delay is on switch-off instead.
  incoherent type 1 (I1) X activates Z, Y represses it. Z rises fast and is then cut back when Y
                         arrives, giving a pulse and a faster rise than simple regulation.

We use the step-function (logic) approximation: a regulator acts when it is above its threshold.
Between switching events each gene obeys dG/dt = beta - alpha G with constant beta, which has the
exact solution G(t + dt) = beta/alpha + (G(t) - beta/alpha) exp(-alpha dt), so the only numerical
error is the time grid of the switches. Closed forms for delays and peaks follow directly.

All data are synthetic. NumPy + stdlib only.
"""
import argparse
import json

import numpy as np

KINDS = ("simple", "c1_and", "c1_or", "i1")


def _r(x, d=4):
    return float(round(float(x), d))


def simulate(signal, kind, dt=0.001, alpha_y=1.0, alpha_z=1.0, beta_y=1.0, beta_z=1.0, k_yz=0.5,
             i1_leak=0.2):
    """Simulate Y and Z for a binary input signal of shape (..., steps).

    X is active exactly when the signal is 1 (fast signal binding). Y is produced at beta_y while X
    is active. Z production for each kind:
      simple  beta_z * X                                (direct regulation, no Y)
      c1_and  beta_z * X * [Y > k_yz]
      c1_or   beta_z * max(X, [Y > k_yz])
      i1      beta_z * X * (1 if Y <= k_yz else i1_leak) (Y represses Z down to a fraction)
    Returns (Y, Z), each of the same shape as signal; both start at 0.
    """
    s = np.asarray(signal, float)
    Y = np.zeros(s.shape)
    Z = np.zeros(s.shape)
    y = np.zeros(s.shape[:-1])
    z = np.zeros(s.shape[:-1])
    ey, ez = np.exp(-alpha_y * dt), np.exp(-alpha_z * dt)
    for t in range(s.shape[-1]):
        x = s[..., t]
        y_on = (y > k_yz).astype(float)
        if kind == "simple":
            pz = beta_z * x
        elif kind == "c1_and":
            pz = beta_z * x * y_on
        elif kind == "c1_or":
            pz = beta_z * np.maximum(x, y_on)
        elif kind == "i1":
            pz = beta_z * x * np.where(y_on > 0, i1_leak, 1.0)
        else:
            raise ValueError(kind)
        py = beta_y * x
        y = py / alpha_y + (y - py / alpha_y) * ey
        z = pz / alpha_z + (z - pz / alpha_z) * ez
        Y[..., t] = y
        Z[..., t] = z
    return Y, Z


def step_signal(t_on, t_off, t_end, dt=0.001):
    t = np.arange(int(round(t_end / dt))) * dt
    return t, ((t >= t_on) & (t < t_off)).astype(float)


def half_time(t, z, t0):
    """Time after t0 for z to cover half the way from z(t0) to its final value."""
    i0 = np.searchsorted(t, t0)
    start, end = z[i0], z[-1]
    mid = 0.5 * (start + end)
    after = z[i0:]
    hit = np.nonzero(after >= mid)[0] if end > start else np.nonzero(after <= mid)[0]
    return float(t[i0 + hit[0]] - t0)


def threshold_crossing_time(alpha, beta, k):
    """Time for a gene starting at 0 with production beta to reach k (closed form)."""
    return float(np.log(1.0 / (1.0 - k * alpha / beta)) / alpha)


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    dt = 0.001
    out = {"item": "151-feed-forward-loop-pulse-delay-dynamics", "seed": seed,
           "parameters": {"alpha_y": 1.0, "alpha_z": 1.0, "beta_y": 1.0, "beta_z": 1.0, "k_yz": 0.5,
                          "i1_leak": 0.2}}
    t_delay = threshold_crossing_time(1.0, 1.0, 0.5)
    out["closed_form_y_threshold_delay"] = _r(t_delay)
    # step on at t = 1, off at t = 11; half-times of the on and off responses
    t, s = step_signal(1.0, 11.0, 21.0, dt)
    resp = {}
    for kind in KINDS:
        _, z = simulate(s, kind, dt)
        on_part = t < 11.0
        resp[kind] = {"on_half_time": _r(half_time(t[on_part], z[on_part], 1.0), 3),
                      "off_half_time": _r(half_time(t, z, 11.0), 3)}
    out["step_response_half_times"] = resp
    out["closed_form_c1_and_on_half_time"] = _r(t_delay + np.log(2.0), 3)

    # incoherent FFL: pulse then lower steady state, and faster rise than simple regulation with
    # the same steady state (beta_z = i1_leak)
    _, z_i1 = simulate(s, "i1", dt)
    _, z_slow = simulate(s, "simple", dt, beta_z=0.2)
    win = (t >= 1.0) & (t < 11.0)
    out["i1_ffl"] = {"peak": _r(z_i1[win].max(), 3), "closed_form_peak": _r(1 - np.exp(-t_delay), 3),
                     "steady_state": _r(z_i1[t < 11.0][-1], 3),
                     "time_to_half_steady_state": _r(np.argmax(z_i1[win] >= 0.1) * dt, 3),
                     "simple_regulation_same_steady_state_time": _r(np.argmax(z_slow[win] >= 0.1) * dt, 3)}

    # persistence detection: pulses of increasing length, peak Z
    durations = [0.25, 0.5, 0.75, 1.0, 1.5, 2.0]
    pulses = np.array([step_signal(0.0, d, 5.0, dt)[1] for d in durations])
    _, z_simple = simulate(pulses, "simple", dt)
    _, z_and = simulate(pulses, "c1_and", dt)
    out["peak_z_by_pulse_length"] = {"%.2f" % d: {"simple": _r(a, 3), "c1_and": _r(b, 3)}
                                     for d, a, b in zip(durations, z_simple.max(1), z_and.max(1))}

    # filtering spurious input pulses of random length (exponential, mean 0.4)
    n, mean_len, thresh = 400, 0.4, 0.2
    lens = rng.exponential(mean_len, n)
    sig = np.array([step_signal(0.0, d, 4.0, dt)[1] for d in np.minimum(lens, 3.0)])
    _, zs = simulate(sig, "simple", dt)
    _, za = simulate(sig, "c1_and", dt)
    need_simple = -np.log(1 - thresh)                      # pulse length for simple Z to reach thresh
    out["spurious_pulse_filtering"] = {
        "n_pulses": n, "mean_length": mean_len, "z_threshold": thresh,
        "fraction_responding_simple": _r((zs.max(1) > thresh).mean(), 3),
        "expected_simple": _r(np.exp(-need_simple / mean_len), 3),
        "fraction_responding_c1_and": _r((za.max(1) > thresh).mean(), 3),
        "expected_c1_and": _r(np.exp(-(t_delay + need_simple) / mean_len), 3)}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(argv)
    print(json.dumps(run_demo(a.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
