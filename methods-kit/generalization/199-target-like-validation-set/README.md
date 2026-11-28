# Methods Kit 199 — Picking a validation set that looks like the target domain

**Area:** generalization · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Use unlabelled target profiles to identify validation cells that resemble an intended application domain. The example compares random, whole-group and classifier-selected splits while exposing the loss of training coverage.

**Background:** Kernel maximum mean discrepancy, Gretton et al., JMLR 2012. Classifier two-sample methods, Lopez-Paz & Oquab, ICLR 2017. This example uses them as feature-only validation-set selection rules.

## Where it helps

Choose a validation design for transfer to a new donor, stage or region whose features are available. Whole-group folds are useful when the intended application is to independent specimens.

## How it works

Evaluate candidate regressions on random source cells, whole groups closest to the target by RBF maximum mean discrepancy, or source cells most likely to be target under a domain classifier. Refit the selected model on all source cells and measure it on an independently simulated labelled target.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/199-target-like-validation-set/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "199-target-like-validation-set",
      "seed": 7,
      "setup": "8 source groups along x0 in [-3, 3], 150 cells each; target near x0 = 2.4; candidates = polynomial degree 1-10; 20% held out",
      "example_data_set": {
        "target_error_by_degree": [
          0.327,
          0.339,
          0.265,
          0.268,
          0.119,
          0.122,
          0.094,
          0.093,
          0.091,
          0.092
        ],
        "random": {
          "chosen_degree": 9,
          "mean_x0_of_validation_cells": 0.17
        },
        "group_mmd": {
          "chosen_degree": 1,
          "mean_x0_of_validation_cells": 2.53
        },
        "adversarial": {
          "chosen_degree": 9,
          "mean_x0_of_validation_cells": 2.44
        }
      },
      "repeats": 30,
      "shifted_target": {
        "random": {
          "mean_regret": 0.0005,
          "fraction_picking_best_degree": 0.3,
          "mean_rank_corr_with_target_error": 0.928,
          "mean_abs_gap_validation_vs_target_error": 0.0093
        },
        "group_mmd": {
          "mean_regret": 0.1536,
          "fraction_picking_best_degree": 0.067,
          "mean_rank_corr_with_target_error": -0.314,
          "mean_abs_gap_validation_vs_target_error": 0.427
        },
        "adversarial": {
          "mean_regret": 0.0004,
          "fraction_picking_best_degree": 0.3,
          "mean_rank_corr_with_target_error": 0.777,
          "mean_abs_gap_validation_vs_target_error": 0.0087
        }
      },
      "target_like_source": {
        "random": {
          "mean_regret": 0.002,
          "fraction_picking_best_degree": 0.3,
          "mean_rank_corr_with_target_error": 0.94,
          "mean_abs_gap_validation_vs_target_error": 0.0099
        },
        "group_mmd": {
          "mean_regret": 0.0043,
          "fraction_picking_best_degree": 0.2,
          "mean_rank_corr_with_target_error": 0.931,
          "mean_abs_gap_validation_vs_target_error": 0.0118
        },
        "adversarial": {
          "mean_regret": 0.0622,
          "fraction_picking_best_degree": 0.333,
          "mean_rank_corr_with_target_error": 0.563,
          "mean_abs_gap_validation_vs_target_error": 0.1294
        }
      }
    }

## Reading the result

The whole-group split matches the shifted target feature mean but chooses weaker models here because removing those groups leaves little nearby training data. The classifier-selected split has a slightly closer average error estimate under shift, while random splitting performs better without a shift.

## Use it in your own project

Call `select_model(Xs, ys, groups, Xt, split, frac, rng)` with aligned (cells, shared_features) arrays and one label and group per source cell. Actual target labels are used only for the synthetic comparison. scikit-learn GroupKFold provides a grouped baseline.

## Limits

A similar feature distribution does not ensure comparable error when outcomes shift. Row-wise selection can retain near-duplicates across donors, and holding out the nearest group can misrepresent the training support of the final fit.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
