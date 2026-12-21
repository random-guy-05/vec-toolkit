# Methods Kit 200 — Removing features that identify the batch: a domain-classifier screen

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Screen individual features for their ability to identify an acquisition batch. The example shows how filtering affects both batch prediction and cell-state information under balanced and confounded designs.

**Background:** Contrast of technical effects and biological groups, Nygaard, Rødland & Hovig, Biostatistics 2016. This example uses held-out nearest-centroid batch classification as a feature audit.

## Where it helps

Inspect whether a representation is driven by imaging run, reagent lot or instrument. Use the flagged features alongside matched biological strata to decide which variables merit investigation.

## How it works

Fit a two-class threshold from each feature's batch means. On held-out cells, flag features whose mean of the two class recall values crosses a preset threshold. Refit multifeature audit classifiers with and without the flagged columns to quantify what changed.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/200-domain-classifier-feature-screen/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "200-domain-classifier-feature-screen",
      "seed": 7,
      "cutoff": 0.7,
      "technical_features": [
        0,
        1,
        2
      ],
      "biological_features": [
        3,
        4,
        5
      ],
      "results": {
        "balanced_design": {
          "batch_accuracy_by_feature": [
            0.905,
            0.908,
            0.898,
            0.497,
            0.503,
            0.504,
            0.487,
            0.496,
            0.515,
            0.54
          ],
          "flagged_features": [
            0,
            1,
            2
          ],
          "batch_accuracy_before": 0.989,
          "batch_accuracy_after": 0.511,
          "cell_state_accuracy_before": 0.989,
          "cell_state_accuracy_after": 0.987
        },
        "confounded_design": {
          "batch_accuracy_by_feature": [
            0.881,
            0.924,
            0.896,
            0.794,
            0.781,
            0.8,
            0.517,
            0.482,
            0.486,
            0.508
          ],
          "flagged_features": [
            0,
            1,
            2,
            3,
            4,
            5
          ],
          "batch_accuracy_before": 0.945,
          "batch_accuracy_after": 0.491,
          "cell_state_accuracy_before": 0.955,
          "cell_state_accuracy_after": 0.502
        }
      }
    }

</details>

## Reading the result

In the balanced example, the audit singles out the three technical features and keeps nearly all cell-state prediction accuracy. With confounding it also removes three state features, reducing state accuracy to chance in the simulation.

## Use it in your own project

Call `feature_screen(train, batch_train, validation, batch_validation, cutoff=0.7)` with matching (cell, feature) matrices and two-valued batch labels. Hold out whole specimens when possible. Use scikit-learn grouped validation for larger or multiclass audits.

## Limits

A predictable batch can reflect real differences in state prevalence. Univariate mean thresholds can miss joint effects and pure variance changes. Treat flags as evidence for review and verify both batch and biological endpoints on independent data.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
