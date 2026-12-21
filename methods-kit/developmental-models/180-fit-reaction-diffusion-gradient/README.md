# Methods Kit 180 — Fitting a reaction–diffusion model's parameters to a measured gradient

**Area:** Developmental models · **Kind:** build · **Runtime:** < 1 s · **Dependencies:** NumPy

Estimate the decay length of a steady one-dimensional diffusion–degradation gradient with a constant measurement background. With an independent diffusion estimate, the fitted length determines the corresponding decay rate.

**Background** Steady morphogen gradient framework as discussed in Wartlick, Kicheva & González-Gaitán, Cold Spring Harbor Perspectives in Biology (2009).

## Where it helps

Fit fluorescence profiles along an aligned tissue axis to compare gradient length across conditions. Subtracting an arbitrary baseline before taking logs can bias the slope, so this fit estimates the background jointly.

## How it works

For steady diffusion D and degradation k far from a distant boundary, the length is L = √(D/k), giving A exp(−x/L)+B. At any candidate L, weighted least squares solves for A and B. The outer search profiles weighted error on a log-length grid and refines near its best bin.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/180-fit-reaction-diffusion-gradient/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "planted_length": 2.5,
      "fit": {
        "length": 2.43921,
        "amplitude": 1.80029,
        "background": 0.24346,
        "weighted_residual_sum_squares": 0.039
      },
      "decay_rate_if_diffusion_known": 0.02353,
      "provided_diffusion": 0.14
    }

</details>

## Reading the result

The synthetic fitted length is near the planted length. The implied decay rate uses the provided diffusion value, illustrating which parameter remains unidentifiable from the shape alone.

## Use it in your own project

Give fit_profile equal-length position and measurement arrays, a physically reasonable interval for L, and optional inverse-variance weights. Coordinates are measured from the smallest sampled position. Bootstrap independent tissues to estimate uncertainty across specimens. SciPy's least_squares can fit richer gradients using bounds and robust losses.

## Limits

A local fit can be weakly identified when the observed span is small relative to the decay length or when background is spatially varying. The exponential shape assumes steady state and no influence from the distant boundary.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
