# Methods Kit 149 — Repressilator oscillations and parameter sensitivity

**Area:** Gene regulatory networks · **Kind:** teach · **Runtime:** ~2 s · **Dependencies:** NumPy

Three genes that repress each other in a ring form a delayed negative feedback loop, the textbook way to build a genetic clock. This item derives exactly where the steady state gives way to oscillations (a Hopf bifurcation), confirms it by simulation, and measures how amplitude, period and phase depend on the production rate and the steepness of repression.

**Background:** The repressilator, Elowitz & Leibler, Nature 2000. This item uses a simplified protein-only, dimensionless version of their model (their model also tracks mRNA); it is a minimal NumPy implementation of the idea, not of the published circuit.

## Where it helps
- Building intuition for developmental oscillators such as segmentation clocks: which parameters set whether a loop oscillates at all, and which set its period.
- Checking whether a measured gene trio with cyclic repression could oscillate given rough estimates of production and cooperativity.
- Teaching the general rule that negative feedback needs enough delay and enough gain to oscillate.

## How it works
Model: dx_i/dt = alpha / (1 + x_{i-1}^n) - x_i, indices mod 3, protein lifetime 1. The symmetric fixed point solves x (1 + x^n) = alpha (bisection). The Jacobian there is circulant: -1 on the diagonal and -s on the repression entries, with s = n x^n / (1 + x^n). Its eigenvalues are -1 - s w^k with w the cube roots of unity, so there is one real eigenvalue -1 - s and a complex pair with real part -1 + s/2 and imaginary part ±s sqrt(3)/2. The state loses stability when s = 2, which gives x_c^n = 2/(n - 2) and alpha_c = x_c (1 + x_c^n). Since s < n, a ring with n ≤ 2 never oscillates. At onset the imaginary part is sqrt(3), so the linear period is 2 pi / sqrt(3) ≈ 3.63 protein lifetimes. Simulations use fourth-order Runge-Kutta from a 20% kick of gene 0; amplitude and period (spacing of upward mean-crossings) are read from the second half of the run.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/149-repressilator-oscillations-parameter-sensitivity/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "149-repressilator-oscillations-parameter-sensitivity",
      "seed": 7,
      "n": 3.0,
      "alpha_critical_closed_form": 3.7798,
      "symmetric_state_at_critical": 1.2599,
      "eigenvalue_real_part_at_critical": 0.0,
      "predicted_period_at_onset": 3.6276,
      "n=3_sweep_over_alpha": {
        "alpha=0.80 x critical": {
          "amplitude": 0.0,
          "period": null
        },
        "alpha=0.95 x critical": {
          "amplitude": 0.0007,
          "period": 3.689
        },
        "alpha=1.05 x critical": {
          "amplitude": 0.2563,
          "period": 3.661
        },
        "alpha=1.30 x critical": {
          "amplitude": 0.6847,
          "period": 3.845
        },
        "alpha=2.00 x critical": {
          "amplitude": 1.5766,
          "period": 4.434
        },
        "alpha=4.00 x critical": {
          "amplitude": 4.3254,
          "period": 5.858
        }
      },
      "effect_of_steepness": {
        "n=2": {
          "alpha_critical": null,
          "alpha_tested": 50.0,
          "amplitude": 0.0,
          "period": null
        },
        "n=3": {
          "alpha_critical": 3.7798,
          "alpha_tested": 5.67,
          "amplitude": 0.9473,
          "period": 4.008
        },
        "n=4": {
          "alpha_critical": 2.0,
          "alpha_tested": 3.0,
          "amplitude": 0.6587,
          "period": 3.777
        },
        "n=6": {
          "alpha_critical": 1.3363,
          "alpha_tested": 2.005,
          "amplitude": 0.5037,
          "period": 3.534
        }
      },
      "elasticity_at_1.5_critical": {
        "d_ln_period_d_ln_alpha": 0.316,
        "d_ln_amplitude_d_ln_alpha": 1.989
      },
      "phase_lag_of_genes_1_and_2_behind_gene_0_in_periods": [
        0.663,
        0.326
      ]
    }

</details>

## Reading the result
For n = 3 the closed-form critical production rate is 3.7798 (= 3 · 2^(1/3)), the symmetric state there is 1.2599, and the largest eigenvalue real part is 0.0 as it should be. The linear period at onset is 3.6276.

Below the threshold the oscillation dies out: amplitude 0.0 at 0.8 × critical and a slowly decaying residual of 0.0007 at 0.95 ×. Just above it (1.05 ×) the amplitude is 0.2563 with period 3.661, close to the linear prediction. Further from onset the amplitude grows quickly (0.6847, 1.5766, 4.3254 at 1.3, 2 and 4 ×) and the period lengthens (3.845, 4.434, 5.858), because the loop spends longer in the saturated, fully repressed phases.

Steepness decides whether the loop can oscillate: at n = 2 even alpha = 50 gives no oscillation. Steeper repression lowers the threshold (alpha_c 3.7798, 2.0 and 1.3363 for n = 3, 4, 6); at 1.5 × each threshold the periods are 4.008, 3.777 and 3.534. At 1.5 × critical for n = 3, a 1% change in alpha changes the period by about 0.316% and the amplitude by about 1.989%: amplitude is much more sensitive than period. The genes peak one third of a period apart, in the order 0, 2, 1: gene 1 lags gene 0 by 0.663 of a period and gene 2 by 0.326. (Gene 0 represses gene 1, so gene 1 peaks while gene 0 is low.)

## Use it in your own project
`symmetric_fixed_point(alpha, n)`, `eigenvalues_symmetric(alpha, n)` and `hopf_alpha(n)` give the analysis; `rk4(x0, alpha, n, t_end, dt)` returns times and a (steps + 1, 3) trajectory; `measure(alpha, n)` returns (amplitude, period). Times are in units of protein lifetime, so multiply periods by a measured half-life / ln 2 to compare with data. To add mRNA, delays or more genes, replace `rhs`; for larger or stochastic clocks, move to a general ODE/SSA package (for example a Gillespie simulator or a continuation tool such as AUTO).

## Limits
- Protein-only, identical genes; real clocks have mRNA steps, explicit delays, unequal rates and bursty transcription, which change thresholds and periods.
- Deterministic; noise can sustain oscillations below threshold or blur them above it.
- Amplitude and period are measured on a finite run, so near the threshold (slow decay or slow growth) they depend on run length.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
