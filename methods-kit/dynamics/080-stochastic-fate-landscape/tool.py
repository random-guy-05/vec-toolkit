"""Inferring an illustrative fate landscape from stochastic occupancy."""

import argparse
import json

import numpy as np

def potential(a, b):
    """Two wells in the activity difference and one well in total activity."""
    difference = (a - b) / np.sqrt(2)
    total = (a + b) / np.sqrt(2)
    return 0.25 * (difference ** 2 - 1) ** 2 + 0.5 * total ** 2


def simulate(n_walkers, n_steps, diffusion, dt, rng):
    """Return final standardized activities of independent Brownian walkers."""
    if min(n_walkers, n_steps, diffusion, dt) <= 0:
        raise ValueError("simulation sizes, diffusion, and time step must be positive")
    difference = rng.uniform(-1.2, 1.2, n_walkers)
    total = np.zeros(n_walkers)
    noise = np.sqrt(2 * diffusion * dt)
    for _ in range(n_steps):
        difference += dt * (difference - difference ** 3) + noise * rng.normal(size=n_walkers)
        total += -dt * total + noise * rng.normal(size=n_walkers)
    return np.column_stack([(total + difference) / np.sqrt(2), (total - difference) / np.sqrt(2)])


def occupancy_landscape(points, bins, diffusion, prior=0.5):
    """Return a grid of -diffusion * log(density), with its minimum set to zero."""
    if diffusion <= 0 or prior <= 0:
        raise ValueError("diffusion and pseudocount must be positive")
    counts, x_edges, y_edges = np.histogram2d(*np.asarray(points).T, bins=bins)
    area = np.diff(x_edges)[:, None] * np.diff(y_edges)[None, :]
    loss = -diffusion * np.log((counts + prior) / area)
    return loss - loss.min()


def run_demo(seed):
    rng = np.random.default_rng(seed)
    diffusion = 0.12
    points = simulate(12000, 350, diffusion, 0.015, rng)
    edges = np.linspace(-1.6, 1.6, 22)
    landscape = occupancy_landscape(points, (edges, edges), diffusion)
    grid = (edges[:-1] + edges[1:]) / 2
    i_well = np.argmin(abs(grid - 1 / np.sqrt(2)))
    j_well = np.argmin(abs(grid + 1 / np.sqrt(2)))
    centre = len(grid) // 2
    barrier = landscape[centre, centre] - 0.5 * (landscape[i_well, j_well] + landscape[j_well, i_well])
    return {"seed": seed, "walkers": len(points),
            "fraction_a_above_b": round(float(np.mean(points[:, 0] > points[:, 1])), 3),
            "known_barrier": 0.25, "estimated_barrier": round(float(barrier), 3)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
