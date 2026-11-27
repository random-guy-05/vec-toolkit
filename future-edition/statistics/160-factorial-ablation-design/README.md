# Toolkit 160 — Factorial ablations: test method choices together, not one at a time

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

With several on/off choices in a pipeline, the common habit is one-at-a-time: switch each choice on from a baseline and keep it if the score rises. That cannot see interactions, so it can reject two choices that only help together. A 2^k full factorial with the same number of runs estimates every main effect from all of the runs and also estimates the interactions. This item compares the two designs on a four-factor problem where the truth is known.

## Why it matters for the next edition
Method components in this challenge interact: a smoothing step may only help once the depth is matched, and a re-weighting step may only help after a geometry fix. With a small number of scored or locally evaluated runs, a design that spreads runs across all combinations finds which components are worth keeping and whether they depend on each other. One-at-a-time ablation reports each component's effect only against one baseline.

## What the tool does
Factors A, B, C and D are coded -1 (off) and +1 (on). The true response is `mu + sum_j beta_j x_j + beta_AB x_A x_B`, with `beta` = 0.15, 0.15, 0.10 and -0.20 for A to D, `beta_AB` = 0.30 and noise sd 0.6. On its own, switching A on from the all-off baseline changes the score by `2 (beta_A - beta_AB) = -0.3`, because B is off.

- `full_factorial(k)` gives the `2^k` design; `model_matrix(design, order=2)` builds the intercept, main effects and two-way interactions; `fit_coefficients` fits them by least squares. The design is orthogonal, so each coefficient has standard error `sigma / sqrt(N)` = 0.15 with 16 runs (the high-versus-low effect `2 beta` has `2 sigma / sqrt(N)`).
- `factorial_choice` picks the configuration with the best fitted main-effects-plus-two-way model.
- `oat_choice(rng, k, reps, sigma)` runs one-at-a-time: the baseline and each single switch, averaged over `reps` runs, keeping each switch that beats the baseline. `compare` pits 16 factorial runs against 5 configurations x 3 reps = 15 OAT runs over 500 simulations.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/160-factorial-ablation-design/tool.py --seed 7

## Reference output (seed 7)
    {
      "true_coefficients_pm1_coding": {
        "mu": 70.0,
        "A": 0.15,
        "B": 0.15,
        "C": 0.1,
        "D": -0.2,
        "A:B": 0.3
      },
      "noise_sd": 0.6,
      "budget_runs": 16,
      "true_best_config": "+++-",
      "true_gain_best_vs_baseline": 0.8,
      "one_factorial_run": {
        "fitted": {
          "A": 0.1682,
          "B": 0.1847,
          "C": 0.2812,
          "D": -0.2056,
          "A:B": 0.2733
        },
        "se_per_coefficient": 0.15
      },
      "one_oat_run_effects_vs_baseline": {
        "A": -0.2327,
        "B": 0.2727,
        "C": 0.2921,
        "D": 0.0475
      },
      "oat_expected_effect_A_from_baseline": -0.3,
      "over_500_sims": {
        "factorial": {
          "p_pick_true_best": 0.408,
          "mean_regret": 0.2772
        },
        "oat": {
          "p_pick_true_best": 0.072,
          "mean_regret": 0.7454
        },
        "ab_interaction_estimate_mean": 0.306,
        "ab_interaction_estimate_sd": 0.1455
      }
    }

## Reading the result
- The truly best configuration is `+++-` (A, B, C on and D off), 0.8 above the all-off baseline.
- In the one factorial run shown, the fitted coefficients are A 0.1682, B 0.1847, C 0.2812, D -0.2056 and A:B 0.2733, against truth 0.15, 0.15, 0.10, -0.20 and 0.30. The standard error per coefficient is 0.15, so the C estimate is 1.2 standard errors high.
- In the one OAT run shown, the effects against the baseline are A -0.2327, B 0.2727, C 0.2921 and D 0.0475. A is dropped, as the noise-free value predicts (-0.3), because it only helps together with B, and D is kept, although it hurts.
- Over 500 simulations the factorial design picks the true best configuration 40.8% of the time with a mean regret of 0.2772; OAT picks it 7.2% of the time with regret 0.7454. The A:B interaction estimate has mean 0.306 and SD 0.1455, matching the truth (0.30) and the formula (0.15).
- Factorial picking the best configuration fewer than half the time shows the limit of 16 noisy runs, not a failure of the method: the best configuration is only 0.8 above the baseline with noise sd 0.6.

## Use it on your own predictions
    from tool import full_factorial, fit_coefficients, factorial_choice
    design = full_factorial(4)                  # rows in +/-1 coding, one run per row
    y = np.array([run_pipeline(row) for row in design])
    coef = fit_coefficients(design, y)          # {"mu":..., "A":..., "A:B":..., ...}
    best_row, _ = factorial_choice(design, y)
Names are A to D for up to four factors, `x0, x1, ...` beyond that. Run the rows in random order; replicate the whole design to get an estimate of the noise.

## Limits
- A full factorial needs `2^k` runs, which becomes expensive past about 5 factors; fractional designs trade interactions for fewer runs and are not implemented here.
- The model includes main effects and two-way interactions. The simulated truth has no higher-order terms; with three-way interactions the choice can still be wrong.
- Noise is Gaussian, independent across runs, and the same for every configuration.
- The factors are binary. Continuous settings need more levels.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
