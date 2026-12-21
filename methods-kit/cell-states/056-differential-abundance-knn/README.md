# Methods Kit 056 — Differential abundance on kNN neighbourhoods

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example tests sample-level cell frequencies in overlapping neighbourhoods of a cell graph. It shows how changes localised to one end of a state can be diluted in whole-cluster comparisons.

**Background:** Neighbourhood differential abundance, Dann et al., Nature Biotechnology 2022 (Milo). Spatial FDR weighting, Lun, Richard & Marioni, Nature Methods 2017. This example implements the core ideas in NumPy.

## Where it helps

Compare cell-state abundance across conditions when independent specimens contribute different numbers of profiled cells.

## How it works

Choose representatives from the kNN graph and count the cells contributed by each specimen. Compare log proportions across the two conditions with a pooled t-test, then adjust for multiple testing using inverse k-distance weights.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/056-differential-abundance-knn/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "056-differential-abundance-knn",
      "seed": 7,
      "cells": 2000,
      "samples": "4 per condition",
      "k": 20,
      "planted_change": "2x more cells at one end (x > 2) of state 0 in condition 1",
      "neighbourhood_test_with_planted_change": {
        "n_nhoods": 188,
        "n_significant": 0,
        "significant_in_planted_region": 0,
        "significant_with_no_planted_cells": 0,
        "recall_of_planted_nhoods": 0.0,
        "median_logFC_in_region": 0.593,
        "true_logFC_in_region": 0.693
      },
      "significant_with_plain_BH_instead_of_spatial_FDR": 0,
      "whole_state_test_with_planted_change": {
        "state_0": {
          "logFC": 0.162,
          "p": 0.2697
        },
        "state_1": {
          "logFC": -0.105,
          "p": 0.2307
        },
        "state_2": {
          "logFC": -0.077,
          "p": 0.4278
        }
      },
      "no_change_control": {
        "n_nhoods": 185,
        "n_significant": 0
      }
    }

</details>

## Reading the result

The local median log-fold estimate is nearer the planted change than the whole-state estimate. With four specimens per condition and many tests, no neighbourhood passes the adjusted cutoff in this run.

## Use it in your own project

Use `milo_like(X, sample_of_cell, condition_of_sample, k, prop, rng)` with cells by features and aligned specimen identifiers. Use miloR for covariate-aware negative-binomial tests and sparse graphs.

## Limits

Small sample sizes and overlapping neighbourhoods limit power. The pooled t-test assumes comparable sample-level variances and omits batch covariates. The weighted adjustment is a teaching approximation and provides no blanket false-discovery guarantee for overlapping groups.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
