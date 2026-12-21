# Methods Kit 185 — Conformal prediction sets for cell-type annotation

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Return sets of plausible cell types with split-conformal prediction. The example compares two score rules and shows why coverage and set size both matter.

**Background:** Adaptive prediction sets, Romano, Sesia & Candès, NeurIPS 2020. This example includes a deterministic cumulative-mass score alongside one minus class probability.

## Where it helps

Offer a short list for ambiguous cells in an annotated atlas, and retain confidence information for downstream review.

## How it works

Fit the classifier before calibration. For each labelled calibration cell, calculate the score for its observed type and estimate a finite-sample quantile. For a query cell, include each candidate whose score meets that threshold. One rule uses one minus class probability, and the other accumulates sorted probabilities through the candidate class.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/185-conformal-sets-cell-type-annotation/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "185-conformal-sets-cell-type-annotation",
      "seed": 7,
      "alpha": 0.1,
      "target_coverage": 0.9,
      "top1_accuracy": 0.8585,
      "lac": {
        "coverage": 0.899,
        "mean_set_size": 1.096,
        "frac_singleton": 0.9025,
        "frac_empty": 0.0008,
        "mean_set_size_by_true_type": [
          1.02,
          1.019,
          1.021,
          1.225,
          1.19
        ]
      },
      "aps": {
        "coverage": 0.8968,
        "mean_set_size": 1.7615,
        "frac_singleton": 0.3777,
        "frac_empty": 0.0602,
        "mean_set_size_by_true_type": [
          1.436,
          1.838,
          1.77,
          2.33,
          1.481
        ]
      },
      "random_probabilities_lac": {
        "coverage": 0.8865,
        "mean_set_size": 4.419,
        "frac_singleton": 0.0,
        "frac_empty": 0.0
      }
    }

</details>

## Reading the result

Both rules cover close to 90% of test cell types in the example. The one-minus-probability rule produces smaller sets on these data, while random probabilities can reach similar coverage with much larger sets.

## Use it in your own project

Call `calibrate(P_cal, y_cal, alpha=0.1, method='lac')` and then `prediction_sets(P_new, q, method='lac')`. Use (cells, classes) probability matrices and integer class indices in column order. MAPIE includes other conformal classifiers.

## Limits

Coverage is marginal under exchangeability, so rare types can behave differently. Sets may be empty or large, and a classifier trained on a fixed vocabulary cannot propose a genuinely new type.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
