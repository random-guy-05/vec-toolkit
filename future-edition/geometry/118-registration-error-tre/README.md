# Toolkit 118 — Landmark registration error: why a small residual does not mean a good alignment

**Area:** geometry · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When a predicted 3D organ is aligned to a reference with a few matched landmarks, the number people report is the residual at those landmarks. That residual says little about how well the cells you care about line up. This item implements the first-order formulas for the fiducial registration error (FRE) and the target registration error (TRE) of a rigid fit, checks them by Monte Carlo, and maps TRE over a synthetic organ for a clustered and a spread landmark set.

## Why it matters for the next edition
Heart and embryo tasks in 3D ask for predicted cell positions in a shared frame. Any pipeline that registers a prediction, a specimen or an external reference to the stage reference with landmarks (type centroids, anatomical points, a few matched cells) has this problem. Adding landmarks makes the residual go up while the error at other cells goes down, so the residual is a poor guide for choosing a landmark design. A participant can compute the expected error map for a design before running anything, and see that landmarks bunched on one side leave the far side badly aligned even when the residual looks fine.

## What the tool does
Three errors are easy to mix up: FLE (how wrong each landmark position is), FRE (the residual at the landmarks after the rigid fit) and TRE (the error the fit leaves at other points). For isotropic localisation error with mean square `<FLE^2>` (3D, so `3 sigma^2`) and N landmarks, first-order theory (Fitzpatrick, West and Maurer, 1998) gives

    <FRE^2>    = (1 - 2/N) <FLE^2>
    <TRE^2(r)> = <FLE^2> / N * (1 + (1/3) * sum_k d_k^2 / f_k^2)

where `d_k` is the distance of target `r` from principal axis k of the landmark configuration and `f_k` is the RMS distance of the landmarks from that axis. At the landmark centroid TRE is `sqrt(<FLE^2>/N)`. FRE and TRE are uncorrelated to first order.

- `kabsch(P, Q)`: rigid fit (proper rotation, determinant fixed to +1) by SVD.
- `fiducial_frame(F)`: centroid, principal axes and `f_k^2`.
- `predicted_fre2(n, fle2)` and `predicted_tre2(F, targets, fle2)`: the formulas above.
- `simulate(F, targets, sigma, n_trials, rng)`: Monte Carlo. Landmarks are observed with `N(0, sigma^2)` error per axis and fitted onto the true landmarks; returns FRE^2 per trial and TRE^2 per trial and target.
- `landmark_sets(rng)`: two six-landmark designs on a 300 x 200 x 150 um organ, one clustered on one side and one spread over the six axis ends.

