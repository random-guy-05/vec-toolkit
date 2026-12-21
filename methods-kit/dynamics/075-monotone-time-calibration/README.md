# Methods Kit 075 — Mapping pseudotime to developmental time with monotone regression

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example uses the pool-adjacent-violators algorithm to fit a nondecreasing map from pseudotime to measured time. The synthetic case illustrates a nonlinear map and gives a check on held-out observations.

**Background:** Pool-adjacent-violators isotonic regression, Ayer et al., Annals of Mathematical Statistics 1955. This example implements the core ideas in NumPy.

## Where it helps

Assign time units to an ordered axis on one lineage when pseudotime and measured collection times are available.

## How it works

Sort the pseudotime values and combine tied values with weighted means. Merge adjacent blocks while the left mean exceeds the right mean. Use the fitted block means as knot values and linearly interpolate between knots.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/075-monotone-time-calibration/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "flat_neighbour_pairs": 72,
      "holdout_rmse_monotone": 1.097,
      "holdout_rmse_linear": 3.856
    }

</details>

## Reading the result

The monotone fit tracks the curved relationship more closely than the linear fit on the displayed held-out grid. Constant stretches are the pooled blocks.

## Use it in your own project

Pass paired one-dimensional arrays to `fit_monotone(pseudotime, observed_time, weights=None)` and pass the returned knots and values to `predict_time(pseudotime, knots, fitted)`. scikit-learn IsotonicRegression offers a fitted estimator API.

## Limits

The mapping assumes a consistent time order along the relevant branch. Values beyond the measured range are clamped, and validation across specimens and lineages remains important.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
