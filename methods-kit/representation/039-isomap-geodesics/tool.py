"""Methods Kit 039 — Isomap geodesics and short-circuit edges."""
import argparse
import json

import numpy as np


def geodesic_distances(points, neighbours):
    """Return dense shortest distances in the symmetric union of Euclidean kNN edges."""
    points = np.asarray(points, dtype=float)
    if points.ndim != 2 or not np.isfinite(points).all() or not 1 <= neighbours < len(points):
        raise ValueError("provide finite points and 1 <= neighbours < number of points")
    euclidean = np.array([np.linalg.norm(points - point, axis=1) for point in points])
    ranking = euclidean.copy()
    np.fill_diagonal(ranking, np.inf)
    nearest = np.argsort(ranking, axis=1, kind="stable")[:, :neighbours]
    edges = np.zeros_like(euclidean, dtype=bool)
    edges[np.arange(len(points))[:, None], nearest] = True
    graph = np.where(edges | edges.T, euclidean, np.inf)
    np.fill_diagonal(graph, 0.0)
    for pivot in range(len(points)):
        graph = np.minimum(graph, graph[:, pivot, None] + graph[None, pivot, :])
    return graph


def isomap(points, neighbours, dimensions=2):
    """Embed connected graph distances with classical metric scaling."""
    distance = geodesic_distances(points, neighbours)
    if not 1 <= dimensions < len(distance):
        raise ValueError("choose at least one and fewer coordinates than samples")
    if np.isinf(distance).any():
        raise ValueError("the graph is disconnected; inspect components before embedding")
    squared = distance ** 2
    row_mean = squared.mean(axis=1)
    gram = -0.5 * (squared - row_mean[:, None] - row_mean[None, :] + row_mean.mean())
    eigenvalues, eigenvectors = np.linalg.eigh(gram)
    return eigenvectors[:, -dimensions:][:, ::-1] * np.sqrt(np.maximum(0, eigenvalues[-dimensions:][::-1]))


def run_demo(seed):
    rng = np.random.default_rng(seed)
    y = np.linspace(0, 7, 46)
    x = np.linspace(0, 0.78, 6)
    points = np.r_[np.column_stack((np.zeros_like(y), y[::-1])),
                   np.column_stack((x[1:-1], np.zeros(len(x) - 2))),
                   np.column_stack((np.full_like(y, x[-1]), y))]
    angle = rng.uniform(0, 2 * np.pi)
    points = points @ np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    path = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    rows = {}
    for k in (2, 15):
        geodesic = geodesic_distances(points, k)
        embedding = isomap(points, k, 1)[:, 0]
        rows[str(k)] = {"graph_distance_between_ends": round(float(geodesic[0, -1]), 3),
                        "one_dimensional_order_correlation": round(float(abs(np.corrcoef(path, embedding)[0, 1])), 4)}
    return {"seed": seed, "intrinsic_path_length": round(float(path[-1]), 3), "by_neighbour_count": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    print(json.dumps(run_demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
