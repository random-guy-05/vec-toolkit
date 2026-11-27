# Toolkit 124 — Extrapolating cell-type composition: raw fractions, log-ratios or multinomial likelihood

**Area:** baselines · **Kind:** build · **Runtime:** ~0.4 s · **Dependencies:** NumPy

Cell-type fractions change over development, and an extrapolated stage needs a composition as well as expression. A straight line through the raw fractions is the obvious baseline. It sums to one but goes negative a few stages out. A line through log-ratios stays on the simplex but needs a pseudocount wherever a type has zero cells, and that pseudocount pulls rare types up. A multinomial-logit trend fitted by maximum likelihood on the counts needs neither. This item compares the three, with closed-form checks.

## Why it matters for the next edition
Composition drives several metric families: population-level distribution metrics, cell-state composition distances, neighbourhood composition in 3D, and every pseudobulk mean (see the Simpson-composition lesson in the main repo). Rare and emerging types are where these baselines differ most, and they are often the biologically interesting part of a later stage. Extrapolation horizons in the challenge can be several training-stage spacings, which is where a raw line breaks.

## What the tool does
Training stages t = 0..4, six types whose true fractions are `softmax(alpha + beta t)`, `n` cells per stage drawn multinomially; targets t = 5, 7, 10 (horizons 1, 3, 6).

- `copy_last`: last-stage fractions.
- `raw_linear_clipped`: per-type least-squares line through fractions. Because each stage's fractions sum to one, the fitted lines sum to one exactly at every t, but individual lines can go below zero. Negatives are clipped and the vector renormalised.
- `logratio_linear_pseudo0.5`: line through `log((n_k + 0.5) / (N + 0.5 K))`, then softmax at the target.
- `multinomial_logit_ml`: maximise `sum_t sum_k n_tk log softmax(a + b t)_k` by Newton's method (one reference type fixed at 0; a 1e-6 ridge keeps it finite when a type is never seen). At the optimum the score equations hold: `sum_t N_t p_k(t) = sum_t n_tk` and `sum_t t N_t p_k(t) = sum_t t n_tk` for every type, so fitted counts match observed counts in total and in time-weighted total. Predictions do not depend on the choice of reference type or on type order.

Error is the L1 distance between predicted and true fractions, averaged over 60 replicate count tables. Two regimes: 400 and 40 cells per stage. A noiseless check uses the exact fractions as counts.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/124-composition-extrap/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "124-composition-extrap",
      "seed": 7,
      "n_types": 6,
      "training_stages": [
        0.0,
        1.0,
        2.0,
        3.0,
        4.0
      ],
      "replicates": 60,
      "true_composition": {
        "4.0": [
          0.1258,
          0.0657,
          0.2643,
          0.0103,
          0.3352,
          0.1987
        ],
        "5.0": [
          0.1028,
          0.0453,
          0.2683,
          0.0048,
          0.3709,
          0.208
        ],
        "7.0": [
          0.0654,
          0.0205,
          0.2633,
          0.001,
          0.4327,
          0.2171
        ],
        "10.0": [
          0.0309,
          0.0058,
          0.2388,
          0.0001,
          0.5083,
          0.216
        ]
      },
      "noiseless_max_l1": {
        "raw_linear_clipped": 0.17,
        "logratio_linear_pseudo0.5": 1.42e-09,
        "multinomial_logit_ml": 3.57e-14
      },
      "scenarios": [
        {
          "cells_per_stage": 400,
          "by_target": [
            {
              "t_target": 5.0,
              "horizon": 1.0,
              "mean_l1": {
                "copy_last": 0.126,
                "raw_linear_clipped": 0.098,
                "logratio_linear_pseudo0.5": 0.0766,
                "multinomial_logit_ml": 0.075
              },
              "raw_linear_share_reps_with_negative": 1.0,
              "raw_linear_sum_max_abs_dev_from_1": 4.4e-16,
              "rarest_type": {
                "true_fraction": 0.0048,
                "mean_predicted": {
                  "copy_last": 0.0097,
                  "raw_linear_clipped": 0.0,
                  "logratio_linear_pseudo0.5": 0.0052,
                  "multinomial_logit_ml": 0.0051
                }
              },
              "best": "multinomial_logit_ml"
            },
            {
              "t_target": 7.0,
              "horizon": 3.0,
              "mean_l1": {
                "copy_last": 0.2528,
                "raw_linear_clipped": 0.1356,
                "logratio_linear_pseudo0.5": 0.1144,
                "multinomial_logit_ml": 0.1121
              },
              "raw_linear_share_reps_with_negative": 1.0,
              "raw_linear_sum_max_abs_dev_from_1": 6.7e-16,
              "rarest_type": {
                "true_fraction": 0.001,
                "mean_predicted": {
                  "copy_last": 0.0097,
                  "raw_linear_clipped": 0.0,
                  "logratio_linear_pseudo0.5": 0.0012,
                  "multinomial_logit_ml": 0.0011
                }
              },
              "best": "multinomial_logit_ml"
            },
            {
              "t_target": 10.0,
              "horizon": 6.0,
              "mean_l1": {
                "copy_last": 0.3874,
                "raw_linear_clipped": 0.1994,
                "logratio_linear_pseudo0.5": 0.1698,
                "multinomial_logit_ml": 0.167
              },
              "raw_linear_share_reps_with_negative": 1.0,
              "raw_linear_sum_max_abs_dev_from_1": 1.1e-15,
              "rarest_type": {
                "true_fraction": 0.0001,
                "mean_predicted": {
                  "copy_last": 0.0097,
                  "raw_linear_clipped": 0.0,
                  "logratio_linear_pseudo0.5": 0.0001,
                  "multinomial_logit_ml": 0.0001
                }
              },
              "best": "multinomial_logit_ml"
            }
          ],
          "share_of_types_with_a_zero_count_stage": 0.006
        },
        {
          "cells_per_stage": 40,
          "by_target": [
            {
              "t_target": 5.0,
              "horizon": 1.0,
              "mean_l1": {
                "copy_last": 0.2669,
                "raw_linear_clipped": 0.2325,
                "logratio_linear_pseudo0.5": 0.23,
                "multinomial_logit_ml": 0.2342
              },
              "raw_linear_share_reps_with_negative": 0.983,
              "raw_linear_sum_max_abs_dev_from_1": 4.4e-16,
              "rarest_type": {
                "true_fraction": 0.0048,
                "mean_predicted": {
                  "copy_last": 0.0104,
                  "raw_linear_clipped": 0.0009,
                  "logratio_linear_pseudo0.5": 0.0104,
                  "multinomial_logit_ml": 0.0063
                }
              },
              "best": "logratio_linear_pseudo0.5"
            },
            {
              "t_target": 7.0,
              "horizon": 3.0,
              "mean_l1": {
                "copy_last": 0.3341,
                "raw_linear_clipped": 0.2785,
                "logratio_linear_pseudo0.5": 0.3211,
                "multinomial_logit_ml": 0.3263
              },
              "raw_linear_share_reps_with_negative": 1.0,
              "raw_linear_sum_max_abs_dev_from_1": 6.7e-16,
              "rarest_type": {
                "true_fraction": 0.001,
                "mean_predicted": {
                  "copy_last": 0.0104,
                  "raw_linear_clipped": 0.0,
                  "logratio_linear_pseudo0.5": 0.0037,
                  "multinomial_logit_ml": 0.0019
                }
              },
              "best": "raw_linear_clipped"
            },
            {
              "t_target": 10.0,
              "horizon": 6.0,
              "mean_l1": {
                "copy_last": 0.4452,
                "raw_linear_clipped": 0.3308,
                "logratio_linear_pseudo0.5": 0.4474,
                "multinomial_logit_ml": 0.4493
              },
              "raw_linear_share_reps_with_negative": 1.0,
              "raw_linear_sum_max_abs_dev_from_1": 1.1e-15,
              "rarest_type": {
                "true_fraction": 0.0001,
                "mean_predicted": {
                  "copy_last": 0.0104,
                  "raw_linear_clipped": 0.0,
                  "logratio_linear_pseudo0.5": 0.0008,
                  "multinomial_logit_ml": 0.0004
                }
              },
              "best": "raw_linear_clipped"
            }
          ],
          "share_of_types_with_a_zero_count_stage": 0.158
        }
      ]
    }

