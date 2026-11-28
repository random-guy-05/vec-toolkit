"""Methods Kit 170 — Chemotaxis toward a gradient: a Keller–Segel toy."""
import argparse
import json

import numpy as np


def evolve(density, signal, *, dx, dt, steps, cell_diffusion, signal_diffusion,
           sensitivity, secretion, decay):
    """Integrate 1D periodic Keller–Segel equations with conservative cell flux."""
    density = np.asarray(density, dtype=float).copy()
    signal = np.asarray(signal, dtype=float).copy()
    if density.ndim != 1 or density.shape != signal.shape or density.size < 3:
        raise ValueError("density and signal must be equal one-dimensional arrays")
    if min(dx, dt) <= 0 or min(cell_diffusion, signal_diffusion, sensitivity, secretion, decay) < 0:
        raise ValueError("spacing and step must be positive and rates nonnegative")
    if dt * (2 * signal_diffusion / dx ** 2 + decay) > 1:
        raise ValueError("the signal update is unstable at this step size")
    for _ in range(steps):
        right_density = np.roll(density, -1)
        right_signal = np.roll(signal, -1)
        speed = sensitivity * (right_signal - signal) / dx
        if dt * (2 * cell_diffusion / dx ** 2 + 2 * np.max(np.abs(speed)) / dx) > 1:
            raise ValueError("the cell update is unstable at this step size")
        advective = speed * np.where(speed >= 0, density, right_density)
        flux = advective - cell_diffusion * (right_density - density) / dx
        laplacian = (right_signal - 2 * signal + np.roll(signal, 1)) / dx ** 2
        new_signal = signal + dt * (signal_diffusion * laplacian + secretion * density - decay * signal)
        density -= dt * (flux - np.roll(flux, 1)) / dx
        signal = new_signal
    return density, signal


def run_demo(seed):
    rng = np.random.default_rng(seed)
    x = 2 * np.pi * np.arange(96) / 96
    density = 1 + 0.015 * rng.standard_normal(x.size)
    signal = 1 + 0.1 * np.cos(x)
    params = dict(dx=x[1], dt=0.003, steps=500, cell_diffusion=0.025,
                  signal_diffusion=0.15, secretion=0.5, decay=0.5)
    rows = {}
    for name, sensitivity in (("diffusion_only", 0), ("chemotaxis", 0.45)):
        final, _ = evolve(density, signal, sensitivity=sensitivity, **params)
        rows[name] = {"cell_mass_change": round(float((final.sum() - density.sum()) * x[1]), 10),
                      "density_sd": round(float(final.std()), 5),
                      "density_cue_correlation": round(float(np.corrcoef(final, signal)[0, 1]), 5)}
    return {"seed": seed, "conditions": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
