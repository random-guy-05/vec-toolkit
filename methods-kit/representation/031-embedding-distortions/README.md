# Methods Kit 031 — What a 2D embedding distorts: global distances and cluster sizes

**Area:** representation · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

It is tempting to read a t-SNE (or UMAP) picture of cells like a map: a big blob is a heterogeneous population, two blobs far apart are very different. Neighbour-based embeddings are not built to support those readings. This item plants three configurations with known answers, embeds them with PCA and with a small exact t-SNE, and puts the data, PCA and t-SNE values side by side so the distortions can be measured rather than argued about.

**Background:** t-SNE; van der Maaten & Hinton, Journal of Machine Learning Research 2008. The pitfalls shown here are discussed in Wattenberg, Viégas & Johnson, Distill 2016 ("How to use t-SNE effectively") and, for single-cell data, in Chari & Pachter, PLoS Computational Biology 2023. This item is a minimal NumPy demonstration of those points, not a reproduction of either paper's analyses.

## Where it helps
- Interpreting 2D maps of scRNA-seq, imaging-derived features or embryo-wide atlases: deciding which visual impressions (cluster size, cluster spacing, which cluster sits between which) can be stated in a paper and which must be checked in the original space.
- Choosing what to compute instead: within-cluster spread, centroid distances and cell counts in PCA space are cheap and do not depend on embedding settings.
- Teaching: each configuration isolates one property, so a reader can rerun it with their own embedding method (pass any function that maps (n, d) to (n, 2)).

## How it works
- Three planted configurations in 10 dimensions:
  1. three clusters of 60 cells with spread sd 0.5, 1.5 and 4.5, centres 60 apart;
  2. three clusters (sd 1) with centre distances A-B = 10 and A-C = 60;
  3. two clusters with the same spread (sd 1) and 30 versus 150 cells.
- Measures: per-cluster RMS radius (root-mean-square distance of cells to their centroid; for an isotropic Gaussian with sd s in d dimensions it is s * sqrt(d)), centroid distances, and the correlation of all pairwise distances between data and map (Shepard correlation).
- PCA is a linear projection. When the structure lies near a plane it keeps distance and spread ratios; when the data are exactly planar it is an isometry (tested).
- t-SNE matches each cell's neighbour distribution, with a Gaussian whose width is set per cell so that every cell has the same effective number of neighbours (the perplexity). Two consequences follow directly: a dense, tight cluster and a loose one get the same number of neighbours and so a similar footprint, and once clusters are far beyond each other's neighbourhoods their separation in the data no longer enters the objective. The map area a cluster takes grows with its number of cells.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/representation/031-embedding-distortions/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "031-embedding-distortions",
      "seed": 7,
      "n_dimensions": 10,
      "1_spread_sd_0.5_1.5_4.5": {
        "data": {
          "rms_radius_by_cluster": [
            1.45,
            4.55,
            14.85
          ],
          "largest_over_smallest": 10.26
        },
        "pca_2d": {
          "rms_radius_by_cluster": [
            0.59,
            1.92,
            6.54
          ],
          "largest_over_smallest": 11.02
        },
        "tsne_2d_perplexity_5": {
          "rms_radius_by_cluster": [
            8.69,
            9.69,
            9.34
          ],
          "largest_over_smallest": 1.07
        },
        "tsne_2d_perplexity_30": {
          "rms_radius_by_cluster": [
            1.74,
            1.77,
            1.76
          ],
          "largest_over_smallest": 1.01
        },
        "tsne_2d_perplexity_55": {
          "rms_radius_by_cluster": [
            0.46,
            0.47,
            0.47
          ],
          "largest_over_smallest": 1.01
        }
      },
      "2_distances_A_B_10_A_C_60": {
        "data": {
          "A_to_B": 10.11,
          "A_to_C": 60.31,
          "far_over_near": 5.96
        },
        "pca_2d": {
          "A_to_B": 10.11,
          "A_to_C": 60.31,
          "far_over_near": 5.97,
          "shepard_correlation_all_pairs": 1.0
        },
        "tsne_2d_perplexity_5": {
          "A_to_B": 41.14,
          "A_to_C": 44.03,
          "far_over_near": 1.07,
          "shepard_correlation_all_pairs": 0.64
        },
        "tsne_2d_perplexity_30": {
          "A_to_B": 26.16,
          "A_to_C": 26.75,
          "far_over_near": 1.02,
          "shepard_correlation_all_pairs": 0.704
        },
        "tsne_2d_perplexity_55": {
          "A_to_B": 16.31,
          "A_to_C": 21.77,
          "far_over_near": 1.33,
          "shepard_correlation_all_pairs": 0.84
        }
      },
      "3_counts_30_vs_150_same_spread": {
        "data": {
          "rms_radius_30_cells": 3.14,
          "rms_radius_150_cells": 3.15,
          "large_over_small": 1.0
        },
        "pca_2d": {
          "rms_radius_30_cells": 1.53,
          "rms_radius_150_cells": 1.52,
          "large_over_small": 0.99
        },
        "tsne_2d_perplexity_5": {
          "rms_radius_30_cells": 5.57,
          "rms_radius_150_cells": 17.41,
          "large_over_small": 3.13
        },
        "tsne_2d_perplexity_30": {
          "rms_radius_30_cells": 0.66,
          "rms_radius_150_cells": 3.67,
          "large_over_small": 5.59
        },
        "tsne_2d_perplexity_55": {
          "rms_radius_30_cells": 0.14,
          "rms_radius_150_cells": 1.98,
          "large_over_small": 14.07
        }
      }
    }