## Reading the result
- `noiseless_max_l1`: with exact fractions the multinomial fit is exact (3.6e-14) and the log-ratio line nearly so (1.4e-9, the residue of the pseudocount). The raw line is off by 0.17 in L1 even without noise, because a softmax trend is not linear.
- With 400 cells per stage, both log-scale models beat the raw line and copy-last at every horizon (L1 0.075, 0.112, 0.167 for the multinomial fit against 0.098, 0.136, 0.199 for the raw line and 0.126, 0.253, 0.387 for copy-last). `raw_linear_share_reps_with_negative` is 1.0: the declining rare type's line crosses zero in every replicate, already at horizon 1.
- With 40 cells per stage, 15.8% of type-by-replicate combinations have at least one stage with zero cells. The pseudocount then pulls the rarest type up: at horizon 1 the log-ratio line predicts 0.0104 for a type whose true fraction is 0.0048, the multinomial fit 0.0063.
- At 40 cells this seed is a hard world. Slope noise dominates: the log models are no better than the clipped raw line in any meaningful way at horizon 1 (0.230 and 0.234 against 0.2325, a tie within replicate noise) and worse at horizons 3 and 6 (0.321 and 0.447 for the log-ratio line, against 0.279 and 0.331), because a clipped line saturates while an extrapolated log-slope compounds its error. Across seeds 1–4 and 7 the multinomial fit beats the pseudocount line in most horizon-by-seed cells (the tests require at least 70%). If you have few cells, shrink the slopes (item 140 has a shrunk trend).

## Use it on your own predictions
    from tool import multinomial_logit, logratio_linear, raw_linear
    # stages: (S,) times; counts: (S, K) integer type counts per training stage (one specimen or pooled)
    p_target = multinomial_logit(stages, counts, t_target)       # (K,), sums to 1
    theta = multinomial_logit_fit(stages, counts)                # (2, K) intercepts and slopes
Draw the target's cell labels from `p_target` and generate expression per type with any expression baseline. With several specimens per stage, add their counts or fit with per-specimen rows (the likelihood treats each row as a multinomial draw).

## Limits
- The true composition here is exactly softmax-linear in time, so the log models are correctly specified. Real compositions saturate, and types appear and disappear. Extrapolating a log-slope for many stages can predict an emerging type taking over.
- Multinomial sampling assumes cells are independent draws. Specimen-to-specimen variation in composition is overdispersed (Dirichlet-multinomial), so the ML fit's implied uncertainty is too small and it over-trusts stages with many cells.
- A type absent at every training stage cannot be predicted by any of these baselines.
- L1 on fractions is illustrative; check which composition distance a given task uses.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
