# Methods Kit 117 — Interpolating a generative model across a continuous condition

**Area** Generative · **Kind** build · **Dependencies** NumPy

Interpolate the full mean and covariance of a Gaussian model between measured conditions using Gaussian optimal transport. The two endpoints describe distributions of synthetic cell measurements.

**Background** Gelbrich, Mathematische Nachrichten, 1990, derived the Gaussian Wasserstein distance. McCann, Advances in Mathematics, 1997, introduced displacement interpolation.

## Where it helps

Use this for a smooth interpolation between distributions of a small set of continuous traits across developmental time or position.

## How it works

Construct the linear Gaussian transport map A satisfying A C0 A = C1. Move each draw along its straight path by applying B = (1 − t)I + tA, giving covariance B C0 Bᵀ. Means interpolate linearly.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/117-gaussian-interpolation-continuous-condition/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "0": {
        "mean": [
          0.078,
          -0.091
        ],
        "covariance": [
          [
            0.909,
            0.314
          ],
          [
            0.314,
            0.862
          ]
        ]
      },
      "0.5": {
        "mean": [
          1.495,
          0.447
        ],
        "covariance": [
          [
            2.14,
            -0.124
          ],
          [
            -0.124,
            1.405
          ]
        ]
      },
      "1": {
        "mean": [
          2.912,
          0.985
        ],
        "covariance": [
          [
            3.993,
            -0.914
          ],
          [
            -0.914,
            2.209
          ]
        ]
      }
    }

</details>

## Reading the result

The endpoints retain their original covariance. The midpoint follows the transport path, moving the spread instead of mixing independent samples from the two endpoints.

## Use it in your own project

`interpolate(mean0, cov0, mean1, cov1, t)` accepts equal-length vectors, positive-definite covariance matrices and t in [0, 1]. Draw from the returned Gaussian with NumPy or use POT for empirical transport.

## Limits

The Gaussian approximation discards multimodality. Add a justified covariance regularizer when observations are scarce, and validate on measured intermediate conditions.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
