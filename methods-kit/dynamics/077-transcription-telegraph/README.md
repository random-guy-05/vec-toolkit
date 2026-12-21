# Methods Kit 077 — The telegraph model of bursty transcription

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example draws stationary expression counts for a two-state promoter model. It uses the sample mean and variance to recover switching rates when synthesis and decay are treated as known.

**Background:** Markovian gene-product synthesis, Peccoud & Ycart, Theoretical Population Biology 1995. This example implements the core ideas in NumPy.

## Where it helps

Compare a simple switching model with the variability of an already measured single-gene count distribution.

## How it works

Let on and off switching rates be a and b, with synthesis s and decay d. Draw an active fraction from Beta(a/d, b/d), then draw a Poisson count with mean s/d times that fraction. The stationary mean determines a/(a+b), and the excess variance over the mean determines a+b.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/077-transcription-telegraph/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "counts_mean": 7.249,
      "counts_variance": 32.449,
      "true_switching_rates": [
        1.2,
        3.0
      ],
      "fitted_switching_rates": [
        1.191,
        2.916
      ],
      "fitted_active_synthesis_per_off_switch": 8.575
    }

</details>

## Reading the result

The synthetic count variance exceeds its mean. The fitted switching rates are close to the rates used to produce the sample. The mean active-interval synthesis count is synthesis divided by the fitted off rate.

## Use it in your own project

Use `stationary_sample(k_on, k_off, synthesis, decay, size, rng)` for synthetic checks and `fit_promoter_rates(counts, synthesis, decay)` on a 1D vector of compatible observed counts. The R package txburst supports richer likelihood analysis.

## Limits

Two moments alone cannot identify all four rates. Input counts should represent comparable cells near steady state. Sampling noise and capture heterogeneity can make the moment equations infeasible or bias the fitted values.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
