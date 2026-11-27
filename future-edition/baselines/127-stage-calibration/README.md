# Toolkit 127 — Calibrating the effective stage of specimens with noisy stage labels

**Area:** baselines · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Embryos collected at the same nominal day are not at the same developmental stage. Temporal baselines that use the nominal labels as exact times blur specimens together and pick the wrong "latest" specimen. This item places every specimen on a fitted expression trajectory, maps the placement back onto the label scale, and shows what that does and does not fix.

## Why it matters for the next edition
Temporal scRNA tasks and 3D MERFISH stage tasks are trained on specimens labelled by collection day. If two specimens labelled with the same day differ by a quarter of a day, a copy-latest-specimen baseline or a nearest-stage interpolation can be built from the wrong specimen. Ranking specimens by calibrated stage is a cheap preprocessing step for any temporal baseline.

## What the tool does
Each specimen i gives a profile `m_i` (its per-type mean expression, flattened to K*G values). True stage is `t_i = label_i + e_i`, `e_i ~ N(0, s^2)` (label noise of the Berkson type).

1. Fit a per-coordinate line `m_ij ~ A_j + B_j t` using the current times (start: labels).
2. Project each specimen: `t_hat_i = sum_j B_j (m_ij - A_j) / sum_j B_j^2` (least squares in time; NaN coordinates skipped).
3. Gauge: regress `t_hat = c + d * label` and set `t_cal = (t_hat - c) / d`. Under Berkson noise `E[t_hat | label]` is affine in the label, so this restores the label scale.
4. Repeat steps 1–3 (three iterations; the change after the first is tiny).

Without expression noise, `t_hat` is an exact affine function of true time (the tool checks the residual). Two uses are evaluated against a target at stage 5: extrapolating the fitted trajectory, and copying the most advanced specimen.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/127-stage-calibration/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "127-stage-calibration",
      "seed": 7,
      "n_specimens": 20,
      "label_noise_sd": 0.35,
      "time_rmse_vs_truth": {
        "labels": 0.2886,
        "calibrated": 0.1737,
        "calibrated_after_best_affine_map": 0.0755
      },
      "spearman_vs_truth": {
        "labels": 0.9609,
        "calibrated": 0.9925
      },
      "within_label_group_spearman": {
        "labels": 0.0,
        "calibrated": 0.88
      },
      "iteration_max_change": [
        0.62293,
        0.00529,
        0.00028
      ],
      "noiseless_affine_residual_max": 3.553e-15,
      "target": {
        "t_target": 5.0,
        "trajectory_extrap_rmse": {
          "fit_on_labels": 0.0694,
          "fit_on_calibrated": 0.0707
        },
        "copy_latest_specimen": {
          "by_label": {
            "true_t_of_pick": 3.53,
            "rmse": 0.3213
          },
          "by_calibrated": {
            "true_t_of_pick": 3.84,
            "rmse": 0.2581
          },
          "true_t_of_most_advanced": 3.84
        }
      }
    }

## Reading the result
- Calibrated times track true times better than labels (lower RMSE, higher Spearman), and they order specimens inside a label group, where labels give only ties.
- `calibrated_after_best_affine_map` is smaller than `calibrated`: the placement (relative order and spacing) is precise, and most of the remaining error is the absolute gauge, which can only be as good as the noisy labels allow.
- That is why `trajectory_extrap_rmse` is about the same with labels and calibrated times: the time axis of the extrapolation is still anchored by the labels. Calibration does not buy a better absolute-time extrapolation.
- It does help selection: `copy_latest_specimen.by_calibrated` picks the truly most advanced specimen and is closer to the target than the label-based pick (which takes an arbitrary member of the highest label group).

## Use it on your own predictions
    from tool import calibrate, specimen_profile
    M = np.stack([specimen_profile(labels_i, X_i, K) for (labels_i, X_i) in specimens])  # S x (K*G)
    t_cal, history = calibrate(M, stage_labels)      # stage_labels: float array (S,)
Use `t_cal` to rank specimens, choose the nearest specimen to a target stage, or weight specimens in an interpolation. Keep the labels for the absolute time axis.

## Limits
- Assumes a linear trajectory in the profile space over the labelled range; strong curvature biases the projection near the ends.
- Assumes Berkson-type label noise. If labels are noisy measurements of true time (classical errors), the gauge regression would need the opposite direction and a reliability correction.
- Real specimens also differ in batch and dissection; those shifts project onto the trajectory and masquerade as stage differences unless removed first.
- Metrics are illustrative (composition-weighted type-mean RMSE), not the challenge's metrics.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
