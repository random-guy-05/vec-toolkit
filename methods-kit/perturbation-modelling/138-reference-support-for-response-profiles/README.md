# Methods Kit 138 — Flagging predicted perturbation responses that leave the data manifold

**Area** Perturbation modelling · **Kind** build · **Dependencies** NumPy

Compare a candidate response profile with measured reference profiles along the reference subspace and off it. The example distinguishes novel directions from unusual positions in familiar directions.

**Background** Jackson & Mudholkar, Technometrics, 1979, developed residual diagnostics for PCA. This example pairs a reconstruction residual with local neighbour distance.

## Where it helps

Use these distances to inspect modelled or measured animal-cell response vectors in a normalized expression or imaging feature space.

## How it works

Fit a principal subspace on reference responses. Compute Euclidean distance to the nearest reference in that subspace and the size of the perpendicular residual. Inspect both alongside distances from independently collected reference observations.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/138-reference-support-for-response-profiles/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "reference_row": {
        "nearest_in_subspace": 0.0,
        "orthogonal_residual": 0.0
      },
      "far_along_subspace": {
        "nearest_in_subspace": 2.7508,
        "orthogonal_residual": 0.0
      },
      "departing_subspace": {
        "nearest_in_subspace": 0.0,
        "orthogonal_residual": 3.0
      }
    }

</details>

## Reading the result

A row can have an ordinary projected location and a large residual, or a small residual and an unusual projected location. The example prints both diagnostics for known synthetic deviations.

## Use it in your own project

`fit_reference(reference, rank)` takes (rows, features). Pass the result and matching query rows to `distances(model, queries)`. For larger arrays use scikit-learn PCA and NearestNeighbors.

## Limits

The PCA model is linear and sensitive to feature scaling. Treat the distances as diagnostics and validate them using independent references. An unusual profile may reflect genuine biology or an acquisition difference.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
