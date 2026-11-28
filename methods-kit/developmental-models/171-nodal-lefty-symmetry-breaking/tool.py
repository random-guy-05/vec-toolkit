"""Methods Kit 171 — Nodal–Lefty reaction–diffusion and left–right symmetry breaking."""
import argparse
import json

import numpy as np


def evolve(activator, inhibitor, cue, *, dx=0.1, dt=0.015, steps=700,
           activator_diffusion=0.018, inhibitor_diffusion=0.15):
    """Advance a two-field circuit on a reflecting one-dimensional domain."""
    activator = np.array(activator, dtype=float, copy=True)
    inhibitor = np.array(inhibitor, dtype=float, copy=True)
    cue = np.asarray(cue, dtype=float)
    if activator.ndim != 1 or activator.shape != inhibitor.shape or cue.shape != activator.shape:
        raise ValueError("fields must be equal-length one-dimensional arrays")
    if min(dx, dt) <= 0 or min(activator_diffusion, inhibitor_diffusion) < 0:
        raise ValueError("spacing and step must be positive and diffusion nonnegative")
    if 2 * dt * max(activator_diffusion, inhibitor_diffusion) / dx ** 2 > 0.8:
        raise ValueError("reduce dt to resolve explicit diffusion")

    def laplacian(values):
        padded = np.pad(values, 1, mode="edge")
        return np.diff(padded, n=2) / dx ** 2

    for step in range(steps):
        induction = 2.6 * activator ** 2 / (0.7 ** 2 + activator ** 2)
        lateral_inhibition = 1.3 * inhibitor * activator
        stimulus = cue if step < steps // 6 else 0.0
        change_a = activator_diffusion * laplacian(activator) + induction - activator - lateral_inhibition + stimulus
        change_b = inhibitor_diffusion * laplacian(inhibitor) + 0.5 * activator - inhibitor
        activator = np.maximum(activator + dt * change_a, 0)
        inhibitor = np.maximum(inhibitor + dt * change_b, 0)
    return activator, inhibitor


def asymmetry(values):
    values = np.asarray(values)
    midpoint = len(values) // 2
    if midpoint == 0:
        raise ValueError("asymmetry requires samples from both sides")
    left, right = values[:midpoint], values[-midpoint:]
    return float((left.mean() - right.mean()) / max(left.mean() + right.mean(), 1e-12))


def run_demo(seed):
    rng = np.random.default_rng(seed)
    x = np.linspace(-3.95, 3.95, 80)
    symmetric_noise = rng.uniform(0, 0.003, x.size // 2)
    start = 0.02 + np.r_[symmetric_noise, symmetric_noise[::-1]]
    no_inhibitor = np.zeros_like(x)
    cue = 0.9 * np.exp(-((x + 2.2) / 0.65) ** 2)
    rows = {}
    for name, bias in (("left", cue), ("none", 0 * cue), ("right", cue[::-1])):
        active, inhibitory = evolve(start, no_inhibitor, bias)
        rows[name] = {"activator_asymmetry": round(asymmetry(active), 4),
                      "mean_activator": round(float(active.mean()), 4),
                      "mean_inhibitor": round(float(inhibitory.mean()), 4)}
    return {"seed": seed, "cue": "first sixth of the trajectory", "conditions": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
