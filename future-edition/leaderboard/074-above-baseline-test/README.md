# Toolkit 074 — Which teams are really above the baseline row?

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~3 s · **Dependencies:** NumPy

Organisers post a baseline file (for example "copy the nearest training stage"). A team shows its best of k submissions. Is that best really above the baseline, or just the maximum of k noisy draws? This item compares three tests and controls the family-wise error across teams with Holm's step-down. Teams are invented.

## Why it matters for the next edition
"Beats the baseline" is a natural line for recognition or inclusion in a report. A naive z-test of each team's best against the baseline's scorer noise ignores that the best of 40 submissions is a maximum, and declares nearly every team above baseline. A test that accounts for selection and for the baseline's noise being estimated from a few replicates gives an honest count.

## What the tool does
Rescoring the baseline file `r` times with different scorer seeds gives replicates `b_1..b_r`, hence mean and sd. For a team with best score `x` among `k` submissions, three p-values for H0 "team equals baseline quality":
- `naive`: `1 - Phi(z)`, `z = (x - mean(b)) / sd(b)`; ignores selection.
- `plug_in`: `1 - Phi(z)^k`; accounts for the maximum, ignores that `sd(b)` is estimated.
- `pivot`: `T = (best - mean(b)) / sd(b)` is location-scale invariant, so under H0 its law depends only on `(k, r)`. `PivotNull` simulates it (20,000 draws per k), giving a Monte-Carlo-exact p-value.
`holm(p)` applies Holm's step-down at alpha 0.05. `familywise_error` simulates boards where no team is above the baseline and counts how often each test declares at least one.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/074-above-baseline-test/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "baseline_mean": 59.9019,
      "scorer_sd_from_12_replicates": 0.6624,
      "alpha": 0.05,
      "table": [
        {
          "team": "Cedar",
          "k": 39,
          "best": 65.9737,
          "z": 9.17,
          "p_naive": 0.0,
          "p_plug_in": 0.0,
          "p_pivot": 5e-05,
          "above_baseline_holm": true,
          "truly_above": true
        },
        {
          "team": "Aster",
          "k": 29,
          "best": 64.8617,
          "z": 7.49,
          "p_naive": 3.51e-14,
          "p_plug_in": 1.02e-12,
          "p_pivot": 0.0004,
          "above_baseline_holm": true,
          "truly_above": true
        },
        {
          "team": "Dahlia",
          "k": 18,
          "best": 64.4205,
          "z": 6.82,
          "p_naive": 4.5e-12,
          "p_plug_in": 8.11e-11,
          "p_pivot": 0.0004,
          "above_baseline_holm": true,
          "truly_above": true
        },
        {
          "team": "Birch",
          "k": 10,
          "best": 64.0794,
          "z": 6.31,
          "p_naive": 1.43e-10,
          "p_plug_in": 1.43e-09,
          "p_pivot": 0.00055,
          "above_baseline_holm": true,
          "truly_above": true
        },
        {
          "team": "Elm",
          "k": 19,
          "best": 63.5844,
          "z": 5.56,
          "p_naive": 1.35e-08,
          "p_plug_in": 2.57e-07,
          "p_pivot": 0.0019,
          "above_baseline_holm": true,
          "truly_above": true
        },
        {
          "team": "Poppy",
          "k": 39,
          "best": 62.5369,
          "z": 3.98,
          "p_naive": 3.48e-05,
          "p_plug_in": 0.00135,
          "p_pivot": 0.0412,
          "above_baseline_holm": false,
          "truly_above": false
        },
        {
          "team": "Nettle",
          "k": 25,
          "best": 62.2577,
          "z": 3.56,
          "p_naive": 0.000188,
          "p_plug_in": 0.00469,
          "p_pivot": 0.0511,
          "above_baseline_holm": false,
          "truly_above": false
        },
        {
          "team": "Maple",
          "k": 28,
          "best": 62.0155,
          "z": 3.19,
          "p_naive": 0.000709,
          "p_plug_in": 0.0197,
          "p_pivot": 0.107,
          "above_baseline_holm": false,
          "truly_above": false
        },
        {
          "team": "Hazel",
          "k": 22,
          "best": 61.879,
          "z": 2.98,
          "p_naive": 0.00142,
          "p_plug_in": 0.0308,
          "p_pivot": 0.12,
          "above_baseline_holm": false,
          "truly_above": false
        },
        {
          "team": "Juniper",
          "k": 39,
          "best": 62.0252,
          "z": 3.21,
          "p_naive": 0.000674,
          "p_plug_in": 0.026,
          "p_pivot": 0.131,
          "above_baseline_holm": false,
          "truly_above": false
        },
        {
          "team": "Fern",
          "k": 20,
          "best": 61.6541,
          "z": 2.65,
          "p_naive": 0.00408,
          "p_plug_in": 0.0786,
          "p_pivot": 0.189,
          "above_baseline_holm": false,
          "truly_above": false
        },
        {
          "team": "Kelp",
          "k": 32,
          "best": 61.722,
          "z": 2.75,
          "p_naive": 0.003,
          "p_plug_in": 0.0917,
          "p_pivot": 0.22,
          "above_baseline_holm": false,
          "truly_above": false
        },
        {
          "team": "Iris",
          "k": 20,
          "best": 61.4844,
          "z": 2.39,
          "p_naive": 0.00845,
          "p_plug_in": 0.156,
          "p_pivot": 0.272,
          "above_baseline_holm": false,
          "truly_above": false
        },
        {
          "team": "Larch",
          "k": 31,
          "best": 61.6027,
          "z": 2.57,
          "p_naive": 0.00512,
          "p_plug_in": 0.147,
          "p_pivot": 0.283,
          "above_baseline_holm": false,
          "truly_above": false
        },
        {
          "team": "Ginkgo",
          "k": 23,
          "best": 61.4073,
          "z": 2.27,
          "p_naive": 0.0115,
          "p_plug_in": 0.234,
          "p_pivot": 0.342,
          "above_baseline_holm": false,
          "truly_above": false
        },
        {
          "team": "Olive",
          "k": 14,
          "best": 61.1121,
          "z": 1.83,
          "p_naive": 0.0339,
          "p_plug_in": 0.383,
          "p_pivot": 0.445,
          "above_baseline_holm": false,
          "truly_above": false
        }
      ],
      "n_declared": {
        "naive": 16,
        "plug_in": 7,
        "pivot": 5
      },
      "n_truly_above": 5,
      "familywise_error_global_null": {
        "naive": 0.58,
        "plug_in": 0.223,
        "pivot": 0.033
      },
      "fwe_n_sim": 300
    }

