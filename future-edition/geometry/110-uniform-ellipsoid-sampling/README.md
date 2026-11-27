# Toolkit 110 — Sampling cells uniformly in and on an ellipsoid, and checking against closed forms

**Area:** geometry · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

Synthetic embryos and hearts are often built as ellipsoids, and two sampling shortcuts are both wrong: a radius drawn uniformly on [0, 1] crowds cells at the centre, and a sphere sample scaled by the axes is not uniform on the ellipsoid surface. This item gives the correct samplers, the buggy ones next to them, and closed-form checks that show the difference in a few lines.

## Why it matters for the next edition
Simulated test beds, null models and baseline "uniform fill" predictions for 3D MERFISH tasks are commonly ellipsoids. A silent density error in them changes nearest-neighbour distances and neighbourhood statistics, and those errors can be mistaken for a property of a method being tested. These checks take a second to run and catch the bug before anything is built on top.

## What the tool does
- Volume: the radius on the unit ball must be `U^(1/3)` (`ball_uniform`); `ball_wrong_radius` uses `U`. A linear map by the axes keeps the fill uniform (`ellipsoid_volume_uniform`). Box rejection (`box_rejection`) is also correct but keeps only `pi/6` of its proposals.
- Surface: the area element on the ellipsoid is `a b c * ||A^-1 u|| dOmega`, so `ellipsoid_surface_uniform` accepts a sphere point `u` with probability `a_min * ||A^-1 u||`. `ellipsoid_surface_naive` skips this.
- Checks against closed forms: unit-ball mean pair distance `36/35`, unit-sphere mean pair distance `4/3`, share inside half the radius `1/8`, KS distance of the radius to the CDF `r^3`, spheroid surface areas (prolate and oblate formulas, against a Monte Carlo area estimate), and the exact z-distribution on a spheroid surface (`spheroid_z_cdf`).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/geometry/110-uniform-ellipsoid-sampling/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "110-uniform-ellipsoid-sampling",
      "seed": 7,
      "n_points": 20000,
      "unit_ball_volume": {
        "mean_pair_distance": {
          "uniform": 1.0294,
          "wrong_radius": 0.7397,
          "closed_form_36/35": 1.0286
        },
        "share_within_half_radius": {
          "uniform": 0.1252,
          "wrong_radius": 0.4988,
          "closed_form_1/8": 0.125
        },
        "radius_ks_vs_r_cubed": {
          "uniform": 0.0075,
          "wrong_radius": 0.3871
        }
      },
      "ellipsoid_volume_200_140_110": {
        "share_inside_half_scaled_ellipsoid": 0.1224,
        "closed_form_1/8": 0.125,
        "box_rejection_acceptance": 0.5274,
        "closed_form_pi/6": 0.5236
      },
      "surfaces": {
        "unit_sphere_mean_pair_distance": 1.3335,
        "closed_form_4/3": 1.3333,
        "prolate_60_60_150": {
          "area_mc_over_closed_form": 0.99964,
          "z_ks_vs_exact": {
            "naive_scaled_sphere": 0.042,
            "rejection_uniform": 0.005
          },
          "share_with_abs_z_gt_0.8c": {
            "naive_scaled_sphere": 0.1948,
            "rejection_uniform": 0.1338,
            "exact": 0.1339
          },
          "mean_acceptance": 0.8337
        },
        "oblate_150_150_50": {
          "area_mc_over_closed_form": 1.00021,
          "z_ks_vs_exact": {
            "naive_scaled_sphere": 0.0761,
            "rejection_uniform": 0.0044
          },
          "share_with_abs_z_gt_0.8c": {
            "naive_scaled_sphere": 0.1994,
            "rejection_uniform": 0.3017,
            "exact": 0.302
          },
          "mean_acceptance": 0.6043
        }
      }
    }

## Reading the result
- Unit ball: 12.52% of the correct sample lies within half the radius (closed form 12.5%), against 49.88% for the wrong radius. The mean pair distance is 1.0294 against 36/35 = 1.0286 for the correct sampler and 0.7397 for the wrong one. The KS distance to `r^3` is 0.0075 against 0.3871.
- Solid ellipsoid (200, 140, 110): the share inside the half-scaled ellipsoid is 0.1224 (1/8 = 0.125, within sampling noise for 20000 points), and box rejection accepts 0.5274 of proposals, near `pi/6 = 0.5236`.
- Surface: the unit-sphere mean pair distance is 1.3335 against 4/3. On the prolate spheroid (60, 60, 150) the naive scaled sphere puts 0.1948 of its points at `|z| > 0.8c`, while the exact share is 0.1339 and the rejection sampler gives 0.1338. On the oblate one (150, 150, 50) the error goes the other way: naive 0.1994, exact 0.302, rejection 0.3017. The z-KS distance to the exact CDF is 0.042 and 0.0761 for naive, and 0.005 and 0.0044 for rejection. The Monte Carlo area is within 0.04% of the closed form for both.
- The sign of the naive error depends on the shape: the naive sampler makes `z/c` exactly uniform whatever the axes, so the tip share is always about 0.2: that over-fills the tips of the prolate shape (0.1948 against 0.1339) and under-fills those of the oblate one (0.1994 against 0.302). Mean acceptance is 0.8337 (prolate) and 0.6043 (oblate), so the more elongated the shape, the more proposals are rejected.

## Use it on your own predictions
    from tool import ellipsoid_volume_uniform, ellipsoid_surface_uniform, mean_pair_distance, ks_against_cdf
    X = ellipsoid_volume_uniform(rng, n, (a, b, c))      # (n, 3), uniform in the solid
    S = ellipsoid_surface_uniform(rng, n, (a, b, c))     # (n, 3), uniform on the surface
    mean_pair_distance(X / (a, b, c), rng)               # should be near 36/35 = 1.0286 after rescaling to the unit ball

To audit your own sampler, rescale its output to the unit ball and compare the share within half the radius with 1/8 and the mean pair distance with 36/35.

## Limits
- Covers ellipsoids only. Other shapes (tubes, lobed organs) need their own check.
- The closed-form tests are statistical: with 20000 points the share within half the radius varies by about 0.002 to 0.003, so small bugs hide in the noise.
- The surface sampler is an exact rejection sampler but its cost grows with elongation (acceptance 0.60 on the oblate example).
- The z-distribution check is specific to spheroids (two equal axes).
- Says nothing about how real cells are distributed in tissue.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
