# Methods Kit 041 — Louvain modularity optimisation from scratch

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example clusters a weighted cell graph by optimising modularity. A ring of cliques shows how changing the resolution can recover smaller connected groups.

**Background:** Louvain community detection, Blondel et al., Journal of Statistical Mechanics 2008. The modularity resolution limit was formalised by Fortunato & Barthélemy, PNAS 2007. This example implements the core ideas in NumPy.

## Where it helps

Group cells whose neighbours share transcriptional features and inspect whether small communities persist as graph resolution varies.

## How it works

Move each node to a neighbouring community when doing so improves modularity. At resolution gamma, modularity subtracts gamma times the expected within-community edge weight under a degree-based null. Merge each resulting community into a weighted supernode and repeat.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/041-louvain-from-scratch/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "041-louvain-from-scratch",
      "seed": 7,
      "planted_partition": {
        "n_nodes": 240,
        "n_communities_found": 4,
        "levels": 1,
        "ARI_vs_planted": 1.0,
        "Q_found": 0.5739,
        "Q_planted": 0.5739
      },
      "closed_form_check": {
        "two_K6_Q_closed_form": 0.4677,
        "two_K6_Q_code": 0.4677
      },
      "ring_of_cliques_resolution_limit": {
        "n_cliques": 30,
        "Q_cliques": 0.8758,
        "Q_neighbouring_pairs_merged": 0.8879,
        "resolution_sweep": {
          "gamma_0.5": {
            "n_communities": 14,
            "Q_at_gamma": 0.9209
          },
          "gamma_1.0": {
            "n_communities": 16,
            "Q_at_gamma": 0.8871
          },
          "gamma_2.0": {
            "n_communities": 30,
            "Q_at_gamma": 0.8424
          },
          "gamma_4.0": {
            "n_communities": 30,
            "Q_at_gamma": 0.7758
          }
        }
      }
    }

</details>

## Reading the result

The estimated partition recovers the four planted communities. At unit resolution, merging adjacent cliques improves modularity. The higher-resolution runs retain all cliques.

## Use it in your own project

Pass a symmetric nonnegative adjacency matrix with shape (nodes, nodes) to `louvain(A, gamma=1.0, rng=None)`. Use sparse graphs and igraph or Scanpy for real atlases.

## Limits

Greedy moves depend on starting order and resolution. Modularity alone provides limited evidence for biological distinctness.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
