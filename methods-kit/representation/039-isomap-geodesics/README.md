# Methods Kit 039 — Isomap geodesics and short-circuit edges

**Area:** Representation · **Kind:** build · **Runtime:** < 1 s · **Dependencies:** NumPy

Embed samples using shortest-path distances through a neighbour graph. A folded synthetic trajectory demonstrates how a graph shortcut can collapse the distance between different ends.

**Background** Tenenbaum, de Silva & Langford, Science (2000), with a dense graph and classical metric scaling.

## Where it helps

Explore unfolded developmental trajectories where local distances track gradual state changes. Inspect neighbour graphs when branches or distant parts of a trajectory become close in expression space.

## How it works

The symmetric union of kNN edges uses Euclidean edge lengths. Floyd–Warshall computes the graph distances, then double centring their squares gives a Gram matrix for classical metric scaling. Keep directions from the largest positive eigenvalues.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/039-isomap-geodesics/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "intrinsic_path_length": 14.78,
      "by_neighbour_count": {
        "2": {
          "graph_distance_between_ends": 14.78,
          "one_dimensional_order_correlation": 1.0
        },
        "15": {
          "graph_distance_between_ends": 0.78,
          "one_dimensional_order_correlation": 0.0005
        }
      }
    }

</details>

## Reading the result

With a small neighbourhood, the graph distance between the endpoints stays near the path length. A wider neighbourhood connects the two arms across the fold and reduces that distance substantially.

## Use it in your own project

Pass a suitably scaled (samples, features) matrix to isomap. Use geodesic_distances directly to check components and unexpected long-range graph edges. Use a sparse shortest-path implementation or scikit-learn's Isomap for larger samples.

## Limits

High-dimensional Euclidean neighbours can be unreliable. The dense distance calculation uses quadratic memory, the shortest-path algorithm uses cubic time, and the code raises on disconnected samples.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
