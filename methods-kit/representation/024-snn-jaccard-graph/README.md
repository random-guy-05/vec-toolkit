# Methods Kit 024 — Shared-nearest-neighbour (Jaccard) graph weighting

**Area:** representation · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

A kNN graph gives every edge the same weight, and edge lengths cannot be compared between dense and diffuse populations. Shared-nearest-neighbour (SNN) weighting scores each kNN edge by the Jaccard overlap of the two cells' neighbour sets. The weight is a rank-based quantity in [0, 1] that does not depend on the scale of the distances. This item builds the SNN graph, checks it against a set-based reference, and shows what the weights can and cannot do when populations differ in density.

**Background:** SNN graph weighting; Jarvis & Patrick, IEEE Transactions on Computers 1973 (shared-neighbour similarity); used for single-cell clustering with Jaccard weights in PhenoGraph, Levine et al., Cell 2015. A minimal NumPy implementation of the idea.

## Where it helps
- Preparing the graph for Louvain or Leiden community detection on scRNA-seq, imaging-derived or spatial data.
- Pruning weak edges with one threshold when populations differ in density, as embryonic stages and cell types often do.
- Producing edge weights that are comparable across datasets, because they do not carry the distance units.

## How it works
For cell i let N_i be its k nearest neighbours plus i itself. For each kNN edge (i, j):

    w_ij = |N_i ∩ N_j| / |N_i ∪ N_j|

Edges are symmetrised: an edge exists if either cell lists the other. Including the cell itself in its own set makes w > 0 for every kNN edge and makes w = 1 for a clique in which every member lists all the others. Without self, a (k+1)-clique gives (k-1)/(k+1). Dense matrices are used here for clarity; for large n use sparse neighbour-set intersections.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/024-snn-jaccard-graph/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "024-snn-jaccard-graph",
      "seed": 7,
      "n_cells": 400,
      "k": 15,
      "population_sd": [
        0.3,
        1.5
      ],
      "n_edges": 3945,
      "n_cross_population_edges": 26,
      "max_abs_difference_vs_set_reference": 0.0,
      "mean_snn_weight": {
        "within_population_0": 0.369,
        "within_population_1": 0.372,
        "cross_population": 0.252
      },
      "mean_edge_length": {
        "within_population_0": 0.253,
        "within_population_1": 1.356,
        "cross_population": 1.581
      },
      "auc_cross_edges_have_lower_weight": {
        "snn_jaccard": 0.663,
        "negative_edge_length": 0.82
      },
      "keep_within_edges_when_cutting_70_percent_of_cross_edges": {
        "cut_on_snn_weight": {
          "population_0": 0.725,
          "population_1": 0.718
        },
        "cut_on_edge_length": {
          "population_0": 1.0,
          "population_1": 0.504
        }
      }
    }

</details>

## Reading the result
Two populations of 200 cells share a 3D space: one tight (sd 0.3) and one diffuse (sd 1.5), centres 5.5 apart, k = 15. The SNN code agrees with a set-based reference to 1e-12. Mean within-population SNN weight is 0.369 for the tight population and 0.372 for the diffuse one, while mean edge length is 0.253 against 1.356: the weights are comparable across densities, the lengths are not. The 26 cross-population edges have mean weight 0.252, lower than either population. When the cut is chosen to remove 70% of cross edges, cutting on SNN weight keeps 72.5% and 71.8% of within edges in the two populations; cutting on edge length keeps 100% in the tight population and only 50.4% in the diffuse one. Edge length is still the better single ranking of cross edges here (AUC 0.82 against 0.66 for SNN), so SNN weighting buys density-robustness, not sharper separation.

## Use it in your own project
`knn_indices(X, k)` gives (n, k) neighbour indices (use any kNN routine), `snn_weights(idx, include_self=True)` returns `(rows, cols, w)` for the symmetrised edge list with rows < cols. Feed the weights to Louvain or Leiden, or prune with a mask `w >= t`. Choose t from the weight distribution rather than a fixed number: the within-population mean (about 0.37 for k = 15 here) depends on k and on intrinsic dimension. For large n replace the dense matrix product with sparse neighbour lists (scipy.sparse in production, or the SNN step in Seurat's FindNeighbors or PhenoGraph).

## Limits
Weights depend on k. Cells at the rim of a population have lower overlap simply because of geometry. The weighting cannot fix a kNN graph that is already wrong, for example because of a poor PCA space. Dense n x n matrices limit this code to a few thousand cells.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
