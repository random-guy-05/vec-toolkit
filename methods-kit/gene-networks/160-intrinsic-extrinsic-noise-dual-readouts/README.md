# Methods Kit 160 — Intrinsic versus extrinsic expression noise from dual reporters

**Area** Gene networks · **Kind** teach · **Dependencies** NumPy

Decompose observed variance from paired readouts into shared and readout-specific components. A synthetic example shows how the decomposition behaves when both measurements share a cell-level effect.

**Background** Elowitz, Levine, Siggia & Swain, Science, 2002, introduced the dual-reporter decomposition of expression noise.

## Where it helps

Use this to interpret already collected, matched readout pairs with comparable means and conditionally independent measurement-specific residuals.

## How it works

Scale each channel by its mean. The covariance of the two channels estimates shared variance. Half the variance of their difference estimates average channel-specific variance. Their sum equals the mean of the two channel variances.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/160-intrinsic-extrinsic-noise-dual-readouts/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "low_shared_variation": {
        "readout_specific": 0.00998,
        "shared": 0.00372,
        "total": 0.0137
      },
      "high_shared_variation": {
        "readout_specific": 0.00976,
        "shared": 0.03888,
        "total": 0.04864
      }
    }

</details>

## Reading the result

Increasing shared cell variation increases covariance without increasing the variance of the paired difference. Small-sample covariance can be negative.

## Use it in your own project

`components(a, b)` accepts paired one-dimensional readouts with positive means. Use statsmodels mixed models when there are additional population levels or more observations per cell.

## Limits

Shared measurement artifacts also increase covariance. A scale difference or a correlated readout-specific term can undermine the interpretation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
