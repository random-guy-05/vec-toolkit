# Toolkit 125 — Within-stage pseudotime and the "leading-edge cells" extrapolation

**Area:** baselines · **Kind:** teach · **Runtime:** ~0.2 s · **Dependencies:** NumPy

Cells collected at one stage are not equally mature, and a pseudotime can order them. A tempting extrapolation then copies the most advanced cells of the last stage as the prediction for the next stage. This item shows, with closed forms, what that does. For Gaussian cell types it is a mean shift along the drift direction in disguise: it moves the mean correctly whether or not the pseudotime measures real maturity, it collapses the spread along the drift, and how far it can reach is limited by how few cells you are willing to keep.

## Why it matters for the next edition
For temporal scRNA extrapolation and for later 3D stages, "use the most mature cells we have" sounds biologically grounded and needs no trend model. On mean-based checks it looks as good as a trend. Distribution metrics computed on cells see the narrowed population. Pseudotime-based selection also cannot be validated by the mean alone: with zero true maturity spread, the selected cells are no more mature, yet the mean still moves by the right amount.

## What the tool does
Cells at nominal stage t have maturity `tau = t + N(0, s_c^2)`; expression `x = mu_k(tau) + noise`, with noise covariance `Sigma_k` and linear drift `mu_k(t) = a_k + b_k t`.

- **Pseudotime:** per type, drift `d_k = mean_k(t) - mean_k(t-1)` and GLS projection `pt = t + d^T S^-1 (x - m) / (d^T S^-1 d)`, with `S` the last stage's within-type covariance. With true parameters, `pt = tau + e` where `Var(e) = 1 / (b^T Sigma^-1 b)`. So `sd_pt^2 = s_c^2 + 1/(b^T Sigma^-1 b)`, and the correlation of pseudotime with maturity is `rho = s_c / sd_pt`.
- **Selection closed forms** (top fraction q, `z_q` the upper normal quantile, `lambda = phi(z_q) / q`):
  - pseudotime gain `E[pt - t | top q] = sd_pt * lambda`
  - true maturity gain `= s_c^2 / sd_pt * lambda`, which is 0 when `s_c = 0`
  - variance ratio `Var(pt | top q) / Var(pt) = 1 + z lambda - lambda^2`
