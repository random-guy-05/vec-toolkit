# Methods Kit 187 — CORAL: aligning feature covariances across domains

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Align covariance across two expression datasets with CORAL. The example shows how a source-trained classifier responds to a simulated difference in feature covariance.

**Background:** Correlation Alignment, Sun, Feng & Saenko, AAAI 2016. This example also supports optional mean matching.

## Where it helps

Try second-order alignment as a baseline when transferring a model across platforms measured on shared features. Consider a low-dimensional representation when the gene count exceeds the number of training specimens.

## How it works

Centre source features, whiten with the inverse square root of the regularised source covariance and recolour with the target covariance square root. Estimate the matrix powers by symmetric eigen-decomposition.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/187-coral-feature-covariance-alignment/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "187-coral-feature-covariance-alignment",
      "seed": 7,
      "covariance_distance_before": 0.25878,
      "covariance_distance_after": 2.4e-07,
      "mean_difference_before": 1.889,
      "mean_difference_after_covariance_only": 1.889,
      "target_accuracy_source_classifier_no_adaptation": 0.7875,
      "target_accuracy_source_classifier_after_coral": 0.9075,
      "target_accuracy_classifier_trained_on_target_labels": 0.9275,
      "identical_domains_max_change": 0.0
    }

</details>

## Reading the result

The covariance distance falls by several orders of magnitude and target annotation accuracy improves. Applying the transformation to an identical feature distribution leaves it effectively unchanged.

## Use it in your own project

Call `coral(Xs, Xt, reg, match_mean=True)` with (cells, shared_features) inputs. Fit a source classifier on the returned aligned features and apply it to target features in the target coordinate system. The ADAPT library implements CORAL among other alignment methods.

## Limits

Matching covariance does not identify the biological counterpart of each direction. Differences in cell-type composition can drive the alignment, and weakly estimated covariance needs regularisation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
