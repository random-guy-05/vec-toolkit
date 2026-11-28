# Methods Kit 030 — Trustworthiness and continuity of an embedding

**Area:** representation · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A 2D embedding of cells can go wrong in two separate ways: it can put cells side by side that are far apart in the data, or it can pull apart cells that were neighbours. Trustworthiness measures the first error and continuity the second, using neighbour ranks rather than raw distances. This item computes both, checks them three independent ways, and shows a fold and a tear of a ring of cells moving them in opposite directions.

**Background:** trustworthiness and continuity; Venna & Kaski, ICANN 2001 (and Venna & Kaski, Neural Networks 2006). The co-ranking matrix view is from Lee & Verleysen, Neurocomputing 2009. A minimal NumPy implementation of these definitions.

## Where it helps
- Comparing embeddings of scRNA-seq or imaging-derived features (PCA, t-SNE, diffusion maps, force layouts) on what they get wrong, not just on whether the picture looks clean.
- Checking whether apparent contacts between clusters or trajectory branches in a 2D map are real (trustworthiness) or whether a continuous process such as the cell cycle or a differentiation path has been cut into islands (continuity).
- Choosing embedding settings (perplexity, number of neighbours, diffusion time) by a number at several neighbourhood sizes k.

## How it works
- For each cell i, rank all other cells by distance in the data, r_X(i, j) = 1 for the nearest, and separately in the map, r_Y(i, j).
- Trustworthiness: U_k(i) is the set of cells among i's k map neighbours that are not among its k data neighbours (intruders). Each intruder costs r_X(i, j) - k, so a false neighbour that is far away in the data costs more:
  T(k) = 1 - 2 / (n k (2n - 3k - 1)) * sum_i sum_{j in U_k(i)} (r_X(i, j) - k).
- Continuity C(k) is the same with data and map swapped: data neighbours that are missing from the map neighbourhood, weighted by their map rank.
- The normaliser is the largest possible penalty, so both lie in [0, 1]; it requires k < n/2.
- Co-ranking matrix Q[l, m] counts pairs with data rank l and map rank m. Intruders are the entries below the top-left k x k block and missed neighbours the entries to its right, so T and C can be read off one matrix.
- For a map unrelated to the data, each map neighbour is an intruder with probability (n-1-k)/(n-1), with data rank uniform on k+1..n-1, giving E[T] = 1 - (n-k)(n-1-k) / ((n-1)(2n-3k-1)), about 0.5 for k much smaller than n.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/030-trustworthiness-continuity/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "030-trustworthiness-continuity",
      "seed": 7,
      "n_cells": 300,
      "data": "300 cells on a noisy ring (radius 10, noise sd 0.3) in 10 dimensions",
      "by_embedding": {
        "faithful_pca": {
          "k_5": {
            "trustworthiness": 0.996,
            "continuity": 0.997,
            "knn_preserved": 0.691
          },
          "k_20": {
            "trustworthiness": 1.0,
            "continuity": 1.0,
            "knn_preserved": 0.968
          },
          "k_60": {
            "trustworthiness": 1.0,
            "continuity": 1.0,
            "knn_preserved": 0.996
          }
        },
        "fold_projection_to_1d": {
          "k_5": {
            "trustworthiness": 0.75,
            "continuity": 0.971,
            "knn_preserved": 0.26
          },
          "k_20": {
            "trustworthiness": 0.762,
            "continuity": 0.972,
            "knn_preserved": 0.483
          },
          "k_60": {
            "trustworthiness": 0.782,
            "continuity": 0.939,
            "knn_preserved": 0.604
          }
        },
        "tear_into_12_arcs": {
          "k_5": {
            "trustworthiness": 0.993,
            "continuity": 0.924,
            "knn_preserved": 0.542
          },
          "k_20": {
            "trustworthiness": 0.981,
            "continuity": 0.882,
            "knn_preserved": 0.779
          },
          "k_60": {
            "trustworthiness": 0.7,
            "continuity": 0.654,
            "knn_preserved": 0.463
          }
        },
        "random_positions": {
          "k_5": {
            "trustworthiness": 0.498,
            "continuity": 0.527,
            "knn_preserved": 0.018
          },
          "k_20": {
            "trustworthiness": 0.514,
            "continuity": 0.528,
            "knn_preserved": 0.074
          },
          "k_60": {
            "trustworthiness": 0.545,
            "continuity": 0.551,
            "knn_preserved": 0.209
          }
        }
      },
      "expected_random_closed_form": {
        "k_5": 0.503,
        "k_20": 0.515,
        "k_60": 0.542
      },
      "agreement_on_60_cell_subsample_k7": {
        "max_abs_difference_rank_vs_coranking": 0.0,
        "max_abs_difference_rank_vs_brute_force": 0.0
      }
    }

## Reading the result
The data are 300 cells on a noisy ring in 10 dimensions. The PCA map keeps the ring and scores 0.996 / 0.997 (trustworthiness / continuity) at k = 5 and 1.0 / 1.0 at k = 20 and 60. Squashing the ring onto one axis (a fold) brings cells at angles +a and -a together: trustworthiness falls to 0.75 at k = 5 while continuity stays at 0.971, because data neighbours are still close in the map. Cutting the ring into 12 arcs of about 25 cells and laying them out in shuffled order (a tear) does the opposite at small k: trustworthiness 0.993, continuity 0.924 at k = 5 and 0.981 / 0.882 at k = 20. At k = 60, larger than an arc, the map neighbourhood spills into unrelated arcs and both drop (0.70 / 0.654), so the scale k decides which error you see. Random positions give 0.498, 0.514 and 0.545 for trustworthiness at k = 5, 20 and 60, close to the closed-form expectations 0.503, 0.515 and 0.542. The rank-matrix implementation agrees exactly with the co-ranking matrix and with a plain-Python loop on a 60-cell subsample. Simple kNN preservation (fraction of k neighbours kept) is low for every map at k = 5, even PCA (0.691), because noise reshuffles the nearest few; it cannot tell a fold from a tear.

## Use it in your own project
`rank_matrix(X)` takes an (n, d) array and returns the (n, n) integer rank matrix. `trustworthiness(X, Y, k)` and `continuity(X, Y, k)` take the data (use the PCA space your embedding was built from) and the (n, 2) map; pass precomputed `RX`, `RY` to reuse ranks across several k. `coranking_matrix(RX, RY)` and `tc_from_coranking(Q, k)` give all k at once. Report both measures at two or three k values (for example 10, 30, 100) on a subsample of a few thousand cells; the rank matrices are n x n. scikit-learn has `sklearn.manifold.trustworthiness` (no continuity; compute it by swapping the arguments), and pyDRMetrics and the co-ranking package cover the larger family of rank-based quality measures.

## Limits
O(n^2) memory and O(n^2 log n) time, so subsample large data. Ties in distances are broken by index, which matters only for duplicated cells or integer-valued maps. The measures say nothing about distances between clusters or cluster sizes beyond rank order (see item 031). A high score at one k does not imply a high score at another.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
