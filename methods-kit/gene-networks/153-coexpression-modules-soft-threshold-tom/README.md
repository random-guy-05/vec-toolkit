# Methods Kit 153 — Co-expression modules with a soft threshold and topological overlap

**Area** Gene networks · **Kind** build · **Dependencies** NumPy

Group co-expressed features using a soft-powered correlation graph and topological overlap. The example illustrates the sensitivity of module recovery to the graph power.

**Background** Zhang & Horvath, Statistical Applications in Genetics and Molecular Biology, 2005, described weighted gene co-expression network analysis and soft thresholding.

## Where it helps

Use modules to summarize coordinated variation across animal specimens or annotated cell states, then compare their module summaries across biological conditions.

## How it works

Raise absolute correlations to a positive power, then calculate shared neighbourhood strength relative to the smaller degree of each pair. Cluster one minus this overlap with average linkage and cut the resulting tree. The first principal component summarizes each module.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/153-coexpression-modules-soft-threshold-tom/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "153-coexpression-modules-soft-threshold-tom",
      "seed": 7,
      "cells": 300,
      "genes": 130,
      "true_modules": 4,
      "scale_free_r2_by_power": {
        "1": -0.014,
        "2": 0.403,
        "3": 0.494,
        "4": 0.745,
        "5": 0.777,
        "6": 0.846
      },
      "scale_free_soft_power": 6,
      "modules_at_scale_free_power": 0,
      "illustrated_soft_power": 2,
      "modules_found": 4,
      "modules": {
        "module_1": {
          "size": 30,
          "majority_true_module": 1,
          "purity": 1.0,
          "abs_corr_eigengene_vs_true_program": 0.983,
          "hub_gene": "Kim7",
          "hub_is_top_loading_gene": true
        },
        "module_2": {
          "size": 25,
          "majority_true_module": 2,
          "purity": 1.0,
          "abs_corr_eigengene_vs_true_program": 0.986,
          "hub_gene": "Pos5",
          "hub_is_top_loading_gene": false
        },
        "module_3": {
          "size": 20,
          "majority_true_module": 3,
          "purity": 1.0,
          "abs_corr_eigengene_vs_true_program": 0.978,
          "hub_gene": "Bup4",
          "hub_is_top_loading_gene": false
        },
        "module_4": {
          "size": 15,
          "majority_true_module": 4,
          "purity": 1.0,
          "abs_corr_eigengene_vs_true_program": 0.972,
          "hub_gene": "Vap6",
          "hub_is_top_loading_gene": true
        }
      },
      "noise_genes_left_unassigned": 1.0,
      "ari_tom_modules_vs_truth": 1.0,
      "ari_plain_abs_correlation_vs_truth": 0.981,
      "ari_shuffled_truth_vs_truth": -0.006
    }

</details>

## Reading the result

The scale-free fit can favour a power that yields no sufficiently large modules at the fixed cut. The lower illustrated power recovers the planted modules, which shows why both the power and cut require stability checks.

## Use it in your own project

`find_modules(X, beta, height, min_size)` takes a (rows, genes) matrix with variable columns. Use WGCNA in R for larger networks and module-preservation analyses.

## Limits

Shared cell state and batch can produce similar associations. Validate module stability by specimen and avoid interpreting co-expression as direct regulation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
