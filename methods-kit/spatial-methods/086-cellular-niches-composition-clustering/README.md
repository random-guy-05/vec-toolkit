# Methods Kit 086 — Cellular niches: clustering neighbourhood-composition vectors

**Area:** spatial-methods · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A niche is a recurring local mixture of cell types. Describe every cell by the cell-type composition of its k nearest neighbours and cluster those vectors: the clusters are niches, and they cut across cell types. This item implements the composition vectors, k-means with k-means++ seeding, silhouette choice of the number of niches and the adjusted Rand index, and measures how the neighbourhood size and the transform of the composition change recovery of planted niches.

**Background:** Neighbourhood-composition clustering ("cellular neighbourhoods"), Goltsev et al., Cell 2018 and Schürch et al., Cell 2020; k-means++ seeding, Arthur & Vassilvitskii, SODA 2007; silhouette, Rousseeuw, J. Computational and Applied Mathematics 1987; adjusted Rand index, Hubert & Arabie, J. Classification 1985. A minimal NumPy implementation of the idea.

## Where it helps
Multiplexed imaging (CODEX, IMC, MERFISH) and annotated 3D embryos, where cell types are already labelled and the next question is tissue organisation: which mixtures recur, where the boundary zones are, how a mutant changes the mixture around a structure. Niche labels are also a coarse, interpretable summary for comparing a simulated tissue with real data, and a covariate for spatial differential expression ("this type in niche 2 versus niche 3").

## How it works
1. For each cell, take its k nearest other cells and count their types; divide by k to get a composition vector on the simplex.
2. Transform: `sqrt` (Hellinger embedding, so Euclidean distance is the Hellinger distance between compositions), `clr` (centred log-ratio with a small pseudo-fraction) or `none`.
3. Cluster with Lloyd's k-means, k-means++ seeding and several restarts, keeping the lowest inertia.
4. If the number of niches is not given, pick the k with the largest mean silhouette.

k (neighbours) is the main choice. Too small and each vector is a noisy draw from the local mixture; too large and vectors blur across niche boundaries. The clr transform inflates differences between small fractions (which are mostly sampling noise at small k).

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/086-cellular-niches-composition-clustering/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "086-cellular-niches-composition-clustering",
      "seed": 7,
      "n_cells": 1400,
      "n_types": 5,
      "true_niches": 4,
      "ARI_cell_type_vs_niche": 0.231,
      "ARI_vs_planted_by_neighbours": {
        "k_nn=5": 0.482,
        "k_nn=15": 0.836,
        "k_nn=30": 0.879
      },
      "ARI_by_transform_k_nn=15": {
        "none": 0.82,
        "sqrt": 0.836,
        "clr": 0.606
      },
      "silhouette_choice": {
        "silhouette_by_k": {
          "2": 0.299,
          "3": 0.35,
          "4": 0.323,
          "5": 0.269,
          "6": 0.288,
          "7": 0.267
        },
        "chosen_k": 3,
        "ARI_vs_planted": 0.784
      },
      "no_niche_control_max_silhouette": 0.298,
      "planted_data_max_silhouette": 0.35
    }

## Reading the result
- Cell type alone agrees poorly with niche (ARI 0.231): each niche contains every type in different proportions.
- Recovery rises with neighbourhood size: ARI 0.482 at k = 5, 0.836 at k = 15 and 0.879 at k = 30. With niches this large, k = 30 still does not blur boundaries much; with small structures it would.
- At k = 15 the Hellinger (`sqrt`) transform gives 0.836, raw fractions 0.82 and clr 0.606.
- The silhouette picks 3 niches (0.35) rather than the true 4 (0.323), and the resulting ARI is 0.784. The no-niche control, with type labels shuffled, still reaches a maximum silhouette of 0.298. The silhouette is a weak guide here; compare it with a shuffled control on your own data, and treat the number of niches as a modelling choice to check against anatomy.

## Use it in your own project
- `neighbourhood_composition(coords, types, n_types, k, include_self=False)`: `coords` `(n, 2 or 3)`, `types` integer labels `0..n_types-1`. Returns `(n, n_types)` fractions.
- `find_niches(coords, types, n_types, k_nn=15, n_niches=None, k_range=range(2, 8), how="sqrt", seed=0)` returns labels, the chosen number and the silhouette per k.
- `kmeans`, `silhouette`, `adjusted_rand` are general-purpose.

A radius neighbourhood (cells within r microns) is an alternative to kNN when density varies a lot. The silhouette uses all pairwise distances, so subsample to a few thousand cells for it. For large data use scikit-learn's `KMeans`/`MiniBatchKMeans` on the composition matrix; squidpy and the Schürch et al. code implement the same workflow.

## Limits
k-means prefers round clusters of similar size. Composition ignores expression within types and the geometry within the neighbourhood. kNN search here is brute force (chunked O(n^2)). Niches are only as good as the cell-type labels they are built from.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