The demo uses `sigma = 5` um per axis (FLE of 8.66 um in 3D), 3000 synthetic cells in an ellipsoid and 200 probe cells for the Monte Carlo (1500 trials per design, 800 per landmark count). It also sweeps the number of landmarks N = 4, 8, 16, 32 on the ellipsoid surface.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/118-registration-error-tre/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "118-registration-error-tre",
      "seed": 7,
      "fle_sd_per_axis_um": 5.0,
      "fle_rms_3d_um": 8.66,
      "n_cells": 3000,
      "designs": {
        "clustered_6": {
          "fre_rms_mc_um": 7.0,
          "fre_rms_predicted_um": 7.071,
          "tre_rms_at_landmark_centroid_predicted_um": 3.536,
          "tre_rms_median_over_cells_predicted_um": 17.29,
          "tre_rms_max_over_cells_predicted_um": 35.5,
          "tre_mc_over_predicted_mean_ratio": 1.0162,
          "tre_mc_vs_predicted_corr_over_probes": 1.0,
          "frac_cells_tre_rms_above_fre_rms": 0.921,
          "corr_fre_vs_tre_at_farthest_probe": 0.003
        },
        "spread_6": {
          "fre_rms_mc_um": 7.057,
          "fre_rms_predicted_um": 7.071,
          "tre_rms_at_landmark_centroid_predicted_um": 3.536,
          "tre_rms_median_over_cells_predicted_um": 4.66,
          "tre_rms_max_over_cells_predicted_um": 5.98,
          "tre_mc_over_predicted_mean_ratio": 1.0222,
          "tre_mc_vs_predicted_corr_over_probes": 0.995,
          "frac_cells_tre_rms_above_fre_rms": 0.0,
          "corr_fre_vs_tre_at_farthest_probe": -0.017
        }
      },
      "n_landmarks_sweep_on_ellipsoid_surface": {
        "4": {
          "fre_rms_mc_um": 6.184,
          "fre_rms_predicted_um": 6.124,
          "tre_rms_mean_over_probes_mc_um": 6.475,
          "tre_rms_mean_over_probes_predicted_um": 6.439
        },
        "8": {
          "fre_rms_mc_um": 7.461,
          "fre_rms_predicted_um": 7.5,
          "tre_rms_mean_over_probes_mc_um": 4.992,
          "tre_rms_mean_over_probes_predicted_um": 4.965
        },
        "16": {
          "fre_rms_mc_um": 8.094,
          "fre_rms_predicted_um": 8.101,
          "tre_rms_mean_over_probes_mc_um": 3.143,
          "tre_rms_mean_over_probes_predicted_um": 3.155
        },
        "32": {
          "fre_rms_mc_um": 8.388,
          "fre_rms_predicted_um": 8.385,
          "tre_rms_mean_over_probes_mc_um": 2.094,
          "tre_rms_mean_over_probes_predicted_um": 2.095
        }
      }
    }

## Reading the result
- **The formulas hold.** For both designs the Monte Carlo FRE matches the prediction (7.0 against 7.071 um for the clustered set, 7.057 against 7.071 um for the spread set). The mean ratio of simulated to predicted TRE^2 over the probe cells is 1.0162 and 1.0222, and the simulated and predicted TRE agree across probe cells with correlation 1.0 and 0.995.
- **Same FRE, very different TRE.** Both six-landmark designs have FRE of about 7 um. At the landmark centroid the predicted TRE is 3.536 um for both. Over the cells, the clustered design has a median TRE of 17.29 um and a maximum of 35.5 um, against 4.66 and 5.98 um for the spread design. For 92.1% of cells the clustered design's TRE exceeds its own FRE; for the spread design that share is 0.0.
- **FRE and TRE do not move together.** At the probe cell with the largest predicted TRE, the correlation between FRE^2 and TRE^2 across trials is 0.003 (clustered) and -0.017 (spread). A lucky low residual in one trial says nothing about the error at that cell.
- **More landmarks raise FRE and lower TRE.** From N = 4 to 32 the Monte Carlo FRE rises from 6.184 to 8.388 um (towards the 8.66 um FLE) while the mean TRE over probes falls from 6.475 to 2.094 um, with the predicted mean TRE within 0.04 um of the simulated value at every N.

## Use it on your own predictions
    from tool import predicted_tre2, predicted_fre2, kabsch
    # F: (N, 3) landmark positions in the reference frame (um); cells: (n, 3) positions to be registered
    fle2 = 3 * sigma_um ** 2                      # your estimate of per-axis localisation sd
    tre_rms = np.sqrt(predicted_tre2(F, cells, fle2))   # (n,) expected TRE per cell
    R, t = kabsch(P_pred_landmarks, Q_ref_landmarks)    # rigid fit: R @ p + t ~ q
Compare `predicted_fre2(len(F), fle2)` with the residual you observe: if the observed FRE is much larger, FLE is larger than you assumed or the transform is not rigid. Use the TRE map to choose where to add landmarks, then check the design with `simulate`.

## Limits
- First-order theory for small FLE relative to the landmark spread. With few landmarks and large FLE the formulas are only approximate.
- Isotropic, independent localisation error and a rigid transform. Anisotropic or correlated landmark error, and similarity or non-rigid transforms, are not covered.
- Landmarks here are exact points with known error; real landmarks (type centroids, anatomical points) also carry bias from sampling and dissection, which TRE cannot see.
- This is not a challenge metric and makes no claim about how any task scores registration.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
