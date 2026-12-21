# Methods Kit 013 — Location/scale batch correction with empirical-Bayes shrinkage

**Area:** Preprocessing · **Kind:** build · **Runtime:** < 1 s · **Dependencies:** NumPy

Estimate batch-level location and scale shifts and stabilize small-batch estimates by pooling across genes. The synthetic example compares retaining a biological covariate in the correction to leaving it out.

**Background** ComBat parametric empirical Bayes, Johnson, Li & Rabinovic, Biostatistics (2007).

## Where it helps

Adjust normalized expression across multiple technical runs when biological groups have overlap across runs. A small batch can benefit from the distribution of gene-wise adjustments learned over a broad expression panel.

## How it works

The run first fits a common biological design and standardizes each gene. It estimates batch mean shifts γ and variance factors δ², then shrinks effects toward a normal prior and scales toward an inverse-gamma prior. It transforms the observations back to the expression scale and restores the modeled biological covariates.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/013-empirical-bayes-location-scale-batch/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "013-empirical-bayes-location-scale-batch",
      "seed": 7,
      "batch_sizes": [
        30,
        20,
        5
      ],
      "genes": 1000,
      "planted_type_genes": 100,
      "fitted_priors": [
        {
          "gamma_bar": -0.175,
          "tau2": 0.079,
          "a": 12.512,
          "b": 10.403
        },
        {
          "gamma_bar": 0.426,
          "tau2": 0.174,
          "a": 12.337,
          "b": 15.758
        },
        {
          "gamma_bar": -0.653,
          "tau2": 0.376,
          "a": 3.396,
          "b": 1.428
        }
      ],
      "rms_error_vs_batch_free_data_by_batch": {
        "uncorrected": [
          0.341,
          0.629,
          0.868
        ],
        "location_scale_no_shrinkage": [
          0.229,
          0.282,
          0.555
        ],
        "empirical_bayes": [
          0.2,
          0.249,
          0.401
        ]
      },
      "batch_r2_after_removing_type": {
        "uncorrected": 0.172,
        "empirical_bayes": 0.014
      },
      "type_effect_kept_fraction": {
        "uncorrected": 0.744,
        "type_in_model": 1.019,
        "type_left_out": 0.792
      }
    }

</details>

## Reading the result

The empirical-Bayes fit lowers the error relative to the simulated batch-free data compared with no shrinkage. In the smallest group, pooling stabilizes the estimate most. The retained type contrast depends on including the type covariate.

## Use it in your own project

Pass (samples, genes) normalized expression, a batch vector and optionally a sample-by-covariate matrix to combat. Examine biological overlap across batches before fitting. Use a maintained ComBat implementation in Scanpy or sva for production.

## Limits

The parametric priors approximate adjustment distributions across genes. The method assumes a common location/scale relationship and cannot distinguish completely confounded biological and batch effects.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
