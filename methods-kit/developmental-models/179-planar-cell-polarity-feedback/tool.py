"""Methods Kit 179 — Planar cell polarity by local feedback alignment."""
import argparse
import json

import numpy as np


def alignment(angles):
    """Return mean direction as a complex number, magnitude in [0, 1]."""
    return np.exp(1j * np.asarray(angles)).mean()


def evolve(angles, coupling, cue_strength, cue_angle, dt, steps):
    """Evolve planar orientation on a periodic chain with local sine alignment."""
    angles = np.asarray(angles, dtype=float).copy()
    if angles.ndim != 1 or angles.size < 3 or dt <= 0 or min(coupling, cue_strength) < 0:
        raise ValueError("use a one-dimensional ring, nonnegative strengths and positive dt")
    if dt * (2 * coupling + cue_strength) > 1:
        raise ValueError("reduce the time step to resolve angular relaxation")
    for _ in range(steps):
        local = np.sin(np.roll(angles, 1) - angles) + np.sin(np.roll(angles, -1) - angles)
        global_cue = np.sin(cue_angle - angles)
        angles += dt * (coupling * local + cue_strength * global_cue)
    return (angles + np.pi) % (2 * np.pi) - np.pi


def run_demo(seed):
    rng = np.random.default_rng(seed)
    cue_angle = 0.8
    start = cue_angle + rng.normal(0, 0.9, 80)
    rows = {}
    for name, coupling, cue in (("uncoupled", 0, 0), ("local_alignment", 1, 0),
                                ("local_and_global", 1, 0.08)):
        final = evolve(start, coupling, cue, cue_angle, 0.05, 500)
        orientation = alignment(final)
        rows[name] = {"global_alignment": round(float(abs(orientation)), 5),
                      "cue_alignment": round(float((orientation * np.exp(-1j * cue_angle)).real), 5),
                      "neighbour_alignment": round(float(np.mean(np.cos(final - np.roll(final, -1)))), 5)}
    return {"seed": seed, "conditions": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
