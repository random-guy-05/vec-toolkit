# Toolkit 181 — A first submission, end to end, on a toy embryo

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Most first-week time is lost on workflow, not modelling: which array goes where, which checks to run before saving, and how to tell whether a baseline is any good. This item walks through the whole loop once on an invented challenge (load training stages, build a baseline, self-check, score locally, save), so the steps are familiar before you touch real data.

## Why it matters for the next edition
Every task type in the challenge (temporal scRNA, 3D MERFISH-style heart or embryo, perturbation) follows the same loop: training data in, one predicted cell population out. The toy here is a temporal extrapolation (two training stages, predict the next one), the same shape as a forward-in-time task. Run it once and you have a template for the order of operations. The real file formats, cell limits and metrics are on the official site and in veckit; this toy does not copy them.

## What the tool does
1. **Data.** `make_toy_challenge` makes 3 cell types and 40 genes, 1000 cells at stages 1 and 2, and a hidden truth at stage 3. Type fractions change linearly with stage, per-type gene means drift log-linearly, counts are Poisson with log-normal sequencing depth.
2. **Baselines.** `baseline_copy_last` copies stage 2. `baseline_trend` extrapolates the type fractions linearly (`f3 = f2 + step * (f2 - f1)`, clipped and renormalised) and each type's gene means log-linearly (`m3 = m2 * (m2 / m1) ** step`), then draws fresh Poisson counts while keeping each donor cell's depth.
3. **Self-checks.** `check_prediction` tests: 2D, gene count, finite, non-negative, integer-valued, within a cell limit (1500 here, invented), no empty cells.
4. **Local toy score.** Distance = RMS over genes of the differences in mean and SD of `log1p(counts per 1e3)`. Skill = `50 + 50 * (d_floor - d) / (d_floor - d_ceiling)`, with the floor = copy of the first training stage and the ceiling = one half of the truth against the other.
5. **Save.** `save_bundle` writes a compressed `.npz` (pass `--out file.npz`).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/181-first-submission-walkthrough/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "step1_data": {
        "train_stages": [
          1.0,
          2.0
        ],
        "target_stage": 3.0,
        "cells_per_stage": 1000,
        "genes": 40
      },
      "step3_score_anchors": {
        "floor_distance(copy_first_stage)": 0.5114,
        "ceiling_distance(split_half)": 0.0923
      },
      "step2_4_baselines": {
        "copy_last": {
          "n_cells": 1000,
          "checks_all_pass": true,
          "composition_L1_error": 0.252,
          "toy_distance": 0.282,
          "toy_skill": 77.37
        },
        "trend": {
          "n_cells": 1000,
          "checks_all_pass": true,
          "composition_L1_error": 0.042,
          "toy_distance": 0.1243,
          "toy_skill": 96.19
        }
      },
      "step3_broken_file_checks": {
        "all_finite": false,
        "all_pass": false
      },
      "step5_saved": null,
      "note": "toy challenge and toy score; see the official site for real formats and metrics"
    }

## Reading the result
- The anchors are a floor distance of 0.5114 (copy the first stage) and a ceiling of 0.0923 (truth half against truth half).
- `copy_last` passes every check but gets the composition wrong (L1 error 0.252) and scores 77.37.
- `trend` fixes most of the composition error (0.042) and scores 96.19. Here the toy world really is linear, which is why extrapolation works so well. Real development is not linear for long, so expect the gap to shrink or reverse over longer horizons.
- Part of the score near 100 comes from the construction: the 1000-cell prediction is compared with a 500-cell half, while the ceiling compares two 500-cell halves. Item 190 shows this effect on its own.
- A single NaN in the trend prediction makes `all_finite` (and so `all_pass`) false. Run the checks on every file you save.

## Use it on your own predictions
    from tool import check_prediction, toy_distance, save_bundle
    checks = check_prediction(X, n_genes=len(genes), cell_limit=LIMIT)  # LIMIT from the official site
    assert checks["all_pass"], checks
    d = toy_distance(X, X_heldout)            # any cells x genes count arrays
    save_bundle("pred.npz", X, genes, stage)  # local bookkeeping only, not the submission format
In a real task you do not have the truth. Score against a training stage you held out instead (item 192 shows how to choose one).

## Limits
- Everything is a toy: three types, a linear world, Poisson counts, an invented cell limit and an invented score.
- The `.npz` bundle is for your own records; the submission format is defined by the organisers.
- `check_prediction` is a pre-flight check, not an official validator.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
