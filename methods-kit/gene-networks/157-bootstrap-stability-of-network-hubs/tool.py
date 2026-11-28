"""Methods Kit 157. Hub genes: centrality measures and their bootstrap stability."""

import argparse
import json

import numpy as np


def centralities(adjacency):
    graph = np.asarray(adjacency, float)
    if (graph.ndim != 2 or graph.shape[0] != graph.shape[1]
            or not np.all(np.isfinite(graph) & (graph >= 0)) or not np.allclose(graph, graph.T)):
        raise ValueError("expected a symmetric square adjacency with nonnegative finite weights")
    degree = graph.sum(axis=1)
    if not np.any(graph):
        return degree, degree.copy()
    values, vectors = np.linalg.eigh(graph)
    # Project the all-ones vector into the top eigenspace for a reproducible
    # choice when multiple components have the same spectral radius.
    top = vectors[:, np.isclose(values, values[-1], rtol=1e-10, atol=1e-12)]
    eigen = np.maximum(top @ top.sum(axis=0), 0)
    return degree, eigen / np.linalg.norm(eigen)


def correlation_graph(samples, threshold):
    centered = samples - samples.mean(0)
    norm = np.linalg.norm(centered, axis=0)
    standardized = np.divide(centered, norm, out=np.zeros_like(centered), where=norm > 0)
    adjacency = np.abs(standardized.T @ standardized) >= threshold
    np.fill_diagonal(adjacency, False)
    return adjacency


def hub_frequency(samples, threshold, k, draws, rng):
    samples = np.asarray(samples, float)
    if samples.ndim != 2 or not 1 <= k <= samples.shape[1] or draws < 1 or not 0 < threshold <= 1:
        raise ValueError("use a matrix, positive draws and valid k and threshold")
    count = np.zeros(samples.shape[1])
    for _ in range(draws):
        index = rng.integers(len(samples), size=len(samples))
        degree = correlation_graph(samples[index], threshold).sum(axis=1)
        count[np.argsort(-degree, kind="stable")[:k]] += 1
    return count / draws


def simulate(seed):
    rng = np.random.default_rng(seed)
    main = rng.normal(size=(400, 1))
    leaves = main + rng.normal(0, 1.4, (400, 5))
    return np.hstack((main, leaves, rng.normal(size=(400, 3))))


def run_demo(seed):
    data = simulate(seed)
    degree, eigen = centralities(correlation_graph(data, 0.48))
    frequency = hub_frequency(data, 0.48, 1, 300, np.random.default_rng(seed + 1))
    return {"degree": degree.astype(int).tolist(), "eigenvector": eigen.round(3).tolist(),
            "fraction_top_rank_by_degree": frequency.round(3).tolist()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    print(json.dumps(run_demo(parser.parse_args().seed), indent=2, allow_nan=False))
