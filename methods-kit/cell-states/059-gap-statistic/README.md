# Methods Kit 059 — Choosing the cluster count by the gap statistic

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

The gap statistic compares clustering dispersion with dispersion in a reference cloud. This example uses a uniform cloud aligned to the data’s principal axes and implements the one-standard-error rule.

**Background:** Gap statistic, Tibshirani, Walther & Hastie, JRSS B 2001. This example implements the core ideas in NumPy.

## Where it helps

Choose a small range of candidate cluster counts to inspect when your cell embedding has no trusted labels.

## How it works

Compute k-means within-group sum of squares at each k for the data and for uniform reference matrices in the rotated bounding box. Gap is mean log reference dispersion minus log observed dispersion. Pick the first k whose gap reaches the next gap within its reference spread. If no tested k meets that criterion, report the largest observed gap as a fallback.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/059-gap-statistic/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "k": [
        1,
        2,
        3,
        4,
        5
      ],
      "gap": [
        -0.47,
        -0.256,
        3.13,
        2.879,
        2.818
      ],
      "reference_spread": [
        0.126,
        0.096,
        0.097,
        0.092,
        0.091
      ],
      "chosen_k": 3
    }

</details>

## Reading the result

The gap rises through the three planted groups. Once within-group scatter is reached, asking for more clusters brings little additional improvement relative to the reference.

## Use it in your own project

Call `gap_statistic(features, ks, rng, n_reference=16)` on normalised feature rows and consecutive k values. The R package cluster provides clusGap.

## Limits

The uniform reference may be unsuitable for nonconvex manifolds or strong density gradients. Inspect Monte Carlo variation and sensitivity to centring and features.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
