# Toolkit 140 — A harness that scores simple temporal baselines across scenarios, relative to copy-last

**Area:** baselines · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Whether a temporal baseline is "good" depends on the scenario: a trend that wins on a steady drift loses when nothing changes, and a short horizon hides differences that a long one exposes. This harness runs a fixed set of simple baselines over five synthetic scenarios, scores them against the known truth, and reports skill relative to copy-last-stage. You can register your own baseline and get the same table.

## Why it matters for the next edition
Temporal scRNA extrapolation and interpolated or extrapolated spatial stages are judged on several metric families at once. A new method should be shown to beat the simple baselines in more than one regime, on more than one metric, over more than one replicate. A harness with known truth makes that check cheap before any real data is touched, and makes regime dependence visible.

## What the tool does
Scenarios (training stages 0-4, 500 cells per stage, 3 replicate worlds each):

| scenario | change from default simulator | target |
|---|---|---|
| linear_h1 | none | stage 5 |
| linear_h3 | none | stage 7 |
| curved_h3 | quadratic term, curvature 0.05 | stage 7 |
| comp_shift_h3 | composition slope sd 1.0 | stage 7 |
| static_h3 | no drift in means or composition | stage 7 |

Baselines (all inline, `fn(train, t_target, rng, K) -> (labels, X)`):
- `copy_last`: the last training stage.
- `train_mean`: all training cells pooled.
- `linear_trend`: per type, a least-squares line through stage means and through log fractions, evaluated at the target; cells are made by residual resampling from the last stage.
- `shrunk_trend_0.5`: `last + 0.5 (trend(t*) - last)` for both means and log fractions.
- `oracle_resample` (reference row): a fresh sample from the true target.

