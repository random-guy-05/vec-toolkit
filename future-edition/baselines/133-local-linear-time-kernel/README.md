# Toolkit 133 — Weighting training stages by time: Nadaraya-Watson vs local-linear

**Area:** baselines · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A natural baseline for an unseen stage is a kernel-weighted average of the training stages, with weights falling off with distance in time. That average (Nadaraya-Watson) is biased whenever the target is not at the weighted centre of the stages, and it cannot extrapolate. A local-linear fit with the same kernel removes that bias. This item gives both as explicit stage weights with their bias formulas and shows the bandwidth trade-off.

## Why it matters for the next edition
Interpolation tasks (a MERFISH stage between two measured ones) and extrapolation tasks (a later scRNA stage) are often attacked by mixing nearby stages. The weights you pick decide the bias: a kernel average at the edge of the training range is pulled back toward the interior, and beyond the range it converges to copy-last. Writing the predictor as stage weights `l_s(t*)` makes this visible and lets you reuse the same weights for type means, compositions or gene-level summaries.

## What the tool does
Stage means `M_s` (per-type mean expression at training stage `t_s`), Gaussian kernel `k_s = exp(-(t_s - t*)^2 / (2 bw^2))`, normalised `p_s = k_s / sum k`.

- **Nadaraya-Watson:** `l_s = p_s`. For a linear drift `mu = a + b t` the bias is exactly `b (sum_s p_s t_s - t*)`.
- **Local-linear:** weighted least squares on `[1, t]`, read at `t*`. Equivalent weights `l_s = p_s (1 + (t* - tbar)(t_s - tbar) / sum_r p_r (t_r - tbar)^2)`, with `tbar = sum p_s t_s`. They satisfy `sum l_s = 1` and `sum l_s t_s = t*`, so the fit is exact for any linear drift, any target and any bandwidth. For `mu = a + b t + c t^2` the bias is exactly `c sum_s l_s (t_s - t*)^2`.
- **Variance:** with independent stage-mean noise of variance `sigma^2`, prediction variance is `sigma^2 sum_s l_s^2`. In extrapolation, local-linear weights go negative and `sum l_s^2` grows quickly as the bandwidth shrinks.