## Reading the result
- Baseline replicates: mean 59.9019, scorer sd 0.6624 from 12 replicates. 5 of the 16 invented teams are truly above baseline (`truly_above`), 11 are equal to it.
- Naive test with Holm declares all 16 above baseline. The plug-in test declares 7. The pivot test declares 5, and they are exactly the five that are truly above.
- `Poppy` (k = 39, best 62.5369, z 3.98): naive p = 3.48e-05, plug-in p = 0.00135, pivot p = 0.0412. Holm at the 6th-smallest p requires 0.05/11, so it is not declared. A best 4 sd above the baseline after 39 tries is what chance produces.
- Under the global null (no team above baseline), Holm over naive p-values declares at least one team in 58% of simulated boards, plug-in in 22.3% and pivot in 3.3% (300 simulations; the target is 5%).
- The five declared teams have p-values between 5e-05 and 0.0019. The decision is clear for them.

## Use it on your own predictions
    import numpy as np
    from tool import PivotNull, pvalues, holm
    # reps: scores from rescoring the baseline file r times; best, k: per-team arrays
    null = PivotNull(len(reps), n_sim=20000, seed=0)
    z, p_naive, p_plug, p_pivot = pvalues(best, k, reps, null)
    above = holm(p_pivot, 0.05)

`k` is each team's number of scored submissions, which has to be known (a board that hides it cannot support this test). Replicate scores of the baseline come from the organisers or from the scorer if it is run locally; check the official rules page for what is published.

## Limits
- Assumes Gaussian scorer noise, the same for all submissions, and equal quality across a team's submissions under H0.
- Replicates of the baseline estimate scorer noise; if the scorer noise differs for other kinds of files, the test is off.
- Holm controls family-wise error across the listed teams, not false discoveries in general. It lacks power against small real gains.
- "Above baseline" is a statement about this metric aggregate on this scorer, not about biology.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