Metrics against the truth: composition-weighted type-mean RMSE, composition L1, and energy distance on all cells (illustrative, not challenge metrics). Skill is `1 - mean error / mean error of copy_last` over replicates, so copy-last is 0 by construction and positive means better. The full output (`--full`) adds error means, error sd and the number of replicates where each baseline beat copy-last on each metric.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/140-baseline-harness/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "140-baseline-harness",
      "seed": 7,
      "replicates": 3,
      "skill_definition": "1 - mean error / mean error of copy_last over replicates; wins = replicates where the baseline beat copy_last",
      "best_non_oracle_baseline": {
        "linear_h1": {
          "type_mean_rmse": "linear_trend",
          "comp_l1": "linear_trend",
          "energy": "linear_trend"
        },
        "linear_h3": {
          "type_mean_rmse": "linear_trend",
          "comp_l1": "linear_trend",
          "energy": "linear_trend"
        },
        "curved_h3": {
          "type_mean_rmse": "linear_trend",
          "comp_l1": "linear_trend",
          "energy": "linear_trend"
        },
        "comp_shift_h3": {
          "type_mean_rmse": "linear_trend",
          "comp_l1": "linear_trend",
          "energy": "linear_trend"
        },
        "static_h3": {
          "type_mean_rmse": "train_mean",
          "comp_l1": "train_mean",
          "energy": "train_mean"
        }
      },
      "skill": {
        "linear_h1": {
          "copy_last": {
            "type_mean_rmse": 0.0,
            "comp_l1": 0.0,
            "energy": 0.0
          },
          "train_mean": {
            "type_mean_rmse": -1.872,
            "comp_l1": -1.754,
            "energy": -4.356
          },
          "linear_trend": {
            "type_mean_rmse": 0.634,
            "comp_l1": 0.636,
            "energy": 0.859
          },
          "shrunk_trend_0.5": {
            "type_mean_rmse": 0.46,
            "comp_l1": 0.178,
            "energy": 0.577
          },
          "oracle_resample": {
            "type_mean_rmse": 0.806,
            "comp_l1": 0.857,
            "energy": 0.938
          }
        },
        "linear_h3": {
          "copy_last": {
            "type_mean_rmse": 0.0,
            "comp_l1": 0.0,
            "energy": 0.0
          },
          "train_mean": {
            "type_mean_rmse": -0.605,
            "comp_l1": -0.919,
            "energy": -0.915
          },
          "linear_trend": {
            "type_mean_rmse": 0.877,
            "comp_l1": 0.848,
            "energy": 0.978
          },
          "shrunk_trend_0.5": {
            "type_mean_rmse": 0.498,
            "comp_l1": 0.413,
            "energy": 0.675
          },
          "oracle_resample": {
            "type_mean_rmse": 0.925,
            "comp_l1": 0.934,
            "energy": 0.988
          }
        },
        "curved_h3": {
          "copy_last": {
            "type_mean_rmse": 0.0,
            "comp_l1": 0.0,
            "energy": 0.0
          },
          "train_mean": {
            "type_mean_rmse": -0.332,
            "comp_l1": -0.919,
            "energy": -0.394
          },
          "linear_trend": {
            "type_mean_rmse": 0.357,
            "comp_l1": 0.848,
            "energy": 0.503
          },
          "shrunk_trend_0.5": {
            "type_mean_rmse": 0.198,
            "comp_l1": 0.413,
            "energy": 0.28
          },
          "oracle_resample": {
            "type_mean_rmse": 0.965,
            "comp_l1": 0.934,
            "energy": 0.996
          }
        },
        "comp_shift_h3": {
          "copy_last": {
            "type_mean_rmse": 0.0,
            "comp_l1": 0.0,
            "energy": 0.0
          },
          "train_mean": {
            "type_mean_rmse": -0.543,
            "comp_l1": -5.178,
            "energy": -1.065
          },
          "linear_trend": {
            "type_mean_rmse": 0.839,
            "comp_l1": 0.953,
            "energy": 0.989
          },
          "shrunk_trend_0.5": {
            "type_mean_rmse": 0.499,
            "comp_l1": 0.694,
            "energy": 0.709
          },
          "oracle_resample": {
            "type_mean_rmse": 0.849,
            "comp_l1": 0.938,
            "energy": 0.995
          }
        },
        "static_h3": {
          "copy_last": {
            "type_mean_rmse": 0.0,
            "comp_l1": 0.0,
            "energy": 0.0
          },
          "train_mean": {
            "type_mean_rmse": 0.56,
            "comp_l1": 0.709,
            "energy": 0.571
          },
          "linear_trend": {
            "type_mean_rmse": -1.063,
            "comp_l1": -0.941,
            "energy": -1.593
          },
          "shrunk_trend_0.5": {
            "type_mean_rmse": -0.552,
            "comp_l1": -0.693,
            "energy": -1.115
          },
          "oracle_resample": {
            "type_mean_rmse": -0.104,
            "comp_l1": 0.415,
            "energy": 0.238
          }
        }
      },
      "wins_vs_copy_last_type_mean_rmse": {
        "linear_h1": {
          "copy_last": 0,
          "train_mean": 0,
          "linear_trend": 3,
          "shrunk_trend_0.5": 3,
          "oracle_resample": 3
        },
        "linear_h3": {
          "copy_last": 0,
          "train_mean": 0,
          "linear_trend": 3,
          "shrunk_trend_0.5": 3,
          "oracle_resample": 3
        },
        "curved_h3": {
          "copy_last": 0,
          "train_mean": 0,
          "linear_trend": 3,
          "shrunk_trend_0.5": 3,
          "oracle_resample": 3
        },
        "comp_shift_h3": {
          "copy_last": 0,
          "train_mean": 0,
          "linear_trend": 3,
          "shrunk_trend_0.5": 3,
          "oracle_resample": 3
        },
        "static_h3": {
          "copy_last": 0,
          "train_mean": 3,
          "linear_trend": 0,
          "shrunk_trend_0.5": 0,
          "oracle_resample": 2
        }
      }
    }

## Reading the result
- On a linear drift the trend is the best non-oracle baseline in every metric, and its lead grows with horizon (type-mean skill about 0.63 at h=1, 0.88 at h=3) because copy-last's bias grows with horizon and the trend's does not.
- Curvature cuts the trend's type-mean skill from about 0.88 to about 0.36. It still beats copy-last here because copy-last suffers from the same curvature.
- When nothing changes (`static_h3`), the trend loses to copy-last on every metric (it extrapolates noise) and the pooled train mean wins, beating even the oracle on type means, because it averages five stages of cells.
- The shrunk trend always lands between copy-last and the full trend in these regimes; it is the safer choice only when you are unsure whether a drift is real.
- The pooled train mean is the worst choice whenever the stage changes.

## Use it on your own predictions
    import tool
    def my_baseline(train, t_target, rng, K):
        # train: {stage: (labels (n,), X (n, G))}; return (labels, X) for t_target
        ...
    tool.register_baseline("mine", my_baseline)
    result = tool.run(seed=7)                        # full nested table
    print(tool.summary(result)["skill"])
Pass `scenarios={...}` with `world` keyword arguments for `devsim.make_world` and a `horizon`, to add your own regimes.

## Limits
- The simulator drifts linearly or quadratically in log space with Gaussian cells. Real development has saturating and switching genes, emerging types and batch effects; a baseline that wins here can still lose on real data.
- Three replicates per scenario give a rough spread, not a significance test.
- Skill ratios become unstable when copy-last's error is close to the sampling floor (short horizons, static scenarios); read the error columns in `--full` as well.
- The oracle row is a second sample of the truth, i.e. the sampling-noise floor, not a perfect prediction.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
