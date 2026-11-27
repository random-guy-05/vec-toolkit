# Toolkit 072 — Model each team's score trajectory and flag steps it cannot explain

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~3 s · **Dependencies:** NumPy

Teams that iterate usually improve with diminishing returns. A step far above the curve a team has been following can mean a new method, new data, a lucky draw, or a file from somewhere else. This item fits a saturating curve to each team's submissions, forecasts the deadline score and flags one-step-ahead surprises. Teams are invented.

## Why it matters for the next edition
A forecast of where each team will plateau tells participants how much effort is left in their approach, and gives organisers a baseline for what "ordinary progress" looks like. Large unexplained steps are worth a look, and most of them are innocent: a new idea works. A flag is a prompt for a human to look, not a finding.

## What the tool does
- `fit(t, y)`: the model `y(t) = a - b * exp(-t / tau)`, with `tau` on a log grid from 1 to 60 days and `a, b` by least squares for each `tau`.
- `pooled_noise_sd(teams)`: a robust (MAD) estimate of the residual noise pooled over all teams, because scorer noise is largely shared and one team's 15 to 25 points are too few to estimate its own.
- `one_step_flags`: for each submission `j` from the 7th on, fit on submissions `1..j-1`, predict `j`, and compute `z = (y_j - prediction) / (sd * sqrt(1 + 3/j))`. Flag when `z >= 4`.
The synthetic field has 10 ordinary teams and `Leap-sim`, whose level jumps by +6 points after 70% of its submissions.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/072-score-trajectory/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "model": "a - b*exp(-t/tau)",
      "pooled_noise_sd": 0.686,
      "true_noise_sd": 0.8,
      "teams": [
        {
          "team": "Aster",
          "n_subs": 25,
          "best_so_far": 60.9615,
          "plateau_a": 60.01,
          "tau_days": 8.16,
          "forecast_at_deadline": 59.63,
          "first_flag": null,
          "n_flags": 0
        },
        {
          "team": "Birch",
          "n_subs": 21,
          "best_so_far": 73.5724,
          "plateau_a": 72.84,
          "tau_days": 3.91,
          "forecast_at_deadline": 72.83,
          "first_flag": null,
          "n_flags": 0
        },
        {
          "team": "Cedar",
          "n_subs": 24,
          "best_so_far": 63.1542,
          "plateau_a": 62.02,
          "tau_days": 2.57,
          "forecast_at_deadline": 62.02,
          "first_flag": null,
          "n_flags": 0
        },
        {
          "team": "Dahlia",
          "n_subs": 22,
          "best_so_far": 67.9209,
          "plateau_a": 67.15,
          "tau_days": 4.35,
          "forecast_at_deadline": 67.15,
          "first_flag": null,
          "n_flags": 0
        },
        {
          "team": "Elm",
          "n_subs": 19,
          "best_so_far": 72.6555,
          "plateau_a": 71.19,
          "tau_days": 6.62,
          "forecast_at_deadline": 71.13,
          "first_flag": null,
          "n_flags": 0
        },
        {
          "team": "Fern",
          "n_subs": 15,
          "best_so_far": 67.343,
          "plateau_a": 67.35,
          "tau_days": 8.16,
          "forecast_at_deadline": 67.13,
          "first_flag": null,
          "n_flags": 0
        },
        {
          "team": "Ginkgo",
          "n_subs": 24,
          "best_so_far": 75.1322,
          "plateau_a": 73.82,
          "tau_days": 2.57,
          "forecast_at_deadline": 73.82,
          "first_flag": null,
          "n_flags": 0
        },
        {
          "team": "Hazel",
          "n_subs": 18,
          "best_so_far": 65.1008,
          "plateau_a": 65.15,
          "tau_days": 9.07,
          "forecast_at_deadline": 64.73,
          "first_flag": null,
          "n_flags": 0
        },
        {
          "team": "Iris",
          "n_subs": 23,
          "best_so_far": 70.5959,
          "plateau_a": 69.56,
          "tau_days": 2.86,
          "forecast_at_deadline": 69.56,
          "first_flag": null,
          "n_flags": 0
        },
        {
          "team": "Juniper",
          "n_subs": 23,
          "best_so_far": 68.2274,
          "plateau_a": 68.57,
          "tau_days": 11.19,
          "forecast_at_deadline": 67.87,
          "first_flag": null,
          "n_flags": 0
        },
        {
          "team": "Leap-sim",
          "n_subs": 19,
          "best_so_far": 78.9117,
          "plateau_a": 100.19,
          "tau_days": 60.0,
          "forecast_at_deadline": 78.68,
          "first_flag": {
            "index": 13,
            "day": 21.39,
            "z": 6.82
          },
          "n_flags": 3
        }
      ],
      "planted_jump": {
        "team": "Leap-sim",
        "index": 13
      }
    }

## Reading the result
- The pooled noise estimate is 0.686 against a true 0.8, adequate for a flag threshold.
- The ten ordinary teams have no flags. Their fitted plateaus sit a little below their best scores (for example `Birch`: plateau 72.84, best 73.57), which is what a best-of-many selects for (see the best-of-k item).
- `Leap-sim` is flagged first at submission index 13 (day 21.39, z 6.82), exactly the planted step, and 3 submissions are flagged in all.
- After the jump the curve is a poor fit: `Leap-sim` gets a plateau of 100.19 with `tau` at the grid edge of 60 days. Its forecast at the deadline (78.68) is below the 78.91 it already reached. A fit that pins to the grid edge is a sign the model does not describe that team.
- Tau ranges from 2.57 to 11.19 days across teams. A short tau means the team has already plateaued.

## Use it on your own predictions
    import numpy as np
    from tool import fit, predict, one_step_flags, pooled_noise_sd
    # teams: {name: (times_in_days, scores)}; both arrays sorted by time
    sd = pooled_noise_sd(teams)
    flags = one_step_flags(t, y, sd)

Set `DEADLINE` and the `TAU_GRID` to your time scale. Use your own submission history for yourself, or a public board's history for a view of everyone.

## Limits
- A single exponential cannot describe a team that changes method (the fit worsens after any real step, which is the reason the step shows as a flag).
- Flags depend on the pooled noise estimate; a board with team-specific noise needs per-team estimates.
- Forecasts at the deadline are extrapolations of a 3-parameter fit to 15 to 25 noisy points. Treat them as rough.
- A step may be a legitimate new method. Public scores do not show why.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