The run uses six training stages (0–5), 60 cells per stage (so stage means are noisy), targets 2.5 (centre), 4.6 (near the edge) and 7.0 (two stages beyond), on a linear world and a curved world (`curvature=0.04`). Error is a composition-weighted type-mean RMSE (illustrative, not a challenge metric).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/133-local-linear-time-kernel/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "133-local-linear-time-kernel",
      "seed": 7,
      "training_stages": [
        0,
        1,
        2,
        3,
        4,
        5
      ],
      "scenarios": {
        "linear_drift": {
          "t*=2.5": {
            "bw=0.5": {
              "nw_rmse": 0.1428,
              "ll_rmse": 0.1428,
              "nw_bias_closed_form": 0.0,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 0.482,
              "ll_min_weight": 0.0
            },
            "bw=1.0": {
              "nw_rmse": 0.1174,
              "ll_rmse": 0.1174,
              "nw_bias_closed_form": 0.0,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 0.283,
              "ll_min_weight": 0.018
            },
            "bw=2.0": {
              "nw_rmse": 0.1039,
              "ll_rmse": 0.1039,
              "nw_bias_closed_form": 0.0,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 0.181,
              "ll_min_weight": 0.105
            },
            "bw=4.0": {
              "nw_rmse": 0.11,
              "ll_rmse": 0.11,
              "nw_bias_closed_form": 0.0,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 0.168,
              "ll_min_weight": 0.15
            },
            "global": {
              "nw_rmse": 0.1139,
              "ll_rmse": 0.1139,
              "nw_bias_closed_form": 0.0,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 0.167,
              "ll_min_weight": 0.167
            },
            "best_ll_bandwidth": "bw=2.0"
          },
          "t*=4.6": {
            "bw=0.5": {
              "nw_rmse": 0.1742,
              "ll_rmse": 0.1761,
              "nw_bias_closed_form": 0.002,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 0.518,
              "ll_min_weight": 0.0
            },
            "bw=1.0": {
              "nw_rmse": 0.1571,
              "ll_rmse": 0.1802,
              "nw_bias_closed_form": 0.0701,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 0.51,
              "ll_min_weight": -0.005
            },
            "bw=2.0": {
              "nw_rmse": 0.2448,
              "ll_rmse": 0.1641,
              "nw_bias_closed_form": 0.2255,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 0.456,
              "ll_min_weight": -0.034
            },
            "bw=4.0": {
              "nw_rmse": 0.3802,
              "ll_rmse": 0.1528,
              "nw_bias_closed_form": 0.378,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 0.423,
              "ll_min_weight": -0.093
            },
            "global": {
              "nw_rmse": 0.4526,
              "ll_rmse": 0.1495,
              "nw_bias_closed_form": 0.4547,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 0.419,
              "ll_min_weight": -0.133
            },
            "best_ll_bandwidth": "global"
          },
          "t*=7.0": {
            "bw=0.5": {
              "nw_rmse": 0.434,
              "ll_rmse": 0.4301,
              "nw_bias_closed_form": 0.4307,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 13.0,
              "ll_min_weight": -2.0
            },
            "bw=1.0": {
              "nw_rmse": 0.4497,
              "ll_rmse": 0.4083,
              "nw_bias_closed_form": 0.448,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 11.441,
              "ll_min_weight": -1.766
            },
            "bw=2.0": {
              "nw_rmse": 0.577,
              "ll_rmse": 0.2322,
              "nw_bias_closed_form": 0.5806,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 3.243,
              "ll_min_weight": -0.381
            },
            "bw=4.0": {
              "nw_rmse": 0.8036,
              "ll_rmse": 0.1531,
              "nw_bias_closed_form": 0.8107,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 1.474,
              "ll_min_weight": -0.271
            },
            "global": {
              "nw_rmse": 0.9603,
              "ll_rmse": 0.1441,
              "nw_bias_closed_form": 0.9691,
              "ll_bias_closed_form": 0.0,
              "ll_sum_sq_weights": 1.324,
              "ll_min_weight": -0.476
            },
            "best_ll_bandwidth": "global"
          },
          "copy_last_rmse": {
            "t*=2.5": 0.7072,
            "t*=4.6": 0.2841,
            "t*=7.0": 0.434
          }
        },
        "curved_drift": {
          "t*=2.5": {
            "bw=0.5": {
              "nw_rmse": 0.13,
              "ll_rmse": 0.13,
              "nw_bias_closed_form": 0.011,
              "ll_bias_closed_form": 0.011,
              "ll_sum_sq_weights": 0.482,
              "ll_min_weight": 0.0
            },
            "bw=1.0": {
              "nw_rmse": 0.1163,
              "ll_rmse": 0.1163,
              "nw_bias_closed_form": 0.0378,
              "ll_bias_closed_form": 0.0378,
              "ll_sum_sq_weights": 0.283,
              "ll_min_weight": 0.018
            },
            "bw=2.0": {
              "nw_rmse": 0.155,
              "ll_rmse": 0.155,
              "nw_bias_closed_form": 0.085,
              "ll_bias_closed_form": 0.085,
              "ll_sum_sq_weights": 0.181,
              "ll_min_weight": 0.105
            },
            "bw=4.0": {
              "nw_rmse": 0.1835,
              "ll_rmse": 0.1835,
              "nw_bias_closed_form": 0.1052,
              "ll_bias_closed_form": 0.1052,
              "ll_sum_sq_weights": 0.168,
              "ll_min_weight": 0.15
            },
            "global": {
              "nw_rmse": 0.1951,
              "ll_rmse": 0.1951,
              "nw_bias_closed_form": 0.1126,
              "ll_bias_closed_form": 0.1126,
              "ll_sum_sq_weights": 0.167,
              "ll_min_weight": 0.167
            },
            "best_ll_bandwidth": "bw=1.0"
          },
          "t*=4.6": {
            "bw=0.5": {
              "nw_rmse": 0.2703,
              "ll_rmse": 0.2731,
              "nw_bias_closed_form": 0.0066,
              "ll_bias_closed_form": 0.0097,
              "ll_sum_sq_weights": 0.518,
              "ll_min_weight": 0.0
            },
            "bw=1.0": {
              "nw_rmse": 0.2514,
              "ll_rmse": 0.2798,
              "nw_bias_closed_form": 0.118,
              "ll_bias_closed_form": 0.0109,
              "ll_sum_sq_weights": 0.51,
              "ll_min_weight": -0.005
            },
            "bw=2.0": {
              "nw_rmse": 0.3975,
              "ll_rmse": 0.252,
              "nw_bias_closed_form": 0.3614,
              "ll_bias_closed_form": 0.0137,
              "ll_sum_sq_weights": 0.456,
              "ll_min_weight": -0.034
            },
            "bw=4.0": {
              "nw_rmse": 0.5896,
              "ll_rmse": 0.2318,
              "nw_bias_closed_form": 0.5747,
              "ll_bias_closed_form": 0.0438,
              "ll_sum_sq_weights": 0.423,
              "ll_min_weight": -0.093
            },
            "global": {
              "nw_rmse": 0.6879,
              "ll_rmse": 0.2255,
              "nw_bias_closed_form": 0.6776,
              "ll_bias_closed_form": 0.058,
              "ll_sum_sq_weights": 0.419,
              "ll_min_weight": -0.133
            },
            "best_ll_bandwidth": "global"
          },
          "t*=7.0": {
            "bw=0.5": {
              "nw_rmse": 1.0968,
              "ll_rmse": 0.7045,
              "nw_bias_closed_form": 1.0653,
              "ll_bias_closed_form": 0.2336,
              "ll_sum_sq_weights": 13.0,
              "ll_min_weight": -2.0
            },
            "bw=1.0": {
              "nw_rmse": 1.126,
              "ll_rmse": 0.6802,
              "nw_bias_closed_form": 1.0993,
              "ll_bias_closed_form": 0.2429,
              "ll_sum_sq_weights": 11.441,
              "ll_min_weight": -1.766
            },
            "bw=2.0": {
              "nw_rmse": 1.3458,
              "ll_rmse": 0.5558,
              "nw_bias_closed_form": 1.3398,
              "ll_bias_closed_form": 0.3847,
              "ll_sum_sq_weights": 3.243,
              "ll_min_weight": -0.381
            },
            "bw=4.0": {
              "nw_rmse": 1.6848,
              "ll_rmse": 0.6293,
              "nw_bias_closed_form": 1.6885,
              "ll_bias_closed_form": 0.5825,
              "ll_sum_sq_weights": 1.474,
              "ll_min_weight": -0.271
            },
            "global": {
              "nw_rmse": 1.9003,
              "ll_rmse": 0.6926,
              "nw_bias_closed_form": 1.905,
              "ll_bias_closed_form": 0.6748,
              "ll_sum_sq_weights": 1.324,
              "ll_min_weight": -0.476
            },
            "best_ll_bandwidth": "bw=2.0"
          },
          "copy_last_rmse": {
            "t*=2.5": 1.128,
            "t*=4.6": 0.4527,
            "t*=7.0": 1.0968
          }
        }
      }
    }

