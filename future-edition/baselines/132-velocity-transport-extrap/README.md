# Toolkit 132 — Velocity-transport extrapolation from OT-matched stage pairs

**Area:** baselines · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When different cell types drift in different directions, copying the last stage or adding one global mean shift both miss the per-type movement. This item estimates a velocity for every last-stage cell from an exact optimal-transport matching of the last two training stages, smooths the velocities over expression-space neighbours, and pushes the last stage forward by the horizon.

## Why it matters for the next edition
Extrapolating a later scRNA stage from earlier stages (and generating cells for an extrapolated MERFISH stage) needs a per-cell direction of change. A global mean shift mixes composition change with expression change and applies one direction to every type. Transport-based velocities are a simple, label-free baseline that respects type-specific drift, and they come with one tuning knob (k) whose trade-off this item measures.

## What the tool does
1. Subsample equal numbers of cells from stages `t-1` and `t`; solve the exact assignment `min_pi sum_i ||x_i - y_pi(i)||^2` (Hungarian, in `devsim.lap`).
2. Displacement of matched pair i: `d_i = y_pi(i) - x_i`; it is attached to the destination cell `y_pi(i)`.
3. Smooth: `v(y) = mean of d over the k nearest last-stage cells to y`.
4. Predict: `y_pred = y + h * v(y)`.

Invariants checked: the matching is a permutation, so `mean_i d_i = mean(Y) - mean(X)` exactly; with `k = n` the method reduces exactly to the global mean shift. In one dimension the OT matching is quantile (sorted) matching, so per-gene quantile shifting is the 1D special case of this baseline.

The simulator here freezes composition and uses `slope_sd=0.4`, so type labels are carried with the cells and the comparison is about expression velocity only. Metrics are illustrative (composition-weighted type-mean RMSE and a V-statistic energy distance), not the challenge's metrics.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/132-velocity-transport-extrap/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "132-velocity-transport-extrap",
      "seed": 7,
      "n_cells_per_stage": 300,
      "k_neighbours": 25,
      "matching_is_permutation": true,
      "mean_displacement_equals_mean_difference": 1.998e-15,
      "same_type_match_fraction": 0.9433,
      "results": {
        "h=1": {
          "copy_last": {
            "type_mean_rmse": 0.3742,
            "energy": 0.622
          },
          "global_mean_shift": {
            "type_mean_rmse": 0.3474,
            "energy": 0.6367
          },
          "velocity_transport": {
            "type_mean_rmse": 0.1815,
            "energy": 0.3931
          }
        },
        "h=2": {
          "copy_last": {
            "type_mean_rmse": 0.7418,
            "energy": 1.4668
          },
          "global_mean_shift": {
            "type_mean_rmse": 0.6847,
            "energy": 1.343
          },
          "velocity_transport": {
            "type_mean_rmse": 0.318,
            "energy": 0.5395
          }
        }
      },
      "k_sweep_h1": {
        "k=3": {
          "type_mean_rmse": 0.188,
          "within_type_var_ratio": 1.7309
        },
        "k=10": {
          "type_mean_rmse": 0.1782,
          "within_type_var_ratio": 1.4081
        },
        "k=25": {
          "type_mean_rmse": 0.1815,
          "within_type_var_ratio": 1.2397
        },
        "k=75": {
          "type_mean_rmse": 0.1855,
          "within_type_var_ratio": 1.0566
        },
        "k=300": {
          "type_mean_rmse": 0.3474,
          "within_type_var_ratio": 1.0
        }
      },
      "constant_velocity_world_h2": {
        "copy_last": 0.8013,
        "global_mean_shift": 0.1536,
        "velocity_transport": 0.2285
      },
      "within_type_var_ratio_pred_over_last": 1.2397
    }

## Reading the result
- `same_type_match_fraction` is high: OT mostly matches cells to the same type without being told the labels.
- With type-specific drift, velocity transport roughly halves the type-mean error of copy-last and of the global shift at h=1 and h=2, and has the lowest energy distance.
- `k_sweep_h1` shows the knob: small k leaves OT matching noise in the velocities and inflates within-type variance (ratio well above 1); large k averages across types; `k = n` is the global shift.
- In `constant_velocity_world_h2`, where every type drifts the same way, the global shift is the correct model and wins; transport still recovers most of the shift but pays for its noisier velocities.

## Use it on your own predictions
    from tool import velocity_transport, ot_match
    X_pred = velocity_transport(X_prev, X_last, h, k=25, dt=1.0)
`X_prev`, `X_last`: equal-size (n, d) arrays in the space you want to move in (e.g. log expression or a PCA of it). `dt` is the stage gap between them and `h` the horizon in the same units. For large n, subsample to a few hundred cells for the matching (the assignment is O(n^3)) and apply the kNN lookup to all cells.

## Limits
- The velocity is a straight-line estimate from one stage pair; curved trajectories make the error grow faster than linearly in h.
- Labels are carried from the last stage, so composition change is not predicted (combine with a composition model such as item 124).
- Exact OT in many noisy dimensions matches some cells across types; matching in a lower-dimensional space reduces this.
- Within-type spread is inflated unless k is large enough; check the variance ratio on your own data.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
