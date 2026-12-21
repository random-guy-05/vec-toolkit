# Methods Kit 173 — Hox-like collinearity: sequential activation becoming spatial order

**Area:** Developmental models · **Kind:** teach · **Runtime:** < 1 s · **Dependencies:** NumPy

Place cells along a growing axis while recording which sequentially activated genes were already on when each cell left the growth zone. The model predicts how elongation rate and timing variability affect the spatial code.

**Background** Temporal-to-spatial Hox collinearity is motivated by Iimura & Pourquié, Nature (2006). This model freezes activation state at growth-zone exit.

## Where it helps

Interpret ordered boundaries in embryonic expression profiles when axial extension varies over developmental time. Compare shared timing models before attributing changing boundary spacing to altered gene activation.

## How it works

Gene i turns on at iτ plus optional timing noise. A cell exits at time t and is deposited at X(t), the integral of growth speed. Noiseless boundaries sit at X(iτ), giving spacing vτ under constant speed and normal-CDF expression transitions under Gaussian timing noise.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/173-hox-collinearity-sequential-activation/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "173-hox-collinearity-sequential-activation",
      "seed": 7,
      "genes": 8,
      "tau_h": 2.0,
      "speed_um_per_h": 5.0,
      "cells_per_position": 200,
      "noiseless_constant_speed": {
        "boundaries_um": [
          10.0,
          20.0,
          30.0,
          40.0,
          50.0,
          60.0,
          70.0,
          80.0
        ],
        "predicted_um": [
          10.0,
          20.0,
          30.0,
          40.0,
          50.0,
          60.0,
          70.0,
          80.0
        ],
        "mean_spacing_um": 10.0,
        "predicted_spacing_v_tau": 10.0,
        "identity_never_decreases_posteriorly": true
      },
      "elongation_slows_after_8h": {
        "boundaries_um": [
          10.0,
          20.0,
          30.0,
          40.0,
          45.0,
          50.0,
          55.0,
          60.0
        ],
        "predicted_um": [
          10.0,
          20.0,
          30.0,
          40.0,
          45.0,
          50.0,
          55.0,
          60.0
        ],
        "spacing_um": [
          10.0,
          10.0,
          10.0,
          5.0,
          5.0,
          5.0,
          5.0
        ]
      },
      "timing_noise": {
        "sigma=0.5_h": {
          "boundary_width_v_sigma_um": 2.5,
          "gene4_max_abs_dev_from_normal_cdf": 0.0502,
          "gene4_boundary_um": 39.86,
          "order_inversion_prob_simulated": 0.0022,
          "order_inversion_prob_closed_form": 0.0023,
          "posterior_neighbour_has_lower_identity_fraction": 0.0957
        },
        "sigma=1_h": {
          "boundary_width_v_sigma_um": 5.0,
          "gene4_max_abs_dev_from_normal_cdf": 0.0622,
          "gene4_boundary_um": 40.31,
          "order_inversion_prob_simulated": 0.0796,
          "order_inversion_prob_closed_form": 0.0786,
          "posterior_neighbour_has_lower_identity_fraction": 0.1867
        },
        "sigma=2_h": {
          "boundary_width_v_sigma_um": 10.0,
          "gene4_max_abs_dev_from_normal_cdf": 0.0876,
          "gene4_boundary_um": 39.62,
          "order_inversion_prob_simulated": 0.2391,
          "order_inversion_prob_closed_form": 0.2398,
          "posterior_neighbour_has_lower_identity_fraction": 0.2771
        }
      }
    }

</details>

## Reading the result

The noiseless boundaries agree with X(iτ), and the intervals shorten when elongation slows. Increasing timing variability broadens the predicted transition and increases the frequency of activation-order inversions.

## Use it in your own project

Pass time breaks and piecewise-constant positive speeds into make_speed_schedule. Give its inverse to lay_down_axis along with sampled positions and a common activation interval. boundary_positions returns a missing value for genes whose on-fraction never crosses one half. SciPy's PchipInterpolator can model continuous monotone growth schedules.

## Limits

The growth zone is one dimensional. Individual onset fluctuations are independent, and cell identities stay fixed after growth-zone exit. Measured expression can reflect additional dynamics such as continued transcription or migration.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
