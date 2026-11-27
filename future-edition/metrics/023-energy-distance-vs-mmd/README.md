# Toolkit 023 — Energy distance versus Gaussian MMD: scale, bandwidth and saturation

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Energy distance and Gaussian MMD are both distribution distances, but they respond differently to how far off a prediction is. This item shows that energy distance is an MMD^2 with a distance-based kernel, has no bandwidth, scales linearly with the data, and keeps growing for far-off predictions, while a fixed-bandwidth Gaussian MMD saturates.

This is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definition.

## Why it matters for the next edition
If a metric saturates, a very wrong prediction and a moderately wrong one can score nearly the same, and a score on the 50-to-100 skill scale may bunch at the floor. If it does not saturate, a few far-off predictions dominate an average. Knowing which behaviour a candidate metric has matters when choosing how to normalise scores and how to read gaps between submissions.

## What the tool does
Energy distance: `2 E|X-Y| - E|X-X'| - E|Y-Y'|`. With the kernel `k(a,b) = |a-z0| + |b-z0| - |a-b|` (any anchor `z0`), the V-statistic MMD^2 equals it exactly; the tool checks this. A 10-dimensional Gaussian truth is compared with a prediction shifted along one direction by `s` from 0 to 32, using energy distance and a Gaussian MMD^2 whose sigma is fixed from the truth. It also scales both samples by 2.5 and compares the ratios, and reports the increment between shifts of 16 and 32.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/023-energy-distance-vs-mmd/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "023-energy-distance-vs-mmd",
      "seed": 7,
      "gaussian_sigma_fixed_from_truth": 4.287,
      "shift_curve": [
        {
          "shift": 0.0,
          "energy": 0.04012,
          "gauss_mmd2_fixed_sigma": 0.00414
        },
        {
          "shift": 0.25,
          "energy": 0.04364,
          "gauss_mmd2_fixed_sigma": 0.00459
        },
        {
          "shift": 0.5,
          "energy": 0.07445,
          "gauss_mmd2_fixed_sigma": 0.00872
        },
        {
          "shift": 1.0,
          "energy": 0.21681,
          "gauss_mmd2_fixed_sigma": 0.0278
        },
        {
          "shift": 2.0,
          "energy": 0.80624,
          "gauss_mmd2_fixed_sigma": 0.10617
        },
        {
          "shift": 4.0,
          "energy": 2.96148,
          "gauss_mmd2_fixed_sigma": 0.37825
        },
        {
          "shift": 8.0,
          "energy": 9.31602,
          "gauss_mmd2_fixed_sigma": 0.94303
        },
        {
          "shift": 16.0,
          "energy": 24.28544,
          "gauss_mmd2_fixed_sigma": 1.19779
        },
        {
          "shift": 32.0,
          "energy": 55.73651,
          "gauss_mmd2_fixed_sigma": 1.20017
        }
      ],
      "identity_energy_equals_distance_kernel_mmd2": {
        "energy_V": 0.0744485171,
        "mmd2_V_distance_kernel": 0.0744485171
      },
      "homogeneity": {
        "energy(cX,cY)/energy(X,Y)": 2.5,
        "gauss_fixed_sigma_ratio": 1.0393,
        "c": 2.5
      },
      "far_increment": {
        "energy_32_minus_16": 31.4511,
        "gauss_32_minus_16": 0.00238
      },
      "note": "illustrative reimplementation; check veckit for the official definition"
    }

## Reading the result
- The identity holds: `energy_V` and `mmd2_V_distance_kernel` are both 0.0744485171.
- Scaling both samples by 2.5 multiplies energy distance by exactly 2.5. The fixed-sigma Gaussian MMD changes by a factor of 1.0393 instead, so the Gaussian score depends on the units in which the data is expressed relative to sigma.
- Energy distance keeps growing with the shift: 0.806 at 2, 9.316 at 8, 24.285 at 16, 55.737 at 32. The Gaussian MMD^2 rises to 1.19779 at 16 and 1.20017 at 32. The increment between shifts of 16 and 32 is 31.4511 for energy and 0.00238 for Gaussian.
- At shift 0 the energy value is 0.04012 and the Gaussian value is 0.00414, not zero: these are V-statistics, which are positive for finite samples. The `unbiased` option of `energy_distance` drops this offset.
- In this setup a prediction shifted by 16 and one shifted by 32 look identical under the fixed Gaussian MMD (1.198 vs 1.200) but differ by a factor of 2.3 under energy distance.

## Use it on your own predictions
    from tool import energy_distance, gauss_mmd2_v, pdist
    e = energy_distance(pred, truth, unbiased=True)        # (cells, features) arrays; returns float
    sigma = float(np.median(pdist(truth, truth)[np.triu_indices(len(truth), 1)]))
    g = gauss_mmd2_v(pred, truth, sigma)

`distance_kernel(z0)` returns the kernel for which `mmd2_v(x, y, kernel)` reproduces the energy distance. Choose features first (log-transform, gene subset): the behaviour above is about the metric, and the feature space changes the numbers.

## Limits
- Only a pure mean shift is varied, in isotropic Gaussian data. Other error types change the shapes of the curves.
- Uses full pairwise distance matrices, so it is limited to a few thousand cells.
- "Saturation" depends on the fixed sigma. A bandwidth that grows with the prediction (such as a pooled median) would change the Gaussian curve.
- This does not say which behaviour the official metric has.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
