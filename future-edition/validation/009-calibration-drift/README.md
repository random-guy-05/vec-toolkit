# Toolkit 009 — Detecting calibration drift as new anchors arrive

**Area:** Local validation and score prediction · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Calibration lines are fitted on the anchors you have so far. If new anchors come from a different method family that the proxy rates wrongly, pooled error grows slowly and is easy to miss. This item predicts each new anchor from the earlier ones, tracks the standardized residuals with a CUSUM alarm, and compares a pooled refit with a refit that has a family term.

## Why it matters for the next edition
Early anchors are often from one method family, and later ones from another. A proxy that over-rates the new family makes every prediction on that family optimistic by the same amount. Catching this at the first or second new anchor changes which files you submit.

## What the tool does
- `standardized_residuals(x, y, min_fit=5)`: for anchor `t >= min_fit`, fit on anchors before `t` and compute `z = (y_t - yhat) / sqrt(s^2 (1 + h))`, which is roughly standard normal if the relation is stable.
- `cusum(z, k=0.5, h=5, clip=3)`: two-sided CUSUM on `z` clipped to [-3, 3] so one wild point cannot alarm alone. Returns the index of the first alarm, or -1.
- `loo_mae` with and without a family indicator column (`_X(x, fam)`).
- Simulation: 9 family-A anchors, then 7 family-B anchors whose real score is 4 points below what the proxy implies; noise sd 1.0. 200 repetitions for detection rate and for false alarms with no drift.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/009-calibration-drift/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "offset_points": -4.0,
      "noise_sd": 1.0,
      "example": {
        "z": [
          -1.119,
          -0.9211,
          -1.7042,
          -1.0853,
          -6.3464,
          -1.241,
          -2.1185,
          -1.8781,
          -1.6071,
          -0.7346,
          -1.1092
        ],
        "first_family_b_index_in_z": 4,
        "alarm_index_in_z": 4,
        "loo_mae_pooled": 2.3455,
        "loo_mae_family_term": 0.7268
      },
      "detection_rate": 0.98,
      "mean_delay_anchors": 2.301,
      "false_alarm_rate_no_drift": 0.04
    }

## Reading the result
- In the example, the first family-B anchor is at index 4 of `z` and the alarm fires there (`alarm_index_in_z` 4). The z for that anchor is -6.35, well outside normal.
- Part of that alarm comes from earlier same-signed residuals: the four family-A residuals are already -1.1, -0.9, -1.7 and -1.1. In this seed the CUSUM was close to its threshold before the drift. That is chance, but it shows why the alarm count alone should not be read as "drift began here".
- Over 200 simulated streams, the alarm fires at or after the first family-B anchor in 98% of cases, on average 2.3 anchors later. In streams with no drift, 4% raised an alarm.
- Pooled LOO MAE is 2.35. With a family term it is 0.73, so once the families are known, a single indicator column removes most of the error.

## Use it on your own predictions
    from tool import standardized_residuals, cusum, loo_mae, _X
    z = standardized_residuals(x_in_arrival_order, y_in_arrival_order, min_fit=5)
    first_alarm = cusum(z)                      # index into z (anchor min_fit + index); -1 = no alarm
    loo_mae(_X(x, fam), y)                      # fam: 0/1 family indicator, one column
Arrival order matters: pass anchors in the order the board scores came back.

## Limits
- The CUSUM constants (k = 0.5, h = 5, clip = 3) were chosen for this setup. Their false alarm rate holds only for the demo noise and 5 initial anchors.
- A family indicator needs enough anchors of each family; with 1 or 2 in the new family it cannot be fitted reliably.
- The drift simulated is a constant offset. Slope changes and gradual drift are detected differently.
- The detection rate counts only alarms at or after the first family-B anchor. An alarm earlier in a drifting stream is not counted as a detection.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
