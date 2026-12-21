# Methods Kit 196 — Few-shot annotation with class prototypes

**Area:** generalization · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Annotate new cell types from a small labelled support set using class prototypes. The example tests whether whitening variation within established types improves annotation of held-out types.

**Background:** Prototypical networks, Snell, Swersky & Zemel, NeurIPS 2017. This example uses mean prototypes and a covariance transform in place of a neural embedding.

## Where it helps

Adapt an atlas to a new study where experts have labelled only a few examples of each new class. Use previously labelled populations to learn a feature metric.

## How it works

Estimate a regularised within-type covariance on base classes and whiten features. Build one prototype per new type by averaging its few labelled examples. Classify held-out query cells by their distance to these prototypes.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/196-few-shot-annotation-prototypes/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "196-few-shot-annotation-prototypes",
      "seed": 7,
      "setup": "10 base types with 150 labelled cells each; 5 novel types; 40 genes; 6 shared nuisance programmes",
      "episodes": "5-way, 30 query cells per type, 40 episodes per shot count",
      "chance_accuracy": 0.2,
      "shots": [
        1,
        3,
        5,
        10,
        20
      ],
      "novel_type_accuracy_euclidean": [
        0.314,
        0.424,
        0.493,
        0.567,
        0.654
      ],
      "novel_type_accuracy_base_type_whitening": [
        0.516,
        0.721,
        0.819,
        0.876,
        0.924
      ],
      "without_nuisance_programmes": {
        "euclidean": [
          0.582,
          0.786,
          0.87,
          0.923,
          0.952
        ],
        "base_type_whitening": [
          0.575,
          0.784,
          0.867,
          0.919,
          0.948
        ]
      }
    }

</details>

## Reading the result

When shared nuisance programmes are present, one-shot accuracy rises from 0.314 to 0.516 with base-type whitening. The advantage largely disappears in the simulation without nuisance variation.

## Use it in your own project

Fit `fit_metric(X_base, y_base)` and apply `embed(X, metric)` to support and query matrices with shared columns. Use `prototypes(Z, y, classes)` and `proto_proba` for distance-based assignment. scikit-learn provides covariance estimators and nearest-centroid classification.

## Limits

Support examples must cover the diversity of their class. Whitening can weaken genuine distinctions if the base populations' within-type variation is informative for the new types.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
