# Toolkit 008 — The sampling noise floor of a local proxy truth

**Area:** Local validation and score prediction · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A local proxy truth is a finite sample of cells, so two candidates' score difference has sampling noise from the truth alone, even if the proxy is otherwise right. This item estimates that noise by splitting the proxy truth into disjoint halves, checks the estimate against an exact closed form and a Monte Carlo over fresh truths, and says how many truth cells are needed to resolve a given difference.

## Why it matters for the next edition
Temporal scRNA and perturbation tasks have few cells per held-out condition, and teams often compare candidates on a small local truth. A 0.003 difference on 400 cells may be pure sampling. A split-half estimate costs nothing and shows it.

## What the tool does
For two candidates `c1, c2` and a statistic whose variance scales as `1/N`:

    sd(Delta at N) = sd(Delta_halfA - Delta_halfB) / 2

with random disjoint halves of size N/2 (`split_half_sd`). For the illustrative pseudobulk score `S(c) = mean_g (c_g - mean_g(truth))^2`, `Delta = S(c1) - S(c2)` is linear in the truth mean, so

    sd(Delta) = (2/G) sqrt((c1 - c2)' Sigma (c1 - c2) / N)        (`closed_form_sd`)

where `Sigma` is the cell covariance. `required_n` returns the truth size at which `|Delta| = z * sd`, using `sd ~ 1/sqrt(N)`. The population is 4 cell types over 40 genes; the truth has 400 cells. Illustrative; this is not the official metric (see veckit).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/008-split-half-noise-floor/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_truth": 400,
      "delta_observed": -0.002824,
      "delta_population": -0.004905,
      "sd_split_half": 0.002025,
      "sd_closed_form": 0.002004,
      "sd_monte_carlo_fresh_truths": 0.001981,
      "z_observed": -1.39475,
      "truth_cells_needed_for_z2": 823
    }

## Reading the result
- Three independent estimates of the sampling sd of the difference agree: split halves 0.002025, closed form 0.002004, Monte Carlo over 300 fresh truths 0.001981.
- The observed difference is -0.002824, so z = -1.39. It is within noise. At 400 cells, this pair of candidates cannot be separated.
- `truth_cells_needed_for_z2` is 823: about twice the truth would be needed to reach z = 2 if the observed difference were the real one. The `delta_population` (-0.0049) shows the observed value is about 40% too small here, and the needed size would then be smaller. The observed difference is itself noisy, so this is a planning number.
- The split-half estimate needs no knowledge of the covariance, which is why it is the one to use on real data.

## Use it on your own predictions
    from tool import split_half_sd, delta, pseudobulk_score, required_n
    sd = split_half_sd(c1, c2, truth_cells, np.random.default_rng(0), n_splits=200, score_diff=delta)
    n_needed = required_n(delta_obs, sd, len(truth_cells), z=2.0)
`truth_cells` is a cells-by-genes array. To use your own metric, pass `score_diff=f` where `f(c1, c2, truth_subset)` returns the difference in scores on that subset. The 1/N scaling should hold for smooth statistics; check it by also splitting into quarters.

## Limits
- Treats cells as independent. Cells from the same specimen or section are correlated, so the real noise floor is larger, and halves must be split by specimen, not by cell, in that case.
- The 1/N scaling is exact for the pseudobulk difference and approximate for others.
- Only truth sampling noise. It does not include noise from specimen differences, batch, or proxy bias.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
