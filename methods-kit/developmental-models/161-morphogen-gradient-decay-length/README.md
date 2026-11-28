# Methods Kit 161 — Morphogen gradients from diffusion and degradation: decay length and scaling

**Area:** Developmental models · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

A morphogen that is made at one end of a tissue, spreads by diffusion and is removed at a constant rate forms a gradient. This item solves that 1D reaction–diffusion problem numerically, checks it against the closed-form solutions, and uses it to show three things a modeller needs: the decay length is sqrt(D/k), a change in source strength shifts a threshold boundary by lambda·ln(f), and a gradient only scales with tissue length if the decay length is tied to it.

**Background:** Source–diffusion–degradation gradient (the "synthesis, diffusion, degradation" model) as a quantitative form of positional information; Wolpert, Journal of Theoretical Biology, 1969 (positional information) and Crick, Nature, 1970 (diffusion in embryogenesis). This is a minimal NumPy implementation of the standard model, not of any specific published software.

## Where it helps
Reading a fluorescence profile of a tagged ligand (Bicoid, Dpp, Wnt, Shh, FGF) along an axis and asking what decay length, and so what D/k ratio, it implies. Predicting how far a boundary moves if the source is doubled or halved (heterozygous versus homozygous mutants, dosage experiments). Checking a pattern-forming simulation against the gradient it should produce before adding nonlinearity. The same solver is the starting point for models that add a threshold read-out, feedback or growth.

## How it works
Equation on [0, L]: `dc/dt = D c_xx − k c`, with `c(0) = c0` and no flux at `x = L`.

- Steady state: `c(x) = c0 cosh((L − x)/λ) / cosh(L/λ)` with `λ = sqrt(D/k)`. For `L ≫ λ` this is `c0 exp(−x/λ)`.
- Numerics: nodes `x_j = j dx`, second-order centred differences, ghost node for the no-flux end. The steady state is one tridiagonal solve (here a dense `np.linalg.solve`; it is small).
- Time stepping is forward Euler. It is stable for `dt <= 2 / (4D/dx² + k)`; the code uses `dt = 0.25 dx²/D` (the pure diffusion limit is 0.5) and also `dt <= 0.5/k`. The output reports the dt used against the limit.
- A threshold `θ` is crossed at `x_θ = λ ln(c0/θ)`. Scaling the source by `f` moves it by `λ ln f`, independent of `θ`.
- Scaling with size: with fixed `D` and `k` the boundary position as a fraction of `L` falls like `1/L`. If `k` is set so that `λ ∝ L` (here `k = D/(λ0 L/L0)²`) the fractional position is constant.
- For a source switched on at `t = 0` in a long tissue there is an exact transient (erfc form, see `transient_analytic`), used to check the time stepper.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/161-morphogen-gradient-decay-length/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "161-morphogen-gradient-decay-length",
      "seed": 7,
      "D_um2_per_s": 20.0,
      "k_per_s": 0.02,
      "lambda_theory_um": 31.623,
      "steady_state": {
        "max_rel_error_vs_cosh_by_n": {
          "60": 0.0006109,
          "120": 0.00015314,
          "240": 3.831e-05,
          "480": 9.58e-06
        },
        "lambda_fitted_um": 31.624
      },
      "explicit_time_stepping": {
        "t_end_s": 400.0,
        "steps": 12801,
        "dt_s": 0.03125,
        "dt_limit_s": 0.06246,
        "max_abs_diff_from_steady_over_c0": 9e-06,
        "stays_within_0_and_c0": true
      },
      "transient_vs_closed_form": {
        "t_s": 100.0,
        "max_abs_diff_over_c0": 5e-05
      },
      "threshold_shift_when_source_changes": {
        "source_x0.5": {
          "numeric_shift_um": -21.92,
          "lambda_ln_f_um": -21.919
        },
        "source_x2": {
          "numeric_shift_um": 21.92,
          "lambda_ln_f_um": 21.919
        },
        "source_x4": {
          "numeric_shift_um": 43.84,
          "lambda_ln_f_um": 43.838
        }
      },
      "scaling_with_tissue_length": {
        "L=190_um": {
          "threshold_position_over_L_fixed_k": 0.3839,
          "threshold_position_over_L_k_prop_1_over_L2": 0.1919
        },
        "L=379_um": {
          "threshold_position_over_L_fixed_k": 0.1919,
          "threshold_position_over_L_k_prop_1_over_L2": 0.1919
        },
        "L=759_um": {
          "threshold_position_over_L_fixed_k": 0.096,
          "threshold_position_over_L_k_prop_1_over_L2": 0.1919
        }
      },
      "noisy_profiles_10pct_lognormal": {
        "n": 200,
        "mean_fitted_lambda_um": 31.649,
        "sd_fitted_lambda_um": 0.171
      }
    }

## Reading the result
With D = 20 µm²/s and k = 0.02 /s the decay length is 31.623 µm; the log-linear fit of the numerical profile returns 31.624 µm. The maximum error against the cosh solution falls from 6.1e-4 (60 nodes) to 9.6e-6 (480 nodes), a factor of about 4 per doubling, which is second-order accuracy. The explicit run uses dt = 0.03125 s, below the stability limit of 0.0625 s, stays between 0 and c0, and ends within 9e-6·c0 of the steady state after 8/k. The transient at t = 2/k differs from the erfc closed form by 5e-5·c0. Raising the source by 2 moves the 10% threshold by 21.92 µm, which equals λ ln 2; a factor 4 moves it twice as far. In the scaling table the boundary sits at 0.384, 0.192 and 0.096 of L for fixed k as the tissue doubles, and at 0.192 for every size once k follows 1/L². With 10% log-normal noise on the profile, 200 fits give a mean decay length of 31.649 µm with a standard deviation of 0.171 µm.

## Use it in your own project
- `steady_state_numeric(D, k, c0, L, n)` returns `(x, c)`, arrays of length n + 1.
- `explicit_simulation(D, k, c0, L, n, t_end, cfl=0.25)` returns `(x, c, steps, dt)`; extend the update line to add a second species, a position-dependent `k`, or growth.
- `fit_decay_length(x, c, xmin, xmax)` fits `ln c` on a window and returns `(lambda, amplitude)`. Fit away from the source and away from the far boundary, and fit in log space when the noise is multiplicative.
- For stiff or 2D/3D problems use an implicit or spectral solver; for large reaction networks use a PDE package.

## Limits
Toy model: one species, linear degradation, an idealised point source, no receptor binding, no transport by cytonemes or transcytosis, no growth. A steady-state profile fixes only `λ = sqrt(D/k)`, not D and k separately (item 180 shows how time-resolved data separate them). A measured exponential does not by itself prove that diffusion made it.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
