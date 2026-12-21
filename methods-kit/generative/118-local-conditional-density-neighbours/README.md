# Methods Kit 118 — Conditional density by nearest neighbours in condition space

**Area** Generative · **Kind** build · **Dependencies** NumPy

Estimate a local conditional distribution by fitting a Gaussian kernel density estimate to outcomes at nearby conditions. The density and interval capture uncertainty or multiple responses at the same condition.

**Background** Rosenblatt, Annals of Mathematical Statistics, 1956, for kernel density estimation. Hyndman, Bashtannyk & Grunwald, Journal of Computational and Graphical Statistics, 1996, for conditional density displays.

## Where it helps

Use this to inspect a continuous cell trait near a stage, tissue coordinate or small set of standardized covariates.

## How it works

Find k nearest rows in condition space. Use their observed scalar outcomes as equally weighted centres of Gaussian kernels. The conditional density integrates to one, and interval estimates come from draws of the same mixture.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/118-local-conditional-density-neighbours/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "-0.7": {
        "mean": -1.334,
        "central_90_percent": [
          -2.281,
          -0.46
        ]
      },
      "0": {
        "mean": -0.14,
        "central_90_percent": [
          -1.0,
          0.787
        ]
      },
      "0.7": {
        "mean": 1.352,
        "central_90_percent": [
          0.45,
          2.354
        ]
      }
    }

</details>

## Reading the result

The low and high conditions produce visibly different conditional means. The middle-condition interval also reflects the spread of local responses.

## Use it in your own project

`neighbour_outcomes(conditions, y, query, k)` takes (rows, features), (rows,) and (features,) arrays. Pass its output to `density(grid, outcomes, bandwidth)` or `sample(outcomes, bandwidth, n, rng)`. Scale inputs on the training data and use scikit-learn NearestNeighbors for larger arrays.

## Limits

Near a boundary the neighbourhood can be one-sided. The method selects the nearest available rows even outside the training support. Select k and bandwidth on independent data.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
