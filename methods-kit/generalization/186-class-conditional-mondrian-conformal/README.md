# Methods Kit 186 — Class-conditional (Mondrian) conformal coverage

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Calibrate conformal prediction sets separately for each cell type. A rare-class example shows how good average coverage can coexist with poor coverage of one type.

**Background:** Mondrian conformal prediction, Vovk, Gammerman & Shafer, Algorithmic Learning in a Random World, Springer 2005. This example uses type-specific calibration strata.

## Where it helps

Use class-specific coverage when a reference atlas contains rare populations likely to be overlooked by a pooled threshold.

## How it works

For every class, calculate one-minus-probability scores restricted to calibration cells with that true label. Take a finite-sample conformal quantile in each class and compare every candidate against its own threshold.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/186-class-conditional-mondrian-conformal/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "186-class-conditional-mondrian-conformal",
      "seed": 7,
      "alpha": 0.1,
      "target_coverage": 0.9,
      "class_prior": [
        0.45,
        0.35,
        0.15,
        0.05
      ],
      "repeats": 20,
      "marginal": {
        "mean_coverage_by_true_class": [
          0.9427,
          0.966,
          0.915,
          0.0194
        ],
        "mean_overall_coverage": 0.9002,
        "mean_set_size": 0.956
      },
      "mondrian": {
        "mean_coverage_by_true_class": [
          0.9012,
          0.9008,
          0.8939,
          0.9026
        ],
        "mean_overall_coverage": 0.9001,
        "mean_set_size": 1.203
      },
      "with_only_5_calibration_cells_of_type_3": {
        "threshold_is_infinite_for_type_3": true,
        "needs_at_least_calibration_cells": 9
      }
    }

</details>

## Reading the result

The pooled threshold covers the rare class about 2% of the time even though overall coverage is about 90%. Mondrian sets raise rare-class coverage to about 90% with a larger average set size. Five calibration examples yield an infinite threshold at the requested coverage.

## Use it in your own project

Use `mondrian_thresholds(P_cal, y_cal, alpha)` and then `prediction_sets(P_new, thresholds)` with probabilities aligned by class. Build a calibration collection that contains each class. The Python package crepes supports Mondrian conformal workflows.

## Limits

Rare types often need more independent examples to make their sets informative. Within-class exchangeability matters, so a shift within the same type can affect coverage.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
