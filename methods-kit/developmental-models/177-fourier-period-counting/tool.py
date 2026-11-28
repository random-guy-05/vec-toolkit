"""Methods Kit 177 — Counting periodic structures in a 1D expression profile by Fourier analysis."""
import argparse
import json

import numpy as np


def dominant_period(values, spacing, window=True):
    """Return the strongest nonzero Fourier bin of a uniformly sampled profile."""
    values = np.asarray(values, dtype=float)
    if values.ndim != 1 or values.size < 5 or spacing <= 0 or not np.isfinite(values).all():
        raise ValueError("provide at least five finite values and a positive grid spacing")
    n = values.size
    coordinate = np.arange(n) - (n - 1) / 2
    slope = coordinate @ values / (coordinate @ coordinate)
    detrended = values - values.mean() - slope * coordinate
    if np.linalg.norm(detrended) <= 20 * np.finfo(float).eps * np.linalg.norm(values):
        raise ValueError("the detrended profile has no periodic structure")
    tapered = detrended * np.hanning(n) if window else detrended
    power = np.abs(np.fft.rfft(tapered)) ** 2
    peak = int(np.argmax(power[1:]) + 1)
    period = n * spacing / peak
    return peak, float(period), float(power[peak] / power[1:].sum())


def run_demo(seed):
    rng = np.random.default_rng(seed)
    n, spacing = 192, 2.0
    x = spacing * np.arange(n)
    data = 1 + 0.008 * x + 0.7 * np.cos(2 * np.pi * 9 * x / (spacing * n) + 0.3)
    data += rng.normal(0, 0.23, n)
    cycles, period, fraction = dominant_period(data, spacing)
    return {"seed": seed, "planted_cycles": 9, "detected_cycles": cycles,
            "period_in_coordinate_units": round(period, 4), "peak_fraction_of_power": round(fraction, 4)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
