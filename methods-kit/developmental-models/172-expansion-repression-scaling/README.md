# Methods Kit 172 — Pattern scaling with tissue size: the expansion-repression model

**Area:** Developmental models · **Kind:** teach · **Runtime:** ~3 s · **Dependencies:** NumPy

A plain diffusion–degradation gradient has a fixed decay length, so boundaries read from it sit at fixed distances, not at fixed fractions of the tissue (item 161). The expansion–repression mechanism makes the gradient scale: the morphogen represses an "expander" that widens the morphogen gradient, and a stable expander turns the loop into integral feedback. This item simulates that loop in 1D, compares it with the same gradient without the expander, and shows what breaks scaling.

**Background:** Expansion–repression integral feedback; Ben-Zvi and Barkai, PNAS 2010, motivated by BMP gradient scaling in Xenopus embryos (Ben-Zvi, Shilo, Fainsod and Barkai, Nature 2008). This is a minimal NumPy implementation of the idea, with illustrative parameters.

## Where it helps
Asking whether a measured gradient scales: compare decay length against tissue length across embryos or mutants of different size (for example dorsal–ventral patterning in embryos of different size, or growing wing discs). Designing a perturbation that should break scaling (reduce expander stability, or fix its level). As a template for any pattern that has to adapt to size: replace the expander by your candidate feedback molecule and check whether its steady state forces a condition at the tissue edge.

## How it works
Equations on [0, L]:

    dM/dt = D_M M'' − k M / (1 + E/K_E),        M(0) = M0, no flux at L
    dE/dt = D_E E'' − δ_E E + β / (1 + (M/θ)^h), no flux at both ends

- The expander lowers morphogen degradation, so the effective decay length is `λ_eff = sqrt(D_M (1 + E/K_E) / k)`.
- E is made only where M < θ. Integrating the E equation at steady state gives `β ∫ production = δ_E ∫ E`. If δ_E is small, production must almost vanish, so M is about θ even at the far end: `M(L) ≈ θ`.
- With E nearly uniform (D_E large) the profile is `M0 cosh((L−x)/λ_eff) / cosh(L/λ_eff)`, and `M(L) = θ` gives `L/λ_eff = acosh(M0/θ)`. The decay length is then proportional to L, and a read-out threshold θ_r sits at `x_r/L = 1 − acosh(θ_r/θ) / acosh(M0/θ)` for every L.
- Scaling needs E ≥ 0, so it only works for `L ≥ sqrt(D_M/k) · acosh(M0/θ)`.
- A leaky expander (large δ_E) needs ongoing production, which the tissue can only sustain if M(L) falls well below θ, and scaling is lost.
- Numerics: n = 80 intervals, backward Euler in diffusion and decay for each species, with the coupling terms (degradation rate, production) taken from the latest values. Each linear step is unconditionally stable, so dt = 0.5 is chosen for speed; the run stops when the change per unit time in M (and relative change in E) falls below 1e-7.
- A steep repression (h = 32) stands in for a sharp threshold. With a soft Hill function M(L) settles further from θ and scaling is less exact.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/172-expansion-repression-scaling/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "172-expansion-repression-scaling",
      "seed": 7,
      "parameters": {
        "D_M": 1.0,
        "k": 1.0,
        "M0": 1.0,
        "K_E": 1.0,
        "D_E": 50.0,
        "beta": 1.0,
        "theta": 0.05,
        "h": 32,
        "delta_E": 0.0003
      },
      "readout_threshold": 0.3,
      "ideal_readout_fraction": 0.3282,
      "minimum_scaling_length": 3.688,
      "numerics": {
        "n": 80,
        "dt": 0.5
      },
      "by_tissue_length": {
        "L=5": {
          "readout_fraction_with_expander": 0.3445,
          "readout_fraction_without": 0.2409,
          "M_at_far_end_over_theta": 1.181,
          "lambda_eff": 1.42,
          "lambda_eff_over_L": 0.284,
          "mean_E": 1.016,
          "time_to_steady": 1728.0,
          "converged": true
        },
        "L=10": {
          "readout_fraction_with_expander": 0.3383,
          "readout_fraction_without": 0.1205,
          "M_at_far_end_over_theta": 1.112,
          "lambda_eff": 2.792,
          "lambda_eff_over_L": 0.2792,
          "mean_E": 6.793,
          "time_to_steady": 1236.5,
          "converged": true
        },
        "L=20": {
          "readout_fraction_with_expander": 0.3335,
          "readout_fraction_without": 0.0604,
          "M_at_far_end_over_theta": 1.059,
          "lambda_eff": 5.508,
          "lambda_eff_over_L": 0.2754,
          "mean_E": 29.336,
          "time_to_steady": 1284.5,
          "converged": true
        },
        "L=40": {
          "readout_fraction_with_expander": 0.3281,
          "readout_fraction_without": 0.0304,
          "M_at_far_end_over_theta": 1.002,
          "lambda_eff": 10.849,
          "lambda_eff_over_L": 0.2712,
          "mean_E": 116.693,
          "time_to_steady": 3303.0,
          "converged": true
        }
      },
      "readout_fraction_range_with_expander": 0.0163,
      "readout_fraction_range_without": 0.2105,
      "leaky_expander_breaks_scaling": {
        "delta_E=0.0003": {
          "fraction_L10": 0.3383,
          "fraction_L40": 0.3281,
          "difference": -0.0102
        },
        "delta_E=0.003": {
          "fraction_L10": 0.3307,
          "fraction_L40": 0.2843,
          "difference": -0.0464
        },
        "delta_E=0.03": {
          "fraction_L10": 0.3094,
          "fraction_L40": 0.1384,
          "difference": -0.171
        }
      },
      "independent_of_initial_expander_L20": {
        "initial_E_values": [
          31.25,
          44.86,
          38.78
        ],
        "max_abs_difference_in_final_M": 1e-09
      }
    }

