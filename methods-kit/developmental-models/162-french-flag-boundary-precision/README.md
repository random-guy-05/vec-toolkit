# Methods Kit 162 — The French flag model and boundary precision under noise

**Area:** Developmental models · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

In the French flag model, cells read the local concentration of a morphogen and adopt blue, white or red fate by comparing it with two thresholds. This item simulates that read-out with two kinds of noise, embryo-to-embryo variation in the source and cell-to-cell noise in the reading, and shows how each sets how sharply a boundary is placed, with closed-form predictions that the simulation reproduces.

**Background:** The French flag model of positional information; Wolpert, Journal of Theoretical Biology, 1969. Precision of read-out of an exponential gradient is discussed in, for example, Gregor, Tank, Wieschaus and Bialek, Cell, 2007 (Bicoid) — this item is a minimal NumPy toy and does not reproduce that analysis.

## Where it helps
Deciding whether a measured boundary sharpness (for example the width of a transition between two gene-expression domains along an axis, in cell diameters) is compatible with a simple threshold reading of a gradient. Separating variation between embryos (where the whole boundary moves) from variation within an embryo (where the boundary is ragged). Planning how steep a gradient must be, or how many cells must average, to place a boundary within a given number of cells. The simulation function is a drop-in starting point for models that add temporal averaging or neighbour communication.

## How it works
- Gradient `c(x) = c0 exp(−x/λ)`. Fates are assigned by `assign_fates(c, [θ1, θ2])` with thresholds in decreasing order.
- Noiseless boundary: `x_b = λ ln(c0/θ)`.
- Because `d ln c/dx = −1/λ`, a log-concentration error of size `s` is a position error of `λ s`.
- Source amplitude noise (`c0` log-normal, sd `s_a`): every cell of an embryo is shifted together, so the boundary moves by `λ ln(c0'/c0)` and its sd is `λ s_a`, whatever the threshold.
- Cell reading noise (log-normal, sd `s_l`, independent per cell): the probability that the cell at `x` takes the inner fate is `Φ((x_b − x)/(λ s_l))`, a ragged zone of width `λ s_l`.
- If the boundary is estimated by counting the cells of the inner fate, stray cells on both sides cancel. The count has variance `Σ p_i(1 − p_i)` in cell units, about `λ s_l/(√π dx)`, so the boundary sd is about `sqrt(dx λ s_l/√π)`. That is smaller than `λ s_l` whenever the ragged zone spans several cells.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/162-french-flag-boundary-precision/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "162-french-flag-boundary-precision",
      "seed": 7,
      "thresholds": [
        0.5,
        0.15
      ],
      "cell_size_over_L": 0.02,
      "noiseless_flag_lambda_0.3": {
        "cells_blue_white_red": [
          10,
          18,
          72
        ],
        "boundary_1_exact_over_L": 0.2079,
        "boundary_2_exact_over_L": 0.5691
      },
      "amplitude_noise_sd_0.2": {
        "lambda=0.1": {
          "boundary_sd_over_L": 0.0199,
          "theory_lambda_sd_amp": 0.02,
          "boundary_sd_in_cells": 0.99
        },
        "lambda=0.2": {
          "boundary_sd_over_L": 0.0394,
          "theory_lambda_sd_amp": 0.04,
          "boundary_sd_in_cells": 1.97
        },
        "lambda=0.4": {
          "boundary_sd_over_L": 0.0816,
          "theory_lambda_sd_amp": 0.08,
          "boundary_sd_in_cells": 4.08
        }
      },
      "cell_reading_noise_sd_0.2_lambda_0.2": {
        "ragged_zone_sd_over_L": 0.04,
        "fraction_inner_fate_at_distance_from_boundary": {
          "boundary-1_sd": {
            "simulated": 0.893,
            "closed_form": 0.888
          },
          "boundary+0_sd": {
            "simulated": 0.593,
            "closed_form": 0.585
          },
          "boundary+1_sd": {
            "simulated": 0.209,
            "closed_form": 0.216
          }
        },
        "boundary_estimate_mean_over_L": 0.1389,
        "boundary_exact_over_L": 0.1386,
        "boundary_estimate_sd_over_L": 0.0209,
        "boundary_estimate_sd_predicted_over_L": 0.0212
      }
    }

</details>

## Reading the result
With λ = 0.3 of the tissue length and thresholds 0.5 and 0.15 the noiseless flag has 10, 18 and 72 cells of the three fates; the exact boundaries sit at 0.2079 and 0.5691 of the length. With 20% source noise, the boundary sd is 0.0199, 0.0394 and 0.0816 of the length for λ = 0.1, 0.2, 0.4, essentially λ times 0.2 (0.02, 0.04, 0.08), which is 1, 2 and 4 cells at a cell size of 0.02. A steeper gradient places the boundary more precisely. With 20% cell reading noise and λ = 0.2 the ragged zone has sd 0.04, and the fraction of embryos in which a cell takes the inner fate follows the normal-CDF closed form (0.893 vs 0.888 at one sd inside the boundary, 0.209 vs 0.216 one sd outside). Counting cells gives a boundary estimate with sd 0.0209, close to the predicted 0.0212 and half the 0.04 ragged-zone sd.

## Use it in your own project
- `simulate_embryos(rng, n_embryos, n_cells, dx, lam, thresholds, c0, sd_amp, sd_local)` returns an `(n_embryos, n_cells)` array of fate indices; replace `concentration` by a measured or simulated profile.
- `boundary_estimates(fates, dx)` and `ragged_profile(fates, dx)` are the two summaries to compare with your own sharpness measurements.
- To model read-out in intensity units with Poisson counting noise, change the multiplicative noise in `simulate_embryos`.
- For tissue-scale simulations with growth or cell movement, move to a general agent-based framework.

## Limits
Toy model: a static exponential gradient, fates fixed by one reading with thresholds that are the same in every cell, noise that is log-normal and independent between cells, and no temporal averaging, cell-cell communication or cell sorting, all of which sharpen real boundaries. The numbers show how noise propagates, not what real embryos do.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
