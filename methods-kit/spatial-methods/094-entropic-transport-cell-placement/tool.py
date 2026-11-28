#!/usr/bin/env python3
"""Map dissociated cells to spatial locations with entropic optimal transport."""

import argparse
import json

import numpy as np


def _logsumexp(a, axis):
    top = np.max(a, axis=axis, keepdims=True)
    return np.squeeze(top + np.log(np.exp(a - top).sum(axis=axis, keepdims=True)), axis=axis)


def transport(cost, entropy, source=None, target=None, iterations=600, tol=1e-9):
    """Return a coupling of two positive unit-mass margins given finite costs."""
    cost = np.asarray(cost, dtype=float)
    n, m = cost.shape
    a = np.full(n, 1 / n) if source is None else np.asarray(source, dtype=float)
    b = np.full(m, 1 / m) if target is None else np.asarray(target, dtype=float)
    if entropy <= 0 or not (np.all(a > 0) and np.all(b > 0)):
        raise ValueError("entropy and masses must be positive")
    a, b = a / a.sum(), b / b.sum()
    log_kernel = -cost / entropy
    log_v = np.zeros(m)
    for step in range(iterations):
        log_u = np.log(a) - _logsumexp(log_kernel + log_v, 1)
        log_v = np.log(b) - _logsumexp(log_kernel + log_u[:, None], 0)
        if step % 10 == 0 or step == iterations - 1:
            p = np.exp(log_u[:, None] + log_kernel + log_v)
            if max(np.abs(p.sum(axis=1) - a)) < tol:
                return p
    raise RuntimeError("transport margins did not converge within the iteration limit")


def run_demo(seed=7):
    rng = np.random.default_rng(seed)
    n = 100
    locations = np.linspace(0, 1, n)
    reference = np.column_stack((2 * locations, np.sin(np.pi * locations)))
    order = rng.permutation(n)
    cells = reference[order] + rng.normal(0, 0.12, reference.shape)
    cost = np.sum((cells[:, None, :] - reference[None, :, :]) ** 2, axis=-1)
    p = transport(cost, entropy=0.11)
    mapped = (p @ locations) / p.sum(axis=1)
    nearest = cost.argmin(axis=1)
    return {"item": "094-entropic-transport-cell-placement", "seed": seed,
            "cells_and_locations": n,
            "mean_absolute_position_error_nearest": round(float(np.mean(np.abs(locations[nearest] - locations[order]))), 4),
            "mean_absolute_position_error_transport": round(float(np.mean(np.abs(mapped - locations[order]))), 4),
            "locations_used_by_nearest": int(len(np.unique(nearest))),
            "maximum_target_mass_error": round(float(np.abs(p.sum(0) - 1. / n).max()), 10)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
