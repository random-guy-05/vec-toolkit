# Methods Kit 016 — Measuring batch mixing: a kBET-style test and the local inverse Simpson index

**Area:** preprocessing · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

After batch correction you need a number for "are the batches mixed?", and a second number for "are the cell types still apart?". Both kBET and LISI look at each cell's nearest neighbours: kBET asks whether the batch counts there match the global batch frequencies, LISI counts the effective number of batches (or cell types) in the neighbourhood. This item implements both, including the chi-square tail probability, and shows how they respond to a growing batch shift and to a cell type that only one batch contains.

**Background:** kBET, Büttner, Miao, Wolf, Teichmann & Theis, Nature Methods 2019; LISI (iLISI/cLISI), Korsunsky et al., Nature Methods 2019 (the Harmony paper). Minimal NumPy implementations of the ideas, not the published packages (kBET's automatic choice of k and its subsampling defaults are not reproduced).

## Where it helps
Checking any integration of scRNA-seq samples, embryos, donors or imaging specimens (for example items 013–015 of this kit) before clustering on the result; comparing integration settings; spotting a batch-specific population that integration should not merge. Report a batch-mixing number together with a biology-conservation number (cLISI, kNN type purity), because over-correction mixes batches by destroying cell types.

## How it works
Neighbours are the k nearest cells in the embedding, the cell itself excluded.

- kBET: for cell `i` with neighbour batch counts `o_b`, the expected counts are `e_b = k f_b` with `f_b` the global batch fraction. The statistic `sum_b (o_b - e_b)^2 / e_b` is compared with a chi-square distribution with `B - 1` degrees of freedom; the tail probability is the regularised upper incomplete gamma `Q((B-1)/2, x/2)`, computed by series or continued fraction. The reported number is the fraction of tested cells with `p < alpha`. For perfectly mixed data it should be near alpha, for separated batches near 1.
- LISI: for cell `i`, Gaussian weights `w_j ∝ exp(-beta d_ij^2)` over its `3 * perplexity` nearest neighbours, with `beta` found by bisection so that the weights have entropy `log(perplexity)`. LISI is `1 / sum_l (sum_{j in label l} w_j)^2`, between 1 and the number of labels. iLISI uses batch labels (higher is better mixed), cLISI uses cell types (near 1 is good).

The demo has two batches of 500 cells and three types; batch 2 is shifted by `delta` within-type standard deviations. A second scenario has no batch effect but a fourth type that only batch 2 contains.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/016-batch-mixing-kbet-and-lisi/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "016-batch-mixing-kbet-and-lisi",
      "seed": 7,
      "cells": 1000,
      "k": 25,
      "perplexity": 30,
      "batch_shift_sweep": {
        "0.0": {
          "kbet_rejection": 0.04,
          "mean_iLISI": 1.89,
          "mean_cLISI": 1.0
        },
        "0.5": {
          "kbet_rejection": 0.065,
          "mean_iLISI": 1.875,
          "mean_cLISI": 1.0
        },
        "1.0": {
          "kbet_rejection": 0.182,
          "mean_iLISI": 1.809,
          "mean_cLISI": 1.0
        },
        "2.0": {
          "kbet_rejection": 0.54,
          "mean_iLISI": 1.577,
          "mean_cLISI": 1.0
        },
        "4.0": {
          "kbet_rejection": 0.95,
          "mean_iLISI": 1.12,
          "mean_cLISI": 1.0
        }
      },
      "kbet_rejection_random_labels_mean_of_5": 0.036,
      "no_batch_effect_but_type_3_only_in_batch_2": {
        "kbet_rejection_all_cells": 0.191,
        "kbet_rejection_shared_type_cells": 0.082,
        "mean_iLISI_shared_types": 1.871,
        "mean_iLISI_type_3": 1.0,
        "kbet_rejection_run_within_each_shared_type": {
          "0": 0.054,
          "1": 0.038,
          "2": 0.05
        }
      }
    }

## Reading the result
With no shift the kBET rejection rate is 0.04 and with randomly permuted labels it averages 0.036, close to the nominal 0.05 (slightly below, because the chi-square approximation is conservative for small counts and neighbours are drawn without replacement). As the shift grows to 0.5, 1, 2 and 4 standard deviations the rejection rate rises to 0.065, 0.182, 0.54 and 0.95, while mean iLISI falls from 1.89 to 1.875, 1.809, 1.577 and 1.12. iLISI stays below 2 even with perfect mixing because a finite neighbourhood rarely has an exact 50/50 split. cLISI is 1.0 throughout: the types never mix. In the second scenario there is no batch effect at all, yet kBET over all cells rejects 0.191 of cells, and 0.082 even among shared-type cells, because the batch-only type makes the global batch fractions wrong for every neighbourhood; iLISI is 1.0 for the batch-only type, as it should be. Running kBET within each shared type gives 0.054, 0.038 and 0.05, back at alpha.

## Use it in your own project
`kbet(Z, batch, k=25, n_test=None, alpha=0.05, seed=0)` returns `(rejection_rate, p_values)`; `lisi(Z, labels, perplexity=30)` returns one value per cell; `knn_indices(Z, k)` lets you compute neighbours once and pass `nn`/`d2` to both. `Z` is a `(cells, dims)` embedding (the corrected PCs), labels are any array of length `cells`. Run kBET within each annotated cell type when compositions differ between batches, and compare iLISI with its value under randomly permuted batch labels rather than with the number of batches. Distances here are dense, fine to a few thousand cells; for large data use the kBET R package, harmonypy's `compute_lisi`, or the scIB metrics package.

## Limits
Both measures depend on k or perplexity and on the embedding dimension. kBET with unequal batch sizes and small k has low expected counts, where the chi-square approximation is rough. Neither measure tells you whether biology was removed; pair them with cLISI, kNN type purity or marker checks. Good mixing scores can come from over-correction.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
