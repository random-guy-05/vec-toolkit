# Toolkit 003 — Calibrate each metric separately, then aggregate

**Area:** Local validation and score prediction · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

The board score is an aggregate of per-metric skill scores. A local proxy aggregate weights the metrics by how strongly each proxy responds, which is not the board's weighting. Calibrating the aggregate in one step then fails for files whose metric profile differs from the anchors'. This item shows the effect and the fix.

## Why it matters for the next edition
Tasks such as the 3D MERFISH ones are scored on several metrics at once. A file that is strong on one metric and weak on another can have the same board aggregate as another file with the opposite profile, but a different proxy aggregate. Per-metric calibration is the cheap way to avoid that.

## What the tool does
- Board aggregate: `y_agg = sum_m w_m y_m` with equal weights. Proxy for metric `m`: `x_m = c_m + s_m y_m + noise`.
- One-step: fit `y_agg ~ a + b * x_agg` where `x_agg = sum w_m x_m` (`loo_aggregate`).
- Per-metric: fit `y_m ~ a_m + b_m x_m` separately, predict each, then aggregate (`loo_per_metric`).
- `effective_proxy_weights(slopes)`: `w_m s_m / sum(w s)`, the share of the proxy aggregate's variation that each metric contributes.
- Simulation: 5 metrics, 10 anchor files, 30 repetitions. Case 1: unequal slopes (0.3 to 1.6). Case 2: all slopes equal to the mean.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/003-per-metric-calibration/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_anchors": 10,
      "metrics": 5,
      "board_weights": "equal",
      "unequal_slopes": {
        "loo_mae_aggregate_calibration": 1.3003,
        "loo_mae_per_metric_calibration": 0.5886,
        "effective_proxy_weights": [
          0.0682,
          0.3636,
          0.1818,
          0.1136,
          0.2727
        ]
      },
      "equal_slopes": {
        "loo_mae_aggregate_calibration": 0.3549,
        "loo_mae_per_metric_calibration": 0.3613,
        "effective_proxy_weights": [
          0.2,
          0.2,
          0.2,
          0.2,
          0.2
        ]
      }
    }

## Reading the result
- Unequal slopes: LOO MAE is 1.30 for aggregate calibration and 0.59 for per-metric calibration, a bit under half the error.
- `effective_proxy_weights` for that case are 0.07, 0.36, 0.18, 0.11, 0.27. The board weights each metric 0.2, so the proxy aggregate under-represents metric 1 by a factor of about 3 and over-represents metric 2 by almost 2.
- Equal slopes: the two methods agree (0.35 and 0.36). Per-metric is not worse here by more than noise, and it fits more parameters (10 against 2).
- The difference in the unequal case comes from the files' per-metric profile spread (`profile_sd` 6); it would vanish if every file had the same profile.

## Use it on your own predictions
    from tool import loo_aggregate, loo_per_metric, effective_proxy_weights
    # Xp, Y: (n_files, n_metrics) arrays of local proxy values and real per-metric scores
    pred_agg, y_agg = loo_aggregate(Xp, Y, weights=None)      # one-step
    pred_pm, y_agg  = loo_per_metric(Xp, Y, weights=board_weights)
    effective_proxy_weights(slopes_of_proxy_vs_real, board_weights)
Use the board's actual per-metric weights if you know them. For prediction on a new file, fit each metric's line on all anchors and combine with the same weights.

## Limits
- Requires per-metric board scores for the anchors, not just the aggregate.
- Per-metric lines use `n - 1` points each in the LOO loop, so with fewer than about 6 anchors the extra parameters cost accuracy.
- Metrics are assumed independent and linear in their proxies.
- Equal board weights are an assumption of the CLI, not a statement about the real board.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
