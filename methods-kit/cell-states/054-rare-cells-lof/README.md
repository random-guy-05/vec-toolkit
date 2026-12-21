# Methods Kit 054 — Finding rare cell states with local outlier scores

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

Local outlier factor compares a cell’s local density with the densities of its neighbours. This example shows how the choice of neighbourhood size changes sensitivity to a small, internally dense group.

**Background:** Local outlier factor, Breunig et al., ACM SIGMOD 2000. This example implements the core ideas in NumPy.

## Where it helps

Prioritise unusual cells for review of QC, specimen representation, and state markers.

## How it works

Use reachability distance, the larger of a pairwise distance and the neighbour’s k-distance. Invert the mean reachability distance to obtain local density. Divide the neighbours’ average local density by the cell’s own value.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/054-rare-cells-lof/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "054-rare-cells-lof",
      "seed": 7,
      "n_cells": 1365,
      "rare_group_size": 10,
      "isolated_cells": 5,
      "by_neighbourhood_size_k": {
        "k_3": {
          "median_LOF_main_cells": 1.067,
          "median_LOF_rare_group": 1.037,
          "median_LOF_isolated_cells": 4.227,
          "AUROC_rare_vs_main": 0.383,
          "AUROC_rare_vs_main_knn_distance_baseline": 0.037
        },
        "k_5": {
          "median_LOF_main_cells": 1.067,
          "median_LOF_rare_group": 1.015,
          "median_LOF_isolated_cells": 4.409,
          "AUROC_rare_vs_main": 0.27,
          "AUROC_rare_vs_main_knn_distance_baseline": 0.03
        },
        "k_10": {
          "median_LOF_main_cells": 1.06,
          "median_LOF_rare_group": 1.106,
          "median_LOF_isolated_cells": 4.472,
          "AUROC_rare_vs_main": 0.708,
          "AUROC_rare_vs_main_knn_distance_baseline": 0.283
        },
        "k_15": {
          "median_LOF_main_cells": 1.057,
          "median_LOF_rare_group": 1.521,
          "median_LOF_isolated_cells": 4.41,
          "AUROC_rare_vs_main": 0.997,
          "AUROC_rare_vs_main_knn_distance_baseline": 0.966
        },
        "k_30": {
          "median_LOF_main_cells": 1.05,
          "median_LOF_rare_group": 1.86,
          "median_LOF_isolated_cells": 4.21,
          "AUROC_rare_vs_main": 1.0,
          "AUROC_rare_vs_main_knn_distance_baseline": 1.0
        }
      }
    }

</details>

## Reading the result

Isolated cells stay conspicuous across k. The coherent rare group is hard to find for k below its size and easier to find once neighbourhoods include surrounding cells.

## Use it in your own project

Use `lof(X, k)` on a suitably scaled cells-by-features embedding. scikit-learn LocalOutlierFactor provides accelerated neighbour search and a novel-point prediction mode.

## Limits

LOF flags density contrasts, which can come from low quality or sampling. A flagged group still needs biological review.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