- **Mean shift in disguise:** `Cov(x, pt) = b Var(pt)`, so `E[x | pt] - m = b (pt - t)`. Selecting cells whose mean pseudotime gain is h moves the type mean by exactly `h b`, like `mean_shift` (`x + h d`), but keeps only the selected cells' narrow spread.
- **Predictors for t + h** (h = 0.25, 0.5, 1): `copy_last`, `mean_shift`, `leading_edge` (per type, the largest top set whose mean pseudotime gain is at least h, at least 10 cells, resampled to the type's size), and `oracle_resample`.
- **Metrics:** composition-weighted type-mean RMSE; `drift_spread_ratio`, the variance along the true GLS drift direction relative to the truth (known only because the data are synthetic); and V-statistic energy distance on 800 cells. All are illustrative.

Two scenarios: maturity spread `s_c = 0.4` and `s_c = 0`. Each uses 3000 cells per stage, 30 genes, 4 types, frozen composition, stages 3 and 4.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/125-pseudotime-leading-edge/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "125-pseudotime-leading-edge",
      "seed": 7,
      "setup": "stages 3 and 4, 3000 cells each, 30 genes, 4 types, composition frozen; predict 4 + h",
      "scenarios": [
        {
          "maturity_sd": 0.4,
          "pseudotime_noise_sd_closed_form": 0.2857,
          "spearman_pseudotime_vs_maturity": {
            "empirical": 0.7716,
            "pearson_closed_form": 0.8137
          },
          "selection": [
            {
              "top_fraction": 0.5,
              "pseudotime_gain": {
                "empirical": 0.3808,
                "closed_form": 0.3923
              },
              "true_maturity_gain": {
                "empirical": 0.25,
                "closed_form": 0.2597
              },
              "pseudotime_var_ratio": {
                "empirical": 0.3747,
                "closed_form": 0.3634
              }
            },
            {
              "top_fraction": 0.2,
              "pseudotime_gain": {
                "empirical": 0.674,
                "closed_form": 0.6882
              },
              "true_maturity_gain": {
                "empirical": 0.4439,
                "closed_form": 0.4556
              },
              "pseudotime_var_ratio": {
                "empirical": 0.2255,
                "closed_form": 0.2186
              }
            },
            {
              "top_fraction": 0.05,
              "pseudotime_gain": {
                "empirical": 0.9886,
                "closed_form": 1.0141
              },
              "true_maturity_gain": {
                "empirical": 0.6384,
                "closed_form": 0.6714
              },
              "pseudotime_var_ratio": {
                "empirical": 0.1351,
                "closed_form": 0.1381
              }
            }
          ],
          "extrapolation": [
            {
              "horizon": 0.25,
              "leading_edge_cells_selected_per_type": 513,
              "leading_edge_reached_horizon": true,
              "methods": {
                "oracle_resample": {
                  "type_mean_rmse": 0.0256,
                  "drift_spread_ratio": 1.0342,
                  "energy": 0.0104
                },
                "copy_last": {
                  "type_mean_rmse": 0.0604,
                  "drift_spread_ratio": 1.0023,
                  "energy": 0.02
                },
                "mean_shift": {
                  "type_mean_rmse": 0.0275,
                  "drift_spread_ratio": 1.0023,
                  "energy": 0.0112
                },
                "leading_edge": {
                  "type_mean_rmse": 0.0346,
                  "drift_spread_ratio": 0.558,
                  "energy": 0.0155
                }
              }
            },
            {
              "horizon": 0.5,
              "leading_edge_cells_selected_per_type": 269,
              "leading_edge_reached_horizon": true,
              "methods": {
                "oracle_resample": {
                  "type_mean_rmse": 0.02,
                  "drift_spread_ratio": 0.9668,
                  "energy": 0.0092
                },
                "copy_last": {
                  "type_mean_rmse": 0.1167,
                  "drift_spread_ratio": 0.9957,
                  "energy": 0.046
                },
                "mean_shift": {
                  "type_mean_rmse": 0.0359,
                  "drift_spread_ratio": 0.9957,
                  "energy": 0.0105
                },
                "leading_edge": {
                  "type_mean_rmse": 0.048,
                  "drift_spread_ratio": 0.3383,
                  "energy": 0.0143
                }
              }
            },
            {
              "horizon": 1.0,
              "leading_edge_cells_selected_per_type": 32,
              "leading_edge_reached_horizon": true,
              "methods": {
                "oracle_resample": {
                  "type_mean_rmse": 0.0211,
                  "drift_spread_ratio": 0.9727,
                  "energy": 0.009
                },
                "copy_last": {
                  "type_mean_rmse": 0.2317,
                  "drift_spread_ratio": 0.9728,
                  "energy": 0.1475
                },
                "mean_shift": {
                  "type_mean_rmse": 0.0533,
                  "drift_spread_ratio": 0.9728,
                  "energy": 0.0159
                },
                "leading_edge": {
                  "type_mean_rmse": 0.0843,
                  "drift_spread_ratio": 0.2185,
                  "energy": 0.0411
                }
              }
            }
          ]
        },
        {
          "maturity_sd": 0.0,
          "pseudotime_noise_sd_closed_form": 0.2857,
          "spearman_pseudotime_vs_maturity": {
            "empirical": 0.0242,
            "pearson_closed_form": 0.0
          },
          "selection": [
            {
              "top_fraction": 0.5,
              "pseudotime_gain": {
                "empirical": 0.2286,
                "closed_form": 0.228
              },
              "true_maturity_gain": {
                "empirical": 0.0,
                "closed_form": 0.0
              },
              "pseudotime_var_ratio": {
                "empirical": 0.3609,
                "closed_form": 0.3634
              }
            },
            {
              "top_fraction": 0.2,
              "pseudotime_gain": {
                "empirical": 0.4023,
                "closed_form": 0.4
              },
              "true_maturity_gain": {
                "empirical": 0.0,
                "closed_form": 0.0
              },
              "pseudotime_var_ratio": {
                "empirical": 0.2166,
                "closed_form": 0.2186
              }
            },
            {
              "top_fraction": 0.05,
              "pseudotime_gain": {
                "empirical": 0.5935,
                "closed_form": 0.5894
              },
              "true_maturity_gain": {
                "empirical": 0.0,
                "closed_form": 0.0
              },
              "pseudotime_var_ratio": {
                "empirical": 0.1061,
                "closed_form": 0.1381
              }
            }
          ],
          "extrapolation": [
            {
              "horizon": 0.25,
              "leading_edge_cells_selected_per_type": 343,
              "leading_edge_reached_horizon": true,
              "methods": {
                "oracle_resample": {
                  "type_mean_rmse": 0.0182,
                  "drift_spread_ratio": 0.979,
                  "energy": 0.0096
                },
                "copy_last": {
                  "type_mean_rmse": 0.0622,
                  "drift_spread_ratio": 1.0215,
                  "energy": 0.0233
                },
                "mean_shift": {
                  "type_mean_rmse": 0.0238,
                  "drift_spread_ratio": 1.0215,
                  "energy": 0.0153
                },
                "leading_edge": {
                  "type_mean_rmse": 0.0255,
                  "drift_spread_ratio": 0.3637,
                  "energy": 0.0121
                }
              }
            },
            {
              "horizon": 0.5,
              "leading_edge_cells_selected_per_type": 79,
              "leading_edge_reached_horizon": true,
              "methods": {
                "oracle_resample": {
                  "type_mean_rmse": 0.0178,
                  "drift_spread_ratio": 0.9741,
                  "energy": 0.0103
                },
                "copy_last": {
                  "type_mean_rmse": 0.1187,
                  "drift_spread_ratio": 1.0566,
                  "energy": 0.046
                },
                "mean_shift": {
                  "type_mean_rmse": 0.0297,
                  "drift_spread_ratio": 1.0566,
                  "energy": 0.0093
                },
                "leading_edge": {
                  "type_mean_rmse": 0.0573,
                  "drift_spread_ratio": 0.1866,
                  "energy": 0.0213
                }
              }
            },
            {
              "horizon": 1.0,
              "leading_edge_cells_selected_per_type": 10,
              "leading_edge_reached_horizon": false,
              "methods": {
                "oracle_resample": {
                  "type_mean_rmse": 0.0204,
                  "drift_spread_ratio": 1.0333,
                  "energy": 0.008
                },
                "copy_last": {
                  "type_mean_rmse": 0.2338,
                  "drift_spread_ratio": 1.0688,
                  "energy": 0.1565
                },
                "mean_shift": {
                  "type_mean_rmse": 0.0421,
                  "drift_spread_ratio": 1.0688,
                  "energy": 0.0114
                },
                "leading_edge": {
                  "type_mean_rmse": 0.17,
                  "drift_spread_ratio": 0.0641,
                  "energy": 0.1439
                }
              }
            }
          ]
        }
      ]
    }

