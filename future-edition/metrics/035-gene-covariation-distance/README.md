# Toolkit 035 — Gene-gene co-variation: what per-gene checks cannot see

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Shuffling each gene's column independently keeps every gene's distribution exactly the same but destroys which genes go up together. Metrics that look at genes one at a time score that as perfect. This item shows that, and adds a correlation-matrix distance and a joint kernel metric that do see it.

The MMD here is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definition.

## Why it matters for the next edition
A generator of single cells can match every gene's marginal distribution and still produce cells that no real cell resembles, with genes of a module not co-expressed. For the temporal scRNA task and the 3D MERFISH tasks, a participant who checks only per-gene summaries could get this wrong without noticing. The correlation distance is a cheap extra diagnostic.

## What the tool does
`marginal_w1(x, y)` is the mean over genes of the 1D Wasserstein-1 distance with equal cell counts (sorted matching). `corr_distance(x, y)` is the root-mean-square difference of the off-diagonal gene-gene Pearson correlations. `mmd2_median(x, y)` is an unbiased Gaussian MMD^2 with the median pooled squared distance as the bandwidth parameter. The data has 24 genes in three modules (three latent factors with loadings 0.7 to 1.2, noise 0.6) and 500 cells. Predictions: a replicate, the truth with each column shuffled independently, a column-shuffled replicate, and a version with weaker module structure (noise 1.2).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/035-gene-covariation-distance/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "035-gene-covariation-distance",
      "seed": 7,
      "cells": 500,
      "genes": 24,
      "results": {
        "replicate": {
          "marginal_w1": 0.1472,
          "corr_distance": 0.0618,
          "mmd2_median": 0.00105
        },
        "column_shuffled_truth": {
          "marginal_w1": 0.0,
          "corr_distance": 0.3968,
          "mmd2_median": 0.00906
        },
        "column_shuffled_replicate": {
          "marginal_w1": 0.1472,
          "corr_distance": 0.3953,
          "mmd2_median": 0.01036
        },
        "weaker_modules_noise_1.2": {
          "marginal_w1": 0.3535,
          "corr_distance": 0.1835,
          "mmd2_median": 0.01678
        }
      },
      "note": "MMD here is an illustrative reimplementation; check veckit for the official definition"
    }

## Reading the result
- The column-shuffled truth has `marginal_w1` of exactly 0.0, better than the replicate's 0.1472: a per-gene metric ranks it as the best prediction possible.
- The correlation distance reveals it: 0.3968 against 0.0618 for the replicate, about 6.4x. The joint MMD agrees: 0.00906 against 0.00105.
- Shuffling a replicate instead of the truth leaves the marginal at the replicate's 0.1472, and still gives a correlation distance of 0.3953, so the loss is the shuffle and does not depend on the source.
- Weaker modules (noise 1.2) give a marginal distance of 0.3535, a correlation distance of 0.1835 (3x the replicate) and an MMD of 0.01678.
- In this setup MMD^2 for the shuffled replicate (0.01036) is slightly above the one for the shuffled truth (0.00906). The correlation distance is about equally large for both.

## Use it on your own predictions
    from tool import corr_distance, marginal_w1
    cd = corr_distance(pred_expr, truth_expr)        # (cells, genes); same genes in the same order
    cd_floor = corr_distance(truth_half_a, truth_half_b)

Compare with the floor from two halves of the truth at the same cell count, since the correlation distance depends on the number of cells and genes. `marginal_w1` needs equal numbers of cells; subsample otherwise.

## Limits
- With many genes and few cells, correlation estimates are noisy and the floor is high.
- Pearson correlation only sees linear co-variation; nonlinear dependence is not checked.
- Compares all gene pairs equally, so a large block of noise genes dilutes a real module error.
- One synthetic module structure; it does not say how real cells behave.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