</details>

## Reading the result
The read-out threshold θ_r = 0.3 should sit at 0.3282 of the tissue length under perfect scaling. With the expander it sits at 0.3445, 0.3383, 0.3335 and 0.3281 of L for L = 5, 10, 20 and 40, a range of 0.0163 over an eightfold change in size. Without the expander the same threshold sits at a fixed distance (about 1.2 decay lengths), so its fraction falls from 0.2409 to 0.0304 (range 0.2105). The mechanism is visible in the other columns: the expander level rises with L (mean E from 1.016 to 116.693), the effective decay length grows from 1.42 to 10.849, staying near 0.27–0.28 of L, and the far end of the gradient is held at 1.181 to 1.002 times θ. The small residual drift comes from the soft edge of the repression and the finite expander lifetime. Making the expander leakier breaks scaling: the difference in read-out fraction between L = 10 and L = 40 grows from −0.0102 (δ_E = 3e-4) to −0.0464 (3e-3) and −0.171 (3e-2). Starting the L = 20 run from three different expander levels gives the same final gradient to within 1e-9, as expected for a single stable steady state. Scaling can only start above L = 3.688, where the expander level needed is zero.

## Use it in your own project
- `simulate(L, p=None, expander=True, n=80, dt=0.5, t_max=8000.0, tol=1e-7, E_init=None)` returns a dict with `x`, `M`, `E` (arrays of length n + 1), the time reached and a convergence flag. `p` overrides any entry of `DEFAULTS`.
- `threshold_position(x, c, theta)`, `ideal_fraction(M0, theta, theta_r)`, `effective_lambda(res)` and `minimum_scaling_length(p)` give the read-outs and closed forms.
- To test scaling in data: measure decay length and boundary positions in specimens of different length and plot `x_r/L` against L; a flat line is scaling, a `1/L` fall is a fixed decay length.
- Swap the expander's action (here on degradation) for an effect on diffusion or on receptor levels by editing the `kd` line or adding a diffusion coefficient that depends on E. For 2D or 3D tissues use a sparse solver.

## Limits
Toy model: 1D, fixed tissue length (no growth during patterning), a single morphogen with a clamped source, a nearly uniform expander and a near-step repression. The parameters are illustrative, not fitted to any embryo. Scaling in real tissues has been attributed to several mechanisms (growth-coupled feedback, shuttling, receptor regulation); this item shows one of them works in principle, not that it operates in a given system.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
