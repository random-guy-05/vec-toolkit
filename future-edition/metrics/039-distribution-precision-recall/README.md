# Toolkit 039 — Precision and recall for generated cell populations

**Area:** Metric reimplementations and their behaviour · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

A single distribution distance such as MMD says how different two populations are, not how. This item implements a k-nearest-neighbour precision and recall (after Kynkaanniemi et al., 2019) and shows it telling apart a prediction that misses cell types from one that scatters cells into impossible states.

This is a diagnostic and not a challenge metric. The MMD shown next to it is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definitions.

## Why it matters for the next edition
A generated population can fail in two opposite ways. It can miss part of the truth (a cell type absent), or it can include cells that the truth does not contain. A distance on its own gives one number for both. Precision and recall give two, and tell a participant what to fix, for example a model that collapses to the common cell types versus one that adds too much noise.

## What the tool does
For a support set `S`, estimate its manifold as the union of balls around each point, with the radius the distance to its k-th nearest neighbour (k = 5, excluding the point itself). `coverage(S, Q, k)` is the fraction of query points inside that union. Precision = coverage of the predicted cells by the truth's balls (are predicted cells in real states?). Recall = coverage of the truth cells by the prediction's balls (are real states covered?). The truth has 6 cell types in 8 dimensions with 600 cells. Predictions: a replicate, one with 3 of the 6 types, one with noise doubled and one with noise halved.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/039-distribution-precision-recall/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "039-distribution-precision-recall",
      "seed": 7,
      "k": 5,
      "n_cells": 600,
      "results": {
        "replicate": {
          "precision": 0.93,
          "recall": 0.925,
          "mmd2_median": -0.00083
        },
        "mode_collapse_3_of_6_types": {
          "precision": 0.935,
          "recall": 0.4517,
          "mmd2_median": 0.05708
        },
        "overdispersed_sd_x2": {
          "precision": 0.2017,
          "recall": 1.0,
          "mmd2_median": 0.00233
        },
        "underdispersed_sd_x0.5": {
          "precision": 1.0,
          "recall": 0.1917,
          "mmd2_median": 0.00012
        }
      },
      "note": "diagnostic, not a challenge metric; MMD is an illustrative reimplementation"
    }

## Reading the result
- The replicate has precision 0.93 and recall 0.925, not 1.0: that is the ceiling for k = 5 and 600 cells.
- Mode collapse (3 of 6 types) gives precision 0.935 and recall 0.4517. Everything generated is plausible, half the truth is not covered. MMD^2 is 0.05708.
- Over-dispersion (noise doubled) gives precision 0.2017 and recall 1.0: most generated cells fall outside the truth, but all of the truth is covered. MMD^2 is 0.00233, about 25 times smaller than for mode collapse.
- Under-dispersion (noise halved) gives precision 1.0 and recall 0.1917, and an MMD^2 of 0.00012, barely above the replicate (-0.00083). A tight population around the right centres looks fine to MMD and has poor recall.
- So MMD ranks mode collapse far above the other two failures, which are as large in precision or recall terms but look almost normal to it.

## Use it on your own predictions
    from tool import precision_recall, coverage
    pr = precision_recall(pred, truth, k=5)       # (cells, features) arrays; returns {"precision", "recall"}

Compute it in a space where distances are meaningful (for example PCA of log-normalised expression). Compute a replicate or split-half reference at the same cell count, since the ceiling depends on k and n. The two sets may have different numbers of cells.

## Limits
- The k-NN balls depend on k and on the feature space; in high dimensions the estimates degrade.
- Precision and recall are fractions, so they are insensitive to how far outside the support a point lies.
- Not tuned for imbalanced types: a rare type is covered if any prediction is close to it.
- Uses dense pairwise distances; subsample for large samples.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
