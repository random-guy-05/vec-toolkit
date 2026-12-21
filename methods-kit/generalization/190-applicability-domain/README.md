# Methods Kit 190 — Applicability domain: flagging inputs outside the training data

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Flag query cells outside the support of the reference used to train a model. The example contrasts per-gene ranges, linear leverage and neighbourhood distance when expression correlations change.

**Background:** Model applicability domains and distance-based rules, Sahigara et al., Molecules 2012. This example implements range, leverage and neighbour-distance checks.

## Where it helps

Identify cells whose predictions need review because they have unusual combinations of expression values. Compare the flags with holdout errors for the model and feature space you use.

## How it works

Fit mean and scale on reference cells. Compare standardized distances to nearest reference cells against a leave-one-out distance quantile. Also compute leverage in the reference design and a simple range check per feature.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/190-applicability-domain/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "190-applicability-domain",
      "seed": 7,
      "n_train": 800,
      "n_features": 6,
      "thresholds": {
        "leverage": 0.0262,
        "knn_distance": 0.5859
      },
      "fresh_in_distribution": {
        "flagged_by_leverage": 0.003,
        "flagged_by_knn": 0.063,
        "flagged_by_range": 0.011,
        "median_abs_error_of_model": 0.145
      },
      "off_manifold_inside_every_range": {
        "flagged_by_leverage": 0.712,
        "flagged_by_knn": 0.769,
        "flagged_by_range": 0.01,
        "median_abs_error_of_model": 0.447
      },
      "wider_population": {
        "flagged_by_leverage": 0.905,
        "flagged_by_knn": 0.96,
        "flagged_by_range": 0.485,
        "median_abs_error_of_model": 0.617,
        "median_error_flagged_by_knn": 0.685,
        "median_error_not_flagged_by_knn": 0.149
      }
    }

</details>

## Reading the result

The off-manifold example stays within individual gene ranges for most cells. Neighbour distance flags about 77% of that group and the range check flags about 1%.

## Use it in your own project

Fit `ApplicabilityDomain(k=5, quantile=0.95).fit(X_ref)` on an (n, d) reference and call `flags(X_query)` with matching feature columns. Use scikit-learn NearestNeighbors if a dense reference-by-query distance table is too large.

## Limits

A domain flag measures support in the chosen representation. It cannot detect an outcome relationship changing at the same feature values, and the example leverage cutoff is a heuristic.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