## Reading the result
1. Spread. In the data the widest cluster has 10.26 times the RMS radius of the tightest; PCA keeps this (11.02). t-SNE gives 1.07, 1.01 and 1.01 at perplexities 5, 30 and 55: the three clusters look the same size whatever their real spread.
2. Distances. In the data A-C is 5.96 times A-B; PCA gives 5.97 and a Shepard correlation of 1.0. t-SNE gives 1.07, 1.02 and 1.33 at perplexities 5, 30 and 55, with Shepard correlations 0.64 to 0.84: a cluster six times further away is drawn at about the same distance. Larger perplexity recovers a little global structure but nowhere near the true ratio.
3. Cell number. Both clusters have the same spread (radius ratio 1.0 in the data, 0.99 in PCA), but t-SNE draws the 150-cell cluster 3.13, 5.59 and 14.07 times wider at perplexities 5, 30 and 55. At perplexity 30 or above the 30-cell cluster's cells take neighbours from the other cluster too, which squeezes it further, so the size distortion depends on perplexity relative to cluster size.
In all three, t-SNE did what it is built to do (each cluster stays pure in the map, checked in the tests); the distortions are of quantities its objective never asked it to keep. Absolute map coordinates are also arbitrary across perplexities (the same clusters span very different ranges), so map units carry no meaning.

## Use it in your own project
`pca(X)`, `tsne(X, perplexity, n_iter, seed)`, `rms_radius(Z, labels)`, `centroid_distances(Z, labels)` and `shepard_correlation(X, Y)` all take (n, d) arrays and integer labels. To audit your own embedding, compute `rms_radius` and `centroid_distances` on your clusters in PCA space (say 30 to 50 components) and in the 2D map, and report the PCA-space values when a claim is about size or distance. The planted configurations (`spread_config`, `distance_config`, `count_config`) can be fed to any embedding function, for example umap-learn or openTSNE at production scale, to see how that method behaves.

## Limits
Isotropic Gaussian clusters are the simplest case; real populations are curved and continuous, where the same distortions appear but are harder to see. The exact t-SNE here is O(n^2) and meant for a few hundred cells. PCA preserves ratios only when the relevant structure is close to a plane; with many well-separated clusters it also distorts (it projects away separating directions). UMAP is not implemented here; it shares the neighbour-based objective but its size behaviour differs in detail.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
