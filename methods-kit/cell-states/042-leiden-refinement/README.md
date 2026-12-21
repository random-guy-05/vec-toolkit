# Methods Kit 042 — Leiden refinement and disconnected communities

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

A local modularity move can leave the previous community disconnected. This example shows how the Leiden refinement stage rebuilds connected groups inside a provisional partition.

**Background:** Leiden, Traag, Waltman & van Eck, Scientific Reports 2019. This example implements the core ideas in NumPy.

## Where it helps

Audit connectivity of neighbourhood-graph clusters before classifying marker sets or naming subtypes.

## How it works

Start the refinement with singletons inside each provisional community and allow within-parent merges that respect the connectivity conditions. Aggregate the refined graph and repeat the local moves. A component count checks connectivity directly.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/042-leiden-refinement/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "042-leiden-refinement",
      "seed": 7,
      "constructed_bridge_example": {
        "bridge_node_final_label": 1,
        "disconnected_after_one_louvain_pass": [
          {
            "community": 0,
            "n_components": 2
          }
        ],
        "n_communities_after_refinement": 6,
        "disconnected_after_refinement": 0,
        "refined_communities_nested_in_parents": true,
        "full_leiden_run": {
          "labels": "0 0 0 0 0 1 1 1 1 1 2 2 3 3 3 3",
          "n_disconnected": 0,
          "Q": 0.5463,
          "Q_of_X_Y_and_h_plus_D": 0.5463
        }
      },
      "noisy_random_graphs": {
        "n_graphs": 25,
        "disconnected_communities_louvain": 0,
        "disconnected_communities_leiden": 0,
        "mean_Q_louvain": 0.4562,
        "mean_Q_leiden": 0.4601
      }
    }

</details>

## Reading the result

The bridge example has a disconnected Louvain community and no disconnected refined groups. The random graph trials happen to show no disconnected communities with either method.

## Use it in your own project

Supply a symmetric weighted adjacency matrix (nodes, nodes) to `leiden(A, gamma=1.0, rng=None)` and check each partition with `disconnected_communities(A, lab)`. Use leidenalg or igraph for large sparse graphs.

## Limits

A connected community can still mix several biological states. The educational implementation uses dense matrices and a simplified refinement.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
