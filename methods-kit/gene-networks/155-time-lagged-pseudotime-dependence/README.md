# Methods Kit 155 — Time-lagged dependence along pseudotime for edge direction

**Area** Gene networks · **Kind** build · **Dependencies** NumPy

Compare directional lagged prediction after conditioning on the past of the response itself. Ordered synthetic profiles show the difference between direction-sensitive prediction and simultaneous correlation.

**Background** Granger, Econometrica, 1969, formalized a directional test based on gains in prediction from historical observations.

## Where it helps

Use this as an exploratory check among equally spaced pseudotime-bin summaries along one branch or among regularly sampled measurements.

## How it works

Fit a regression predicting each response from its preceding value. Add the preceding predictor value and calculate the fractional reduction in residual sum of squares. Repeat in the opposite direction.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/155-time-lagged-pseudotime-dependence/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "driver_to_response": 0.8381,
      "response_to_driver": 0.0001,
      "same_bin_correlation": -0.0065
    }

</details>

## Reading the result

The synthetic driver improves prediction of the lagged response. The reverse gain is small even though the series interact across adjacent bins.

## Use it in your own project

`lag_gain(driver, response, lag=1)` takes equal-length ordered one-dimensional arrays. For stationary time series with more lags use statsmodels VAR and reserve held-out time blocks for validation.

## Limits

A pseudotime order is an estimate, and a shared lagged cause can produce the same pattern. The demo computes a descriptive in-sample gain. Treat it as a hypothesis for follow-up.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
