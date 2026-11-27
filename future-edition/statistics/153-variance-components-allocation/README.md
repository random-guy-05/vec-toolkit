# Toolkit 153 — Where does score variance come from? Truth versus seed components and how to spend a run budget

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A method's score varies because the truth it is scored on varies (which specimen, which held-out stage) and because the method itself is stochastic (the seed). Repeating seeds only averages out the second source. This item separates the two with a one-way random-effects ANOVA on a small pilot grid of truths by seeds, gives the standard error of a mean over any design, and finds the split of a fixed budget of runs between truths and seeds that minimises it.

## Why it matters for the next edition
Participants often spend their compute budget on more seeds of the same split, because seeds are cheap. If the score spread is mostly between truths (held-out stages, specimens, or crops), extra seeds cannot narrow the uncertainty about how the method does on a new truth. Whether to add seeds or truths depends on two variance components that a small pilot can estimate, with the caveat that the truth component is estimated from few truths and is itself imprecise.

## What the tool does
Model: `y_ts = mu + a_t + e_ts`, with truth effect variance `sigma_t^2` and seed (residual) variance `sigma_s^2`. From a `T x S` grid, `variance_components` computes the between-truth mean square `MSB = S * Var(truth means)` and the within-truth mean square `MSW`, and estimates

    sigma_s^2 = MSW,    sigma_t^2 = max(0, (MSB - MSW) / S),    icc = sigma_t^2 / (sigma_t^2 + sigma_s^2)

The standard error of the mean of a `T x S` design is

    SE = sqrt(sigma_t^2 / T + sigma_s^2 / (T S))

`best_allocation(budget, sig_t2, sig_s2, truth_cost)` searches integer `(T, S)` with `T * (truth_cost + S) <= budget` for the lowest SE. The continuous optimum number of seeds per truth is `S* = sqrt(truth_cost * sigma_s^2 / sigma_t^2)`.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/153-variance-components-allocation/tool.py --seed 7

## Reference output (seed 7)
    {
      "true": {
        "sigma_truth": 1.5,
        "sigma_seed": 0.5,
        "icc": 0.9
      },
      "pilot_6_truths_x_4_seeds": {
        "sigma_truth": 0.9639,
        "sigma_seed": 0.433,
        "icc": 0.8321
      },
      "budget_runs": 48,
      "allocations": [
        {
          "truths": 2,
          "seeds": 24,
          "se_formula_true": 1.0631,
          "se_simulated": 1.0565,
          "se_formula_pilot_estimates": 0.6844
        },
        {
          "truths": 4,
          "seeds": 12,
          "se_formula_true": 0.7535,
          "se_simulated": 0.7789,
          "se_formula_pilot_estimates": 0.486
        },
        {
          "truths": 8,
          "seeds": 6,
          "se_formula_true": 0.5352,
          "se_simulated": 0.5306,
          "se_formula_pilot_estimates": 0.3465
        },
        {
          "truths": 12,
          "seeds": 4,
          "se_formula_true": 0.439,
          "se_simulated": 0.4461,
          "se_formula_pilot_estimates": 0.2852
        },
        {
          "truths": 24,
          "seeds": 2,
          "se_formula_true": 0.3146,
          "se_simulated": 0.3126,
          "se_formula_pilot_estimates": 0.2064
        },
        {
          "truths": 48,
          "seeds": 1,
          "se_formula_true": 0.2282,
          "se_simulated": 0.2315,
          "se_formula_pilot_estimates": 0.1525
        }
      ],
      "best_when_truths_free": {
        "truths": 48.0,
        "seeds": 1.0,
        "se": 0.2282,
        "continuous_optimum_seeds": 0.0
      },
      "best_when_truth_costs_20_runs_and_sigma_truth_1.0": {
        "truths": 2.0,
        "seeds": 4.0,
        "se": 0.7289,
        "continuous_optimum_seeds": 2.2361
      }
    }

## Reading the result
- The true setting has `sigma_truth` 1.5 and `sigma_seed` 0.5, so 90% of score variance is between truths.
- A pilot of 6 truths by 4 seeds estimates `sigma_seed` 0.433 (close to 0.5) but `sigma_truth` 0.9639 against the true 1.5, and `icc` 0.8321. The truth component has only 5 degrees of freedom here, and this draw underestimates it.
- For a budget of 48 runs, the standard error from the formula with the true components falls from 1.0631 (2 truths x 24 seeds) to 0.2282 (48 truths x 1 seed). The simulated SEs (1.0565, 0.7789, 0.5306, 0.4461, 0.3126, 0.2315) match the formula.
- Using the pilot's estimates instead, the SE formula gives 0.6844 down to 0.1525, about 30% too small at every design. The pilot's mistake is in `sigma_truth`, and the truth component dominates the SE.
- When truths are free, the best use of 48 runs is 48 truths with one seed each. When each truth also costs 20 runs and `sigma_truth` is 1.0, the continuous optimum is 2.24 seeds, but with integer truths the budget gives 2 truths for any S up to 4, so the search returns 2 truths and 4 seeds (SE 0.7289): once the number of truths is fixed, the extra seeds are free.

## Use it on your own predictions
    from tool import variance_components, se_of_mean, best_allocation
    vc = variance_components(pilot_scores)            # array (truths, seeds), same seeds for every truth
    se_of_mean(vc["sigma_truth2"], vc["sigma_seed2"], n_truths=10, n_seeds=3)
    best_allocation(budget=60, sig_t2=vc["sigma_truth2"], sig_s2=vc["sigma_seed2"], truth_cost=5)
The grid must be complete: the same number of seeds for each truth.

## Limits
- Assumes a balanced grid, equal seed variance across truths and independent seeds. A method that is stable on easy truths and erratic on hard ones breaks the second assumption.
- Variance components from a handful of truths are very imprecise, as the pilot shows. Treat the allocation as a direction, not a prescription, and re-estimate when more truths are available.
- `sigma_t^2` is truncated at zero, which biases small estimates upward.
- The cost model is simple: a fixed cost per truth plus one run per seed.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
