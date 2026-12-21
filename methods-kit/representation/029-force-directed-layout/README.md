# Methods Kit 029 — Force-directed layout of a kNN graph

**Area:** Representation · **Kind:** build · **Runtime:** < 1 s · **Dependencies:** NumPy

Draw a cell-neighbour graph with a force-directed layout and check the forces against an energy gradient. Diagnostics characterize local edge lengths and agreement with graph distances.

**Background** The attractive and repulsive force law follows Fruchterman & Reingold, Software: Practice and Experience (1991).

## Where it helps

Visualize clusters or transitions in an existing neighbour graph from cellular expression. Distance checks help decide which geometric patterns in the drawing can support follow-up analysis.

## How it works

Links attract with force wd²/k and pairs repel with k²/d. The vector update sums all forces per node and a cooling schedule caps displacement. This minimizes a potential with cubic attraction and logarithmic repulsion heuristically.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/029-force-directed-layout/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "029-force-directed-layout",
      "seed": 7,
      "force_equals_minus_energy_gradient_max_abs_error": 3.11e-08,
      "three_populations_150_cells": {
        "graph_edges": 843,
        "energy_at_iteration": {
          "0": 101088.08,
          "50": -23855.57,
          "100": -26095.25,
          "200": -28251.88,
          "400": -31619.76
        },
        "between_over_within_mean_distance": 22.249,
        "same_ratio_for_random_positions": 0.993,
        "spearman_layout_distance_vs_graph_hops": 0.598,
        "edge_length_over_mean_pair_distance": 0.038
      },
      "ring_graph_60_nodes": {
        "radius_coefficient_of_variation": 0.4034
      },
      "spearman_vs_hops_by_iterations": {
        "iterations_10": 0.331,
        "iterations_50": 0.582,
        "iterations_400": 0.598
      }
    }

</details>

## Reading the result

The final layout has lower energy and much shorter linked pairs than typical pairs. Correlation with finite graph-hop distances can peak before the last iteration, and a ring need not appear circular.

## Use it in your own project

Pass a symmetric nonnegative adjacency matrix (nodes, nodes) to layout. Choose a seed and quantify relevant graph properties with the original adjacency. NetworkX spring_layout is an option for larger graph-drawing workflows.

## Limits

The dense implementation scales quadratically per iteration. The cooling schedule and random initial positions can affect the result, and geometric distance has no general biological interpretation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
