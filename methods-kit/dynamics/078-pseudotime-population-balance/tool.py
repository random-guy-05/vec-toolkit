"""Population balance on pseudotime with drift and birth–death."""

import argparse
import json

import numpy as np

def advance_density(density, edge_velocity, net_growth, dx, dt):
    """Take one conservative upwind step and then an explicit growth step."""
    density = np.asarray(density, dtype=float)
    velocity = np.asarray(edge_velocity, dtype=float)
    rate = np.broadcast_to(net_growth, density.shape)
    if density.ndim != 1 or not len(density) or velocity.shape != (len(density) - 1,) or min(dx, dt) <= 0 or np.any(density < 0):
        raise ValueError("provide nonnegative bin densities and one velocity per interior edge")
    edge = np.r_[0, velocity, 0]
    outflow = np.maximum(edge[1:], 0) + np.maximum(-edge[:-1], 0)
    growth = 1 + dt * rate
    if dt / dx * outflow.max() > 1 or np.any(growth < 0):
        raise ValueError("step is too large to preserve nonnegativity")
    interior = velocity * np.where(velocity >= 0, density[:-1], density[1:])
    flux = np.r_[0, interior, 0]
    updated = density - (dt / dx) * np.diff(flux)
    return np.maximum(updated, 0) * growth


def run_demo(seed):
    rng = np.random.default_rng(seed)
    n = 80
    dx, dt = 1 / n, 0.01
    position = (np.arange(n) + 0.5) * dx
    density = np.exp(-((position - 0.2) / 0.09) ** 2) * rng.uniform(0.9, 1.1, n)
    density /= density.sum() * dx
    drift = np.full(n - 1, 0.25)
    conserved, growth = density.copy(), density.copy()
    for _ in range(140):
        conserved = advance_density(conserved, drift, 0, dx, dt)
        growth = advance_density(growth, drift, np.where(position > 0.42, 1.3, -0.4), dx, dt)
    return {"seed": seed, "initial_mass": round(float(density.sum() * dx), 4),
            "transport_only_mass": round(float(conserved.sum() * dx), 4),
            "mass_with_growth": round(float(growth.sum() * dx), 4),
            "mean_position_initial": round(float(np.dot(position, density) / density.sum()), 4),
            "mean_position_transport_only": round(float(np.dot(position, conserved) / conserved.sum()), 4)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
