# Methods Kit 028 — Exact t-SNE in NumPy and the effect of perplexity

**Area:** representation · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

t-SNE is the standard way to draw cells in 2D, and its main user-facing setting, perplexity, changes what the picture shows. This item implements the exact O(n^2) algorithm from scratch: perplexity calibration by bisection, symmetrised affinities, the analytic gradient (verified against finite differences), momentum with adaptive gains and early exaggeration. It then runs the same data at four perplexities and reports local and global measures.

**Background:** t-SNE; van der Maaten & Hinton, Journal of Machine Learning Research 2008. Learning-rate guidance of n / exaggeration: Belkina et al., Nature Communications 2019. A minimal NumPy implementation of the idea in the first paper, without the Barnes-Hut or FFT approximations.

## Where it helps
- Understanding what an embedding of scRNA-seq or imaging-derived features does and does not preserve before interpreting one.
- Choosing perplexity and iteration settings from measurable quantities (neighbour overlap, fragmentation) rather than by eye.
- A reference implementation to validate faster approximations on a small subsample.

## How it works
- Input affinities: p_{j|i} proportional to exp(-beta_i |x_i - x_j|^2), with beta_i chosen by bisection so that exp(H(P_i)) = perplexity. Perplexity is the effective number of neighbours each cell attends to. Then p_ij = (p_{j|i} + p_{i|j}) / (2n).
- Map affinities: q_ij proportional to (1 + |y_i - y_j|^2)^-1, a Student-t kernel with one degree of freedom, whose heavy tail lets moderately distant points sit far apart.
- Objective KL(P || Q); gradient 4 sum_j (p_ij - q_ij)(y_i - y_j)/(1 + |y_i - y_j|^2).
- Optimisation: PCA start, momentum 0.5 then 0.8, per-coordinate gains, and for the first 100 iterations P is multiplied by 12 (early exaggeration), which pulls clusters tight so they can move past each other.
- The learning rate is max(n / 12, 50).

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/028-exact-tsne-perplexity/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "028-exact-tsne-perplexity",
      "seed": 7,
      "n_cells": 240,
      "layout": "four clusters of 60 cells: two close pairs (centres 5 apart) 25 apart from each other",
      "perplexity_calibration_target_30": {
        "min": 30.0,
        "max": 30.0
      },
      "gradient_max_abs_error_vs_finite_differences": 1.63e-11,
      "by_perplexity": {
        "perplexity_2": {
          "final_kl": 0.8208,
          "kl_every_50_iterations_200_to_500": [
            1.776,
            1.265,
            1.049,
            0.935,
            0.859,
            0.836,
            0.821
          ],
          "knn10_overlap_with_data": 0.368,
          "map_components_of_5nn_graph": 7,
          "pairwise_distance_correlation_global": 0.563
        },
        "perplexity_10": {
          "final_kl": 0.8416,
          "kl_every_50_iterations_200_to_500": [
            1.13,
            0.995,
            0.875,
            0.863,
            0.856,
            0.848,
            0.842
          ],
          "knn10_overlap_with_data": 0.442,
          "map_components_of_5nn_graph": 3,
          "pairwise_distance_correlation_global": 0.824
        },
        "perplexity_30": {
          "final_kl": 0.524,
          "kl_every_50_iterations_200_to_500": [
            0.56,
            0.542,
            0.534,
            0.529,
            0.527,
            0.525,
            0.524
          ],
          "knn10_overlap_with_data": 0.482,
          "map_components_of_5nn_graph": 2,
          "pairwise_distance_correlation_global": 0.98
        },
        "perplexity_80": {
          "final_kl": 0.1092,
          "kl_every_50_iterations_200_to_500": [
            0.12,
            0.114,
            0.112,
            0.111,
            0.11,
            0.11,
            0.109
          ],
          "knn10_overlap_with_data": 0.386,
          "map_components_of_5nn_graph": 2,
          "pairwise_distance_correlation_global": 0.992
        }
      }
    }

## Reading the result
The data are four clusters of 60 cells in 15 dimensions: two pairs, centres 5 apart within a pair (noise sd 1 per dimension, so the two clusters of a pair largely overlap) and 25 apart between pairs. Calibration gives a perplexity of 30.0 for every cell and the gradient agrees with finite differences to 2e-11. Perplexity changes the picture. At 2 the map breaks into 7 connected pieces of its 5-nearest-neighbour graph and the global distance correlation with the data is 0.56; at 10 there are 3 pieces and 0.82; at 30 and 80 there are 2 pieces (the two well-separated groups) and the correlation reaches 0.98 and 0.99. Local neighbour overlap is highest at 30 (0.48 of the 10 nearest neighbours kept) and drops at 80 (0.39), so a larger perplexity buys global structure at the expense of local detail. Final KL values (0.82, 0.84, 0.52, 0.11) are not comparable across perplexities because the target distribution P changes with it.

## Use it in your own project
`tsne(X, perplexity=30, n_iter=500, seed=0)` takes (n, d) features (use the top 30 to 50 PCs, not raw genes) and returns `(Y, P)`. Compare perplexities with `knn_overlap` and `n_components`, and keep the one whose clusters you could also see in a PCA or a kNN graph. Never read distances between clusters, or cluster sizes, from a t-SNE map (see the "what a 2D embedding distorts" item). For n above a few thousand use openTSNE, scikit-learn's Barnes-Hut implementation or a GPU implementation; this exact version needs n x n memory.

## Limits
O(n^2) time and memory per iteration. A single run can land in a different arrangement of clusters for another seed. 500 iterations suffice for small n; larger data need more. No support for out-of-sample points.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
