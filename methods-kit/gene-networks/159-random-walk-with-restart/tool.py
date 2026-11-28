"""Methods Kit 159. Random walk with restart for gene prioritisation."""

import argparse
import json

import numpy as np


def walk(adjacency, seed_weights, restart=0.3, tol=1e-12, steps=10000):
    graph, weights = np.asarray(adjacency, float), np.asarray(seed_weights, float)
    if weights.ndim != 1 or graph.shape != (len(weights), len(weights)):
        raise ValueError("expected a square adjacency and matching seed weights")
    if not 0 < restart <= 1 or np.any(graph < 0) or np.any(weights < 0) or weights.sum() <= 0:
        raise ValueError("use nonnegative weights, positive seed mass and restart in (0, 1]")
    outgoing = graph.sum(axis=1)
    transition = np.divide(graph, outgoing[:, None], out=np.eye(len(graph)), where=outgoing[:, None] > 0)
    origin = weights / weights.sum()
    current = origin.copy()
    for _ in range(steps):
        update = (1 - restart) * (transition.T @ current) + restart * origin
        if np.linalg.norm(update - current, 1) < tol:
            return update
        current = update
    raise RuntimeError("walk did not converge to the requested tolerance")


def run_demo(seed):
    rng = np.random.default_rng(seed)
    graph = np.zeros((7, 7))
    for a, b in ((0, 1), (0, 2), (1, 3), (2, 3), (3, 4), (5, 6)):
        graph[a, b] = graph[b, a] = rng.uniform(0.7, 1.2)
    stationary = walk(graph, [1, 0, 0, 0, 0, 0, 0])
    return {"stationary_mass": stationary.round(5).tolist(),
            "ordered_nodes": np.argsort(-stationary, kind="stable").tolist(),
            "total_mass": round(float(stationary.sum()), 10)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
