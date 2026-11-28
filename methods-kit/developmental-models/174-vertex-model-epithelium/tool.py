"""Methods Kit 174 — A 2D vertex model of an epithelium."""
import argparse
import json

import numpy as np


def energy_gradient(vertices, cells, target_area=1.0, target_perimeter=3.8,
                    area_stiffness=1.0, perimeter_stiffness=0.2):
    """Return area/perimeter energy and its vertex gradient for ordered polygons."""
    vertices = np.asarray(vertices, dtype=float)
    gradient = np.zeros_like(vertices)
    energy = 0.0
    for cell in cells:
        indices = np.asarray(cell, dtype=int)
        points = vertices[indices]
        nxt, prev = np.roll(points, -1, axis=0), np.roll(points, 1, axis=0)
        edges = nxt - points
        lengths = np.linalg.norm(edges, axis=1)
        signed_area = 0.5 * np.sum(points[:, 0] * nxt[:, 1] - points[:, 1] * nxt[:, 0])
        if len(points) < 3 or signed_area == 0 or np.any(lengths == 0):
            raise ValueError("each cell needs a nondegenerate ordered polygon")
        area_error = abs(signed_area) - target_area
        perimeter_error = lengths.sum() - target_perimeter
        energy += 0.5 * (area_stiffness * area_error ** 2 + perimeter_stiffness * perimeter_error ** 2)
        centered = nxt - prev
        grad_area = 0.5 * np.sign(signed_area) * np.column_stack((centered[:, 1], -centered[:, 0]))
        unit_edges = edges / lengths[:, None]
        grad_perimeter = np.roll(unit_edges, 1, axis=0) - unit_edges
        np.add.at(gradient, indices, area_stiffness * area_error * grad_area
                  + perimeter_stiffness * perimeter_error * grad_perimeter)
    return float(energy), gradient


def relax(vertices, cells, steps=60, **parameters):
    """Relax shared vertices on a fixed topology, using backtracking."""
    vertices = np.array(vertices, dtype=float, copy=True)
    energy, gradient = energy_gradient(vertices, cells, **parameters)
    history = [energy]
    for _ in range(steps):
        step = 0.25
        while step >= 1e-10:
            candidate = vertices - step * gradient
            try:
                new_energy, new_gradient = energy_gradient(candidate, cells, **parameters)
            except ValueError:
                step *= 0.5
                continue
            if new_energy <= energy:
                vertices, energy, gradient = candidate, new_energy, new_gradient
                break
            step *= 0.5
        history.append(energy)
    return vertices, np.asarray(history)


def run_demo(seed):
    rng = np.random.default_rng(seed)
    vertices = np.array([(x, y) for y in range(3) for x in range(3)], float)
    vertices += rng.normal(0, 0.12, vertices.shape)
    cells = [[a, a + 1, a + 4, a + 3] for a in (0, 1, 3, 4)]
    final, energy = relax(vertices, cells)
    _, gradient = energy_gradient(final, cells)
    return {"seed": seed, "cells": len(cells), "energy_at_steps_0_10_60": energy[[0, 10, 60]].round(7).tolist(),
            "final_force_norm": round(float(np.linalg.norm(gradient)), 7)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
