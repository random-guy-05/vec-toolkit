# Toolkit 155 — Forking paths: trying many pipelines and reporting the best, and the max-T fix

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Normalisation, filtering and the choice of summary statistic are all defensible, and a participant who tries several and reports the one with the smallest p-value has run many tests while reporting one. This item builds 18 reasonable pipelines, measures the false-positive rate of "report the best one" on data with no effect, and implements the Westfall–Young max-T permutation adjustment, which restores error control without assuming the pipelines are independent.

## Why it matters for the next edition
Local validation and DE-style checks on perturbation, stage and extrapolation tasks all involve choices (log or raw, drop low-depth cells or not, mean or fraction-above-median) made after seeing data. If the choice is made by looking at which pipeline separates two conditions best, the p-value no longer means what it says. The adjustment lets a participant explore all the pipelines and still report an honest p-value, at a cost they can measure.

## What the tool does
Pipelines are every combination of transform (raw, log1p, sqrt), cell filter (none, drop the lowest 10% or 20% by depth) and statistic (difference of means, or difference in the fraction of cells above the pooled median): 18 in total. Each yields a statistic for the observed labels and for each of B label permutations.

- `per_path_p(obs, perm)` is the per-pipeline permutation p-value `(1 + count) / (1 + B)`.
- `westfall_young_maxt(obs, perm)` standardises each pipeline's statistic by its permutation SD, takes the maximum absolute standardised value across pipelines within each permutation, and returns for each pipeline `(1 + #{max_perm >= t_obs}) / (1 + B)`. The adjusted p-values control the family-wise error over all 18 pipelines because every permutation recomputes every pipeline on the same shuffled labels, so the correlation between pipelines is part of the null.

The study uses 200 cells with variable depth and gamma-Poisson counts, 200 simulated datasets and 199 permutations. The `effect` is a multiplicative change of `exp(0.25)` in group 1.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/155-forking-paths-maxt/tool.py --seed 7

## Reference output (seed 7)
    {
      "cells": 200,
      "sims": 200,
      "permutations": 199,
      "alpha": 0.05,
      "no_effect_rejection_rates": {
        "single_prespecified_path": 0.04,
        "best_of_18_paths": 0.175,
        "westfall_young_adjusted_best": 0.05,
        "mean_null_corr_between_paths": 0.8096,
        "n_paths": 18
      },
      "effect_0.25_rejection_rates": {
        "single_prespecified_path": 0.405,
        "best_of_18_paths": 0.535,
        "westfall_young_adjusted_best": 0.42,
        "mean_null_corr_between_paths": 0.8149,
        "n_paths": 18
      }
    }

## Reading the result
Rates are fractions of 200 datasets, so the standard error is about 0.015 near 0.05 and about 0.035 near 0.4.
- No effect: the single pre-specified pipeline (log1p, no filter, mean difference) rejects 4.0% of the time. Reporting the best of 18 rejects 17.5%, about 3.5 times the nominal 5%. The Westfall–Young adjusted minimum p rejects 5.0%.
- The inflation is 17.5% and not the 60% that independent tests would give (`1 - 0.95^18`) because the pipelines are strongly correlated: the mean null correlation between pipeline statistics is 0.81. Pipelines that are variations of each other add less multiplicity than the count suggests.
- With a true multiplicative effect of `exp(0.25)`, the pre-specified pipeline detects it 40.5% of the time, the adjusted best 42.0%, and the unadjusted best 53.5%. The 53.5% is not power: it includes the false-positive rate of the same selection (17.5% when there is nothing). Adjusting costs almost nothing here, and trying more pipelines does not make the real signal easier to see.

## Use it on your own predictions
    from tool import multiverse_stats, per_path_p, westfall_young_maxt, random_label_perms
    perms = random_label_perms(rng, labels, 999)                      # (B, N) boolean
    names, obs, perm = multiverse_stats(counts, depth, labels, perms)
    p_adj = westfall_young_maxt(obs, perm)                            # one adjusted p per pipeline
To use your own pipelines, replace `pipeline_values` so that it yields `(name, keep_mask, per_cell_value)` for each one. Every pipeline must be recomputed on the permuted labels; filters or transforms that depend on the labels invalidate the shuffle.

## Limits
- Valid when cells are exchangeable under the null. For specimen-structured data permute specimens (item 147).
- It controls the error over the pipelines you enumerate. Pipelines tried but not written down, or invented after seeing the result, are not covered.
- The pipelines are cheap here. For expensive ones (retraining a model per path) the permutation approach may not be affordable.
- Single-step max-T is conservative when pipelines differ greatly in power; step-down versions are more powerful but not implemented here.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
