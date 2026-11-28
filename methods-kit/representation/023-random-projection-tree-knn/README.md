# Methods Kit 023 — Approximate kNN by random-projection trees, measured by recall

**Area:** representation · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Almost every embedding, clustering and label-transfer method starts from a k-nearest-neighbour graph, and exact search costs O(n^2) distances. This item builds a forest of random-projection trees, uses leaf-mates as candidate neighbours, computes exact distances only among candidates, and measures recall against brute force so you can tune the trees and leaf size for your own data.

**Background:** random-projection trees as a space-partitioning idea, Dasgupta & Freund, STOC 2008; the forest-of-trees approximate-neighbour recipe used by libraries such as Annoy and by the NN-descent initialisation in UMAP. A minimal NumPy implementation of the idea, not of those libraries.

## Where it helps
- Building the kNN graph for 10^5 to 10^7 cells in PCA space.
- Finding the nearest reference cell for label transfer or mapping query cells to an atlas.
- Checking how much an approximate graph from your analysis library differs from the exact one on a subsample.

## How it works
- A tree splits the points at the median of a projection onto a random Gaussian direction, recursively, until a node has at most `leaf_size` points. Median splits give balanced trees, so leaves hold between leaf_size/2 and leaf_size points.
- Points that share a leaf are candidate neighbours. A true neighbour is lost when a split separates it from the query point, which happens when the point lies close to a splitting hyperplane.
- Independent trees lose different neighbours, so the candidate set is the union over the forest; exact distances are computed only among candidates and the k smallest are kept.
- Recall is the fraction of the exact k neighbours found, averaged over points. More trees and bigger leaves raise recall and cost.
- Random projections adapt to the intrinsic dimension of the data rather than the ambient one, which is why this works on low-dimensional structure embedded in many genes.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/023-random-projection-tree-knn/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "023-random-projection-tree-knn",
      "seed": 7,
      "n_cells": 2000,
      "dim": 50,
      "k": 15,
      "by_number_of_trees_leaf_20": {
        "trees_1": {
          "recall": 0.1759,
          "mean_candidates": 14.6,
          "fraction_of_all_pairs_checked": 0.0073
        },
        "trees_2": {
          "recall": 0.3301,
          "mean_candidates": 28.1,
          "fraction_of_all_pairs_checked": 0.0141
        },
        "trees_4": {
          "recall": 0.5312,
          "mean_candidates": 51.8,
          "fraction_of_all_pairs_checked": 0.0259
        },
        "trees_8": {
          "recall": 0.7621,
          "mean_candidates": 91.6,
          "fraction_of_all_pairs_checked": 0.0458
        },
        "trees_16": {
          "recall": 0.9252,
          "mean_candidates": 150.6,
          "fraction_of_all_pairs_checked": 0.0753
        }
      },
      "by_leaf_size_4_trees": {
        "leaf_10": {
          "recall": 0.3541,
          "mean_candidates": 25.2
        },
        "leaf_20": {
          "recall": 0.5312,
          "mean_candidates": 51.8
        },
        "leaf_40": {
          "recall": 0.6925,
          "mean_candidates": 102.5
        },
        "leaf_80": {
          "recall": 0.8255,
          "mean_candidates": 197.3
        },
        "leaf_160": {
          "recall": 0.9403,
          "mean_candidates": 350.9
        }
      },
      "mean_kth_neighbour_distance_ratio_4_trees": 1.1508
    }

## Reading the result
The data are 2000 cells in 50 dimensions with 5 intrinsic dimensions and six clusters; k = 15. One tree with leaves of at most 20 points finds only 18% of the true neighbours while checking 0.7% of all pairs. Recall climbs to 33%, 53%, 76% and 93% at 2, 4, 8 and 16 trees, at 7.5% of all pairs checked for 16 trees. Leaf size trades the same way: with 4 trees, leaves of at most 10, 20, 40, 80 and 160 give recall 35%, 53%, 69%, 83% and 94%, with candidate counts growing from 25 to 351. The wrong neighbours that remain are not far off: with 4 trees the k-th returned distance is on average 1.15 times the exact k-th distance.

## Use it in your own project
`forest_knn(X, k, n_trees=8, leaf_size=30, seed=0)` takes X of shape (n, d) (for example the top 30 to 50 PCs) and returns `(idx, dist, n_candidates)`. Run `brute_knn` on a random 1000-cell subsample to read off recall for your data, then raise `n_trees` until recall is where you need it. Points with fewer than k candidates are padded with -1. For millions of cells the per-point Python loop here is too slow; use Annoy, pynndescent, FAISS or hnswlib, and use this item to understand their trees, leaf and forest parameters.

## Limits
Plain trees need many trees in high intrinsic dimension; graph-based methods (NN-descent, HNSW) reach the same recall with fewer distance evaluations. Median splits ignore cluster structure. Candidate gathering is a simple loop, not an optimised index. Recall measured on a subsample describes density at that subsample size.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
