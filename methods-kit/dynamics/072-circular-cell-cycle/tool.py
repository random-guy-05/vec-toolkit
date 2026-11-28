"""Continuous cell-cycle position on a circle."""

import argparse
import json

import numpy as np

def infer_phase(g1s, g2m, centre, scales):
    """Return angles for two approximately quadrature phase-program scores."""
    scores = np.column_stack([g1s, g2m])
    scales = np.asarray(scales, dtype=float)
    if scales.shape != (2,) or np.any(scales <= 0):
        raise ValueError("supply two positive reference scales")
    x, y = ((scores - centre) / scales).T
    return np.mod(np.arctan2(y, x), 2 * np.pi), np.hypot(x, y)


def angular_difference(a, b):
    """Signed shortest difference in radians."""
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def run_demo(seed):
    rng = np.random.default_rng(seed)
    true = rng.uniform(0, 2 * np.pi, 300)
    scales = np.array([2.0, 0.7])
    centre = np.array([3.0, 2.0])
    scores = np.column_stack([np.cos(true), np.sin(true)]) * scales + centre
    scores += rng.normal(0, 0.15, scores.shape)
    estimated, radius = infer_phase(*scores.T, centre, scales)
    error = np.abs(angular_difference(estimated, true))
    return {"seed": seed, "estimated_phase_first_five": estimated[:5].round(3).tolist(),
            "median_absolute_error_radians": round(float(np.median(error)), 3),
            "median_radius": round(float(np.median(radius)), 3),
            "distance_between_0.1_and_6.2": round(float(abs(angular_difference(0.1, 6.2))), 3)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
