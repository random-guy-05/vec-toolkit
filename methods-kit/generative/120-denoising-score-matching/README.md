# Methods Kit 120 — Denoising score matching on a toy density

**Area** Generative · **Kind** build · **Dependencies** NumPy

Learn the gradient of a smoothed, synthetic point density by predicting Gaussian noise. The density has a known analytic gradient, which lets you check the model before sampling.

**Background** Vincent, Neural Computation, 2011, connected denoising and score matching. Song & Ermon, NeurIPS, 2019, used noise-conditional scores and annealed Langevin dynamics.

## Where it helps

Use this as an inspectable example of fitting a continuous distribution for low-dimensional measurements or compressed cell-state features.

## How it works

Add Gaussian noise of known scale, train a network to predict the negative noise, then divide by the noise standard deviation to estimate the score. Annealed Langevin updates use that score across a decreasing noise schedule.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/120-denoising-score-matching/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "120-denoising-score-matching",
      "seed": 7,
      "noise_levels": [
        3.0,
        1.903,
        1.208,
        0.766,
        0.486,
        0.309,
        0.196,
        0.124,
        0.079,
        0.05
      ],
      "dsm_loss_first100_last100": [
        1.469,
        1.165
      ],
      "relative_score_error_vs_exact_noised_score": {
        "sigma_3": 0.0039,
        "sigma_0.486": 0.0102,
        "sigma_0.124": 0.0223,
        "sigma_0.05": 0.1258
      },
      "energy_distance_to_held_out": {
        "annealed_langevin_learned_score": 0.0102,
        "annealed_langevin_exact_score": 0.0047,
        "single_gaussian": 0.1783,
        "fresh_real_cells_floor": 0.0065
      },
      "mode_fractions": {
        "true": [
          0.6,
          0.3,
          0.1
        ],
        "annealed_learned_score": [
          0.595,
          0.321,
          0.084
        ],
        "langevin_smallest_sigma_only_exact_score": [
          0.355,
          0.255,
          0.39
        ]
      }
    }

</details>

## Reading the result

Compare relative score errors at several noise scales and the sampled mode fractions. A good mean or plausible point cloud can coexist with a poorly recovered rare mode.

## Use it in your own project

`train_dsm(x, rng, sigmas)` trains on a (rows, features) array. Pass a callable built from `score(params, x, sigma)` to `annealed_langevin`. Use PyTorch or JAX for larger networks.

## Limits

The example uses a small two-dimensional mixture. Sampling quality depends on noise schedule, network capacity and number of steps. Continuous Gaussian corruption is unsuitable for treating raw counts as discrete draws.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