## Reading the result
- **The ordering is real when maturity varies.** With `s_c = 0.4`, the Spearman correlation of pseudotime with true maturity is 0.7716 (closed-form Pearson 0.8137). With `s_c = 0` it is 0.0242, which is noise.
- **The closed forms hold.** Top 20%: pseudotime gain 0.674 (closed form 0.6882), true maturity gain 0.4439 (0.4556), variance ratio 0.2255 (0.2186). With `s_c = 0` the top 20% still gain 0.4023 in pseudotime (0.4 closed form) and exactly 0 in maturity. That is selection on noise.
- **The mean moves either way.** At h = 0.25 with `s_c = 0`, `leading_edge` has type-mean RMSE 0.0255, close to `mean_shift` (0.0238) and far below `copy_last` (0.0622), although none of the selected cells is more mature.
- **The spread collapses.** `drift_spread_ratio` for `leading_edge` is 0.558, 0.3383 and 0.2185 at h = 0.25, 0.5 and 1 (`s_c = 0.4`), while `mean_shift` stays near 1. At h = 1, energy distance is 0.0411 for leading edge against 0.0159 for the mean shift.
- **Reach is capped.** Without maturity spread, h = 1 cannot be reached: the 10-cell minimum gives `leading_edge_reached_horizon: false`, type-mean RMSE 0.17 and energy 0.1439, close to copy-last's 0.1565. With `s_c = 0.4` it reaches h = 1 by keeping about 32 cells per type.

## Use it on your own predictions
    from tool import fit_pseudotime, pseudotime, leading_edge, mean_shift
    models = fit_pseudotime(lab_prev, X_prev, lab_last, X_last, K, t_last, dt=stage_gap)
    pt = pseudotime(models, lab_last, X_last)            # per-cell pseudotime on the stage axis
    pred_le, reach = leading_edge(models, lab_last, X_last, h, rng)
    pred_ms = mean_shift(models, lab_last, X_last, h)
Work in a reduced space (for example 20-50 PCs) so that each type has many more cells than dimensions; the GLS step inverts a within-type covariance. If you do use a leading edge, compare its spread along `d_k` with that of the full stage.

## Limits
- Gaussian types and linear drift make the "mean shift in disguise" result exact. With curved trajectories or branching, the most advanced cells can carry real information about where the type is heading that a mean shift misses. This item does not test that.
- Pseudotime is per type and uses the last two stages' means. Types that change identity, or that split, need a lineage-aware ordering.
- In-sample selection: the same cells are used to fit and to select. With few cells per type the projection overfits slightly.
- Composition is frozen here; combine with item 124 for composition trends.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
