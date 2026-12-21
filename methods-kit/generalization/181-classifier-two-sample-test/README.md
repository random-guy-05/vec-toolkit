# Methods Kit 181 — Classifier two-sample test for dataset shift

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Test whether expression profiles from two datasets are distinguishable with held-out predictions. Mean and variance shifts show which patterns a linear or quadratic classifier can detect.

**Background:** Classifier two-sample test, Lopez-Paz & Oquab, ICLR 2017. This example uses a logistic classifier and randomisation inference.

## Where it helps

Check for a distribution difference between assays, donors or developmental stages before transferring a model. Compare cell subsets with matching biological composition when the question concerns an assay effect.

## How it works

Balance the two dataset sizes, assign binary dataset labels and predict them in stratified folds. Add squared features to detect variance shifts. Refit after permutations of the labels to build a null distribution of held-out accuracy.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/181-classifier-two-sample-test/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "181-classifier-two-sample-test",
      "seed": 7,
      "n_per_dataset": 200,
      "n_genes": 20,
      "cases": {
        "no_shift": {
          "accuracy": 0.53,
          "z": 1.2,
          "p_normal": 0.1151,
          "p_perm": 0.1707
        },
        "mean_shift_0.5_in_2_of_20_genes": {
          "accuracy": 0.61,
          "z": 4.4,
          "p_normal": 0.0,
          "p_perm": 0.0244
        },
        "variance_only_x2_linear_features": {
          "accuracy": 0.5225,
          "z": 0.9,
          "p_normal": 0.1841,
          "p_perm": 0.2927
        },
        "variance_only_x2_quadratic_features": {
          "accuracy": 0.665,
          "z": 6.6,
          "p_normal": 0.0,
          "p_perm": 0.0244
        }
      },
      "top3_genes_by_classifier_weight": [
        0,
        1,
        4
      ],
      "rejection_rate_at_5pct_no_shift_40_reps": 0.05,
      "rejection_rate_at_5pct_with_shift_40_reps": 1.0
    }

</details>

## Reading the result

Linear features detect the planted mean shift. The variance-only example is more detectable with squared features, which raises accuracy from about 0.52 to 0.67.

## Use it in your own project

Call `c2st(A, B, quad=True, n_perm=199, seed=7)` with two (cells, shared_features) arrays. For a larger project, fit a scikit-learn classifier under a group-aware cross-validation scheme and reproduce the full fitting pipeline in each permutation.

## Limits

Classifier power depends on feature representation and sample size. Cross-validation predictions share training data, so prefer the permutation reference over the reported normal approximation when labels are exchangeable. For correlated cells, use a specimen-level design.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
