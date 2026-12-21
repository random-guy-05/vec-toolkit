# Methods Kit 048 — Ranking marker genes by AUROC, effect size and specificity

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example compares four marker-ranking criteria on genes with different detection profiles. The ranking differences help distinguish candidates for identity markers from candidates for strong differential expression.

**Background:** The rank interpretation of AUROC follows Mann & Whitney, Annals of Mathematical Statistics 1947. Unequal-variance t statistics follow Welch, Biometrika 1947. This example implements the core ideas in NumPy.

## Where it helps

Select markers for cluster interpretation, reference labelling, or a follow-up panel of measurements.

## How it works

AUROC estimates how often a target cell has higher expression than a comparison cell, with ties split equally. Welch t divides the mean difference by its standard error, log-fold change compares means, and detection specificity emphasizes expression restricted to the target group.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/048-marker-gene-ranking/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "048-marker-gene-ranking",
      "seed": 7,
      "cells": 400,
      "target_cells": 100,
      "genes": 300,
      "mean_rank_by_gene_class": {
        "AUROC": {
          "clean": 4.5,
          "sparse": 28.5,
          "shared": 20.5,
          "broad": 12.5,
          "burst": 112.9,
          "background": 168.2
        },
        "Welch_t": {
          "clean": 4.5,
          "sparse": 28.5,
          "shared": 20.5,
          "broad": 12.5,
          "burst": 63.5,
          "background": 169.7
        },
        "log2FC": {
          "clean": 5.9,
          "sparse": 11.1,
          "shared": 26.5,
          "broad": 39.0,
          "burst": 22.5,
          "background": 170.4
        },
        "detection_specificity": {
          "clean": 4.5,
          "sparse": 16.6,
          "shared": 16.5,
          "broad": 294.5,
          "burst": 109.0,
          "background": 160.1
        }
      }
    }

</details>

## Reading the result

Clean markers rank well under all four measures. Log-fold change favours some sparse markers, while detection specificity puts broadly detected genes near the bottom.

## Use it in your own project

Supply counts and their normalised counterpart (cells, genes) and a Boolean target mask to `all_scores(C, N, mask)`. See Scanpy and Seurat for panel-scale workflows.

## Limits

These per-cell rankings are descriptive. Comparative inference across conditions generally needs biological replicates and sample-level models.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
