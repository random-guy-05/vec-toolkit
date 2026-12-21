# Methods Kit 060 — Soft assignments and entropy for annotation uncertainty

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example normalises centroid similarities into model-based class assignments. Entropy flags ambiguous assignments, and reference distance exposes a confidently assigned query far from every centroid.

**Background:** Shannon entropy, Shannon, Bell System Technical Journal 1948. The soft assignments use Gaussian class likelihoods with equal priors. This example implements the core ideas in NumPy.

## Where it helps

Prioritise borderline cells for manual annotation review alongside separate support-distance checks.

## How it works

Use an isotropic Gaussian model with common variance. Apply a stable softmax to negative squared distances divided by twice the variance. Normalise Shannon entropy by the log of the number of classes.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/060-soft-assignment-entropy/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "points": [
        "near A",
        "midpoint",
        "near B",
        "far from both"
      ],
      "memberships": [
        [
          0.9997,
          0.0003
        ],
        [
          0.5192,
          0.4808
        ],
        [
          0.0004,
          0.9996
        ],
        [
          0.0,
          1.0
        ]
      ],
      "normalized_entropy": [
        0.0044,
        0.9989,
        0.0049,
        0.0
      ],
      "nearest_reference_distance": [
        0.021,
        1.982,
        0.076,
        10.078
      ]
    }

</details>

## Reading the result

The midpoint has more entropy than either cluster centre. A distant query can still have low entropy because one of the reference centroids is closer than the other.

## Use it in your own project

Pass (cells, features) and (classes, features) arrays to `soft_assign(features, centres, variance)`, then pass the returned matrix to `entropy(probabilities)`. Statistical classifiers such as scikit-learn GaussianMixture can model richer covariances.

## Limits

Entropy quantifies uncertainty under the fitted model. Class imbalance, extrapolation and model misspecification can lead to confident errors.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
