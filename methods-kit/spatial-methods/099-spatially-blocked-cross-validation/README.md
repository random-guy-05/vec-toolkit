# Methods Kit 099 — Spatially blocked cross-validation against spatial autocorrelation leakage

**Area:** spatial-methods · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Compare random cell folds with contiguous and buffered spatial folds. A synthetic expression field illustrates how nearby observations change estimates of out-of-region prediction error.

**Background:** Cross-validation for indexed data, Burman, Chow & Nolan, Biometrika 1994. Spatial validation strategies, Roberts et al., Ecography 2017.

## Where it helps

Evaluate whether a model can predict into an unobserved tissue region. Choose held-out slabs or other contiguous regions matching how the model will be used.

## How it works

Assign cells to folds with coordinate slabs or user-defined regions. In buffered folds, discard training positions that are within a specified distance of any test point. Compare the same k-nearest-neighbour predictor under each split.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/099-spatially-blocked-cross-validation/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "099-spatially-blocked-cross-validation",
      "seed": 7,
      "n_folds": 5,
      "random": {
        "rmse": 0.3039,
        "median_nearest_training_distance": 0.0199
      },
      "spatial_block": {
        "rmse": 1.1316,
        "median_nearest_training_distance": 0.0844
      },
      "buffered_spatial_block": {
        "rmse": 1.0852,
        "median_nearest_training_distance": 0.1338
      }
    }

</details>

## Reading the result

Random folds put the median test cell about 0.020 units from training data. Spatial blocking and buffering increase that gap, and both yield much higher prediction error on the planted spatial field.

## Use it in your own project

Use `block_folds(coords, n_folds, axis=0)` for slabs or supply your own (n,) fold labels to `blocked_splits(coords, folds, buffer)`. Train and preprocess inside each fold. For multiple donors, consider specimen-level folds or grouped spatial cross-validation with blockCV.

## Limits

Buffered and unbuffered errors need not be ordered. A split measures a particular combination of separation, held-out regions and training size.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
