"""Methods Kit 175 — Dose versus duration: temporal integration of morphogen signals."""
import argparse
import json

import numpy as np


def receptor_response(concentration, dt, tau, half_saturation, initial=0.0):
    """Exact first-order response over equal time bins of fixed concentration."""
    samples = np.asarray(concentration, dtype=float)
    if samples.ndim != 1 or np.any(samples < 0) or min(dt, tau, half_saturation) <= 0:
        raise ValueError("use a nonnegative input vector and positive time and saturation scales")
    target = samples / (half_saturation + samples)
    weight = -np.expm1(-dt / tau)
    out = np.empty(samples.size + 1)
    out[0] = initial
    for index, value in enumerate(target):
        out[index + 1] = out[index] + weight * (value - out[index])
    return out


def run_demo(seed):
    rng = np.random.default_rng(seed)
    amount = rng.uniform(5.5, 6.5)
    dt = 0.05
    t = np.arange(240) * dt
    threshold = 0.45
    rows = {}
    for name, duration in (("brief_high", 1.0), ("sustained_low", 4.0)):
        input_signal = (amount / duration) * (t < duration)
        receptor = receptor_response(input_signal, dt, tau=1.2, half_saturation=1)
        rows[name] = {"dose": round(float(dt * input_signal.sum()), 5),
                      "peak_response": round(float(receptor.max()), 5),
                      "time_above_threshold": round(float(dt * np.count_nonzero(receptor[1:] >= threshold)), 3)}
    return {"seed": seed, "response_threshold": threshold, "pulses": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
