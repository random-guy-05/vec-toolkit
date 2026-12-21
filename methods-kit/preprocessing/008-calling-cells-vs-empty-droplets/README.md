# Methods Kit 008 — Calling cells versus empty droplets: knee point and a Dirichlet-multinomial test

**Area:** preprocessing · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

Most barcodes in a droplet run contain no cell. A cut on total counts keeps cells with plenty of RNA but discards small cells such as little or quiescent cells, and some RNA-rich empty droplets get through. Testing each barcode's profile against the ambient profile can tell a small cell from an empty droplet with the same total. This item implements the knee, a Dirichlet-multinomial Monte Carlo test and BH control, and measures both on planted barcodes.

**Background:** Knee-point filtering as in the rank plot used by Cell Ranger and DropletUtils (barcodeRanks); empty-droplet test, Lun et al., Genome Biology 2019 (EmptyDrops). A minimal NumPy implementation of the idea, not their software; the ambient profile smoothing and the Dirichlet concentration fit are simpler.

## Where it helps
Droplet scRNA-seq of embryonic tissues, where small or low-RNA cell types (early progenitors, certain blood or neural cells) are easily lost by a count cut. It also applies to any assay with an ambient background, including some imaging cytometry. Use it before normalisation and doublet detection, and check afterwards that the recovered low-count cells form a coherent cluster rather than a smear.

## How it works
1. Knee: sort barcodes by total counts. The slope of log total against log rank is measured over a window of ranks; the steepest drop gives the threshold. Barcodes above it are called cells.
2. Ambient profile `p`: pooled, smoothed counts of barcodes with at most 25 counts.
3. Concentration `alpha` of a Dirichlet-multinomial `DM(n, alpha p)` is fitted on those barcodes by grid search; empty droplets vary more than a plain multinomial predicts.
4. For each barcode between a lower total and the knee, the statistic is the multinomial log-likelihood `sum_g x_g log p_g`. The null distribution is simulated with the barcode's own total: draw `q ~ Dirichlet(alpha p)`, then `x ~ Multinomial(n, q)`. The p-value is `(1 + #{null <= observed}) / (n_sim + 1)`.
5. Benjamini-Hochberg adjustment over the tested barcodes; those with q below the FDR are cells.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/008-calling-cells-vs-empty-droplets/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "008-calling-cells-vs-empty-droplets",
      "seed": 7,
      "n_barcodes": 2810,
      "n_cells": 250,
      "n_small_cells": 60,
      "knee_total_count": 605.0,
      "barcodes_tested_below_knee": 319,
      "empty_droplets_with_total_ge_40": 259,
      "fitted_dirichlet_concentration": 500.0,
      "knee_only": {
        "cells_recovered": 1.0,
        "small_cells_recovered": 0.0,
        "empty_droplets_called": 0,
        "false_discovery_proportion": 0.0
      },
      "knee_plus_profile_test": {
        "cells_recovered": 1.0,
        "small_cells_recovered": 1.0,
        "empty_droplets_called": 1,
        "false_discovery_proportion": 0.0032
      }
    }

</details>

## Reading the result
There are 2810 barcodes: 2500 empty, 250 cells (about 3000 counts) and 60 small cells (about 150 counts, a different type). The knee is at 605 counts and calls all 250 cells but none of the small cells (recall 0.0), with no empty droplets. Adding the profile test on the 319 barcodes between 40 counts and the knee (259 of them empty droplets) recovers all 60 small cells (recall 1.0) and calls 1 empty droplet (false discovery proportion 0.0032 at a 5% FDR). The fitted Dirichlet concentration is 500, near the 300 used to generate the empty droplets. The Monte Carlo p-value cannot be smaller than 1/400, so the number of simulations limits how strict the FDR can be.

## Use it in your own project
`call_cells(X, ambient_max=25, test_min=40, fdr=0.05, n_sim=399, seed=0)` takes a raw `(barcodes, genes)` count matrix including empty barcodes and returns a dict with the boolean `called`, the `knee`, p- and q-values and the fitted `alpha`. Set `ambient_max` well below the counts of any real cell, and use more simulations for strict FDR. Use gene subsets of a few thousand genes for speed. In practice use `DropletUtils::emptyDrops` or CellBender, which scale better.

## Limits
Dense matrices and a Python loop over candidate barcodes, so a few thousand candidates is the practical range. Small cells whose profile looks like the ambient profile cannot be separated by this test. The knee rule assumes a clean cliff between cells and the rest. The simulation's ambient profile comes mostly from one type, which makes the test easy for the rare type.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
