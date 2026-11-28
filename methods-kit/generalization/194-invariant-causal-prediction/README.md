# Methods Kit 194 — Invariant causal prediction: features whose relation holds across environments

**Area:** generalization · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Look for predictors whose outcome relationship holds across environments. In synthetic environments, a residual-invariance test separates the planted parents from correlated features.

**Background:** Invariant causal prediction, Peters, Bühlmann & Meinshausen, Journal of the Royal Statistical Society B 2016. This minimal example searches small feature sets under a linear residual model.

## Where it helps

Compare candidate predictors across independently collected developmental datasets or environments with known differences. Stable relationships can suggest which features merit follow-up.

## How it works

Fit pooled regressions across subsets of predictors. Compare residual means and variances between each environment and the rest and adjust for the multiple comparisons within a subset. Intersect the feature sets that pass the residual checks.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/194-invariant-causal-prediction/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "194-invariant-causal-prediction",
      "seed": 7,
      "features": [
        "x1",
        "x2",
        "x3_child_of_y",
        "x4_child_of_x1",
        "x5_noise"
      ],
      "true_parents_of_y": [
        "x1",
        "x2"
      ],
      "pooled_regression_coefficients": [
        1.246,
        -0.835,
        0.224,
        0.005,
        0.021
      ],
      "n_subsets_accepted": 4,
      "accepted_subsets": [
        [
          0,
          1
        ],
        [
          0,
          1,
          3
        ],
        [
          0,
          1,
          4
        ],
        [
          0,
          1,
          3,
          4
        ]
      ],
      "icp_estimate": [
        "x1",
        "x2"
      ],
      "repeats": 40,
      "fraction_estimate_inside_true_parents": 1.0,
      "fraction_estimate_equals_true_parents": 0.975,
      "fraction_nonempty_when_environments_are_identical": 0.0
    }

## Reading the result

The method retains both planted parents in the example. Repeating the simulation with identical environments yields an empty estimate, illustrating why meaningful environment variation is needed.

## Use it in your own project

Call `icp(X, y, env, alpha=0.05)` with an (n, d) expression or feature matrix and separate length-n outcomes and environment labels. Limit the number of features or use the R package InvariantCausalPrediction for established variants.

## Limits

Interpretation depends on environments preserving the target mechanism, proper residual tests and assumptions about confounding. A variable can be absent because available environments do not distinguish it, and exhaustive subset search grows exponentially.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
