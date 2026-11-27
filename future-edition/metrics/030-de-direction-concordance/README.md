# Toolkit 030 — DE direction concordance: how zeros are scored, and the ceiling from finite cells

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

A direction score asks, for genes the truth calls differentially expressed, whether the predicted change has the same sign. A prediction with exactly zero change on a gene has no sign, and different conventions give very different scores. This item scores four predictions under three conventions, and computes the score a perfect model would get from a finite number of cells.

This is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definition.

## Why it matters for the next edition
In the perturbation task, an "unchanged" or control-copy baseline predicts a zero change for every gene. Whether that scores 0, 0.5 or is excluded decides the floor of the direction metric and what a modest model has to beat. A participant tuning locally should know which convention their local scorer is using. Separately, a prediction made from a few cells has sign errors on small effects, which can be predicted in advance.

## What the tool does
`direction_score(d_pred, d_true, de_mask, zero)` is the fraction of truth-DE genes where `sign(pred) == sign(truth)`, with three conventions for `pred == 0`: `wrong` (counts as a miss), `half` (0.5 credit), `exclude` (drop those genes; returns `None` if none remain). For an unbiased estimate with Gaussian error `se`, the expected score is `mean_g Phi(|delta_g| / se)` (`expected_direction`). The truth has 500 genes, 60 with an effect in 0.25 to 1.2.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/030-de-direction-concordance/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "030-de-direction-concordance",
      "seed": 7,
      "n_truth_de": 60,
      "scores_by_zero_convention": {
        "copy_control_all_zero": {
          "wrong": 0.0,
          "half": 0.5,
          "exclude": null
        },
        "good_half_scale_plus_noise": {
          "wrong": 0.9333,
          "half": 0.9333,
          "exclude": 0.9333
        },
        "half_genes_left_at_zero": {
          "wrong": 0.5,
          "half": 0.75,
          "exclude": 1.0
        },
        "estimated_from_15_cells": {
          "wrong": 0.9667,
          "half": 0.9667,
          "exclude": 0.9667
        }
      },
      "finite_cell_estimate": {
        "se": 0.3651,
        "expected_Phi": 0.9452,
        "simulated_mean_200": 0.9457
      },
      "note": "illustrative reimplementation; check veckit for the official definition"
    }

## Reading the result
- The all-zero control copy scores 0.0 under `wrong`, 0.5 under `half` and `null` under `exclude`. Three conventions put the same prediction at the floor, in the middle, and undefined.
- A prediction with half of the truth-DE genes left at zero and the rest exact scores 0.5, 0.75 and 1.0. Under `exclude` a model that covers half the genes looks perfect, so exclusion needs a coverage requirement alongside it.
- A prediction at half the true scale plus noise (0.2 SD) scores 0.9333 under all three conventions: direction does not depend on magnitude (scaling a prediction by a positive constant leaves it unchanged, and negating it gives 1 minus the score).
- A prediction estimated from 15 cells per group (se 0.3651) scores 0.9667 in this single draw. The expected score is 0.9452 and the mean over 200 simulated draws is 0.9457, so even an unbiased model loses about 5 points on this metric from sampling alone.

## Use it on your own predictions
    from tool import direction_score, expected_direction
    s = direction_score(delta_pred, delta_true, de_mask, zero="half")   # arrays over genes; de_mask boolean
    ceiling = expected_direction(delta_true, de_mask, se)               # se of your estimate of delta

Report all three conventions, or state which one is used. `expected_direction` gives the ceiling for an unbiased estimator with standard error `se`; for a two-group log-scale difference, `se = sigma * sqrt(1/n1 + 1/n2)`.

## Limits
- Assumes a Gaussian, unbiased error with the same `se` for every gene, and a known truth effect size. Real genes have unequal `se` and the truth itself is noisy.
- The simulated truth has a clean effect floor of 0.25 with no near-threshold genes; items 031 and 032 cover threshold and truth-noise effects.
- The DE mask here comes from the true effect; in practice it comes from a noisy estimate.
- The official definition of DE genes and the treatment of zero change may differ.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
