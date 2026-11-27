# Toolkit 053 — Truth-collection planning: more cells or more specimens?

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

The reliability of a ranking depends on how well the truth sample represents the population. Adding cells from the same specimen reduces cell sampling noise only; between-specimen variation shrinks only with more specimens. This item gives a closed-form variance and a simulation of ranking reliability to help organisers split a fixed budget between specimens and cells.

## Why it matters for the next edition
Truth sets for new stages, regions or perturbations are bought in specimens and cells. The two choices have different returns, and organisers who collect cell-rich single specimens can find that the ranking barely improves. This applies to temporal scRNA, MERFISH sections and perturbation truth sets.

## What the tool does
- `truth_mean_var(S, n, tau, sigma) = tau^2 / S + sigma^2 / (S n)`: per-gene variance of the pooled truth mean with S specimens of n cells, specimen effect SD tau, cell SD sigma.
- `reliability(S, n, rng, ...)`: for 12 teams with fixed bias vectors, draws two independent truth errors from that variance, scores the teams by squared error in both, and returns the mean Kendall tau between the two rankings over 300 repetitions.
- `run_demo(seed)`: reliability for a single specimen with growing n, and for a fixed budget of 4000 cells split into 1, 2, 4 or 8 specimens.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/053-truth-collection-size-planning/tool.py --seed 7

## Reference output (seed 7)
    {
      "tau_specimen_sd": 0.15,
      "sigma_cell_sd": 1.0,
      "cell_budget": 4000,
      "reliability_one_specimen_vs_cells": {
        "250": 0.44,
        "1000": 0.461,
        "4000": 0.477,
        "16000": 0.464
      },
      "reliability_fixed_budget_vs_specimens": {
        "S=1,n=4000": 0.471,
        "S=2,n=2000": 0.58,
        "S=4,n=1000": 0.703,
        "S=8,n=500": 0.772
      },
      "variance_floor_one_specimen": 0.0225
    }

## Reading the result
- One specimen: reliability is 0.44 at 250 cells and 0.461, 0.477, 0.464 at 1000, 4000, 16000. It saturates; the variance floor from the specimen term alone is 0.0225 (tau^2 with tau = 0.15). The small non-monotone wiggle is Monte Carlo noise.
- Fixed budget of 4000 cells: 1 specimen of 4000 cells gives 0.471; 2 x 2000 gives 0.58; 4 x 1000 gives 0.703; 8 x 500 gives 0.772.
- So with these (assumed) variances, splitting the same budget over more specimens helps far more than adding cells to one.

Mitigation for organisers: estimate tau and sigma from pilot or earlier data, compute `truth_mean_var` for the candidate designs, and favour more specimens until the cell term sigma^2/(S n) is below the specimen term tau^2/S.

## Use it on your own scorer / predictions
    from tool import truth_mean_var, reliability
    v = truth_mean_var(S=3, n=1500, tau=my_tau, sigma=my_sigma)
    r = reliability(3, 1500, np.random.default_rng(0), tau=my_tau, sigma=my_sigma)
Estimate `tau` as the between-specimen SD of per-gene means and `sigma` as the within-specimen cell SD.

## Limits
- A mean-profile squared-error metric with Gaussian errors, equal tau and sigma for all genes. Real metrics and heteroscedastic data change the numbers.
- tau = 0.15, sigma = 1 are assumed values; the conclusion depends on their ratio.
- Specimens also differ in cost and composition, which a pure variance model ignores.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
