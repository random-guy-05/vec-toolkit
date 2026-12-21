# Methods Kit 177 — Counting periodic structures in a 1D expression profile by Fourier analysis

**Area:** Developmental models · **Kind:** build · **Runtime:** < 1 s · **Dependencies:** NumPy

Estimate the spacing of recurring structures from an equally sampled expression profile. A Fourier peak identifies the strongest periodic component after a linear trend is removed.

**Background** Discrete Fourier analysis computed by the FFT, as in Cooley & Tukey, Mathematics of Computation (1965). The optional taper is a Hann window.

## Where it helps

Estimate repeat spacing along a one-dimensional tissue axis, such as a profile across regularly spaced anatomical segments. Compare the spectral estimate with manual morphology.

## How it works

After removing the best linear fit, optionally taper the profile before taking the squared magnitude of its real Fourier transform. Bin k corresponds to k cycles across the transform window and has wavelength nΔx/k. Remove the zero-frequency bin before finding the peak.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/177-fourier-period-counting/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "planted_cycles": 9,
      "detected_cycles": 9,
      "period_in_coordinate_units": 42.6667,
      "peak_fraction_of_power": 0.5589
    }

</details>

## Reading the result

The strongest Fourier bin recovers the planted cycle count despite a slope and noise. Its share of spectral power measures concentration at that bin.

## Use it in your own project

Pass the profile as a vector and specify spatial sampling distance in the desired units. Report spacing in those units, compare window choices, and resample carefully when coordinates are irregular. SciPy's periodogram provides several window and scaling choices.

## Limits

Non-stationary periods can produce broad peaks. Harmonics can dominate non-sinusoidal patterns. Short profiles, aliasing, detrending and edge tapering all affect bin interpretation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