## Reading the result
- At the symmetric centre (t*=2.5) the two estimators coincide; the best bandwidth there is set by noise vs curvature.
- Near the edge (t*=4.6) Nadaraya-Watson's bias grows with bandwidth, as the closed form predicts; local-linear stays unbiased on the linear world.
- In extrapolation (t*=7.0) Nadaraya-Watson with a narrow kernel is copy-last, and with a wide kernel it is worse than copy-last. Local-linear has zero bias on the linear world; its error there is all variance, which is largest for narrow kernels (`ll_sum_sq_weights` up to about 13, weights down to -2).
- On the curved world local-linear extrapolation has a bias that grows with bandwidth (`ll_bias_closed_form`), while its variance shrinks; `best_ll_bandwidth` is where the two balance. The measured errors sit near the closed-form bias plus the noise term.

## Use it on your own predictions
    from tool import nw_weights, ll_weights, smooth
    l = ll_weights(stage_times, t_target, bw)    # (S,) weights
    pred = smooth(stage_means, l)                # stage_means: (S, ...) any per-stage array
`l` can also weight a cell-level mixture only when all weights are non-negative; negative local-linear weights apply to summaries (means, logits), not to cell sampling.

## Limits
- Bandwidth is not chosen automatically here; picking it on held-out stages is a validation question (see the validation area).
- Local-linear extrapolation far beyond the data with a narrow kernel is ill-conditioned: one stage carries almost all the weight and the line is defined by tiny weights.
- A Gaussian kernel and a linear local model only; local-quadratic would remove the curvature bias and add more variance.
- The bias formulas need the true drift parameters, so on real data they explain behaviour rather than correct it.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
