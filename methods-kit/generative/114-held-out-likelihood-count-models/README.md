# Methods Kit 114 — Held-out likelihood for comparing count models

**Area** Generative · **Kind** build · **Dependencies** NumPy

Compare Poisson and negative-binomial mixtures by their log likelihood on cells set aside before fitting. The example reports paired differences for models evaluated on the same synthetic cells.

**Background** Dempster, Laird & Rubin, Journal of the Royal Statistical Society Series B, 1977, for EM. Stone, Journal of the Royal Statistical Society Series B, 1974, for cross-validatory assessment.

## Where it helps

Use this when comparing count distributions or choosing the number of latent cell states. When deployment is to new specimens, split by specimen before fitting.

## How it works

Fit each family and component count on training rows. For each evaluation row, sum over the mixture components in log space. Compare models by the mean log-likelihood per cell and estimate the standard error of the row-wise differences.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/114-held-out-likelihood-count-models/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "114-held-out-likelihood-count-models",
      "seed": 7,
      "train_cells": 600,
      "held_out_cells": 600,
      "genes": 30,
      "planted_groups": 3,
      "true_noise": "negative binomial",
      "mean_loglik_per_cell": {
        "poisson": {
          "K=1": {
            "train": -117.071,
            "held_out": -119.427
          },
          "K=2": {
            "train": -103.277,
            "held_out": -105.98
          },
          "K=3": {
            "train": -94.107,
            "held_out": -96.248
          },
          "K=4": {
            "train": -92.725,
            "held_out": -95.641
          },
          "K=5": {
            "train": -91.543,
            "held_out": -94.86
          },
          "K=6": {
            "train": -90.637,
            "held_out": -93.72
          }
        },
        "nb": {
          "K=1": {
            "train": -80.614,
            "held_out": -81.279
          },
          "K=2": {
            "train": -78.607,
            "held_out": -79.32
          },
          "K=3": {
            "train": -77.036,
            "held_out": -77.702
          },
          "K=4": {
            "train": -76.987,
            "held_out": -77.745
          },
          "K=5": {
            "train": -76.948,
            "held_out": -77.779
          },
          "K=6": {
            "train": -76.903,
            "held_out": -77.777
          }
        }
      },
      "best_K_by_held_out": {
        "poisson": 6,
        "nb": 3
      },
      "best_K_by_train": {
        "poisson": 6,
        "nb": 6
      },
      "paired_held_out_difference": {
        "best_nb_minus_best_poisson": {
          "mean": 16.017,
          "se": 0.423
        },
        "nb_K3_minus_nb_K6": {
          "mean": 0.075,
          "se": 0.017
        }
      }
    }

</details>

## Reading the result

Higher held-out log likelihood means the model places more probability on the observed counts. Examine how family and component count change that quantity, alongside training likelihood.

## Use it in your own project

`compare(Ytr, Yte, Ks, rng)` takes nonnegative integer matrices with the same gene columns and returns mean scores and per-cell likelihoods. Use scikit-learn splitters for grouped validation and a probabilistic count-model library such as Pyro for richer likelihoods.

## Limits

The negative-binomial dispersion uses a moment update. Selecting from this comparison uses up the validation split. Reserve another split for a final performance estimate, and use specimen-level units for uncertainty when cells are clustered.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
