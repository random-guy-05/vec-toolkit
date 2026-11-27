# Toolkit 154 — The accept-if-better ratchet: tuning against a noisy score

**Area:** Statistics and experimental design · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

"Try a tweak, keep it if the score went up" compares a fresh noisy score with the best noisy score seen so far. The stored best is a maximum of noisy draws, so it is biased upward, and the loop keeps tweaks for their luck. The reported gain is large and the true gain is near zero. This item simulates four acceptance rules on a problem where the true quality is known.

## Why it matters for the next edition
Participants tune against noisy proxies with a limited number of scored submissions, and each decision is made by comparing one noisy score against another. When the evaluation noise is larger than the typical effect of a tweak, which is common for small changes to a method, accepting on a single comparison reports progress that is not there, and it cannot be re-measured later. Deciding how many evaluations to spend per comparison, and what margin to demand, is a design choice that can be made before starting.

## What the tool does
`simulate_tuning(rng, policy, n_iter=40, noise_sd=0.5, prop_mean=-0.05, prop_sd=0.15, repeats=4, margin_sd=1.0)` starts at true quality 0. Each iteration proposes a candidate whose true quality is the current plus `N(prop_mean, prop_sd)` (most tweaks are slightly harmful), and an evaluation returns quality plus `N(0, noise_sd)`. Policies:
- `naive_ratchet`: accept if the candidate's evaluation beats the best evaluation seen so far.
- `reevaluate_incumbent`: accept if the candidate beats a fresh evaluation of the incumbent.
- `margin`: as above, but the gap must exceed `margin_sd * noise_sd * sqrt(2)`.
- `averaged`: compare means of `repeats` evaluations of each.

The reported gain is the last accepted evaluation minus the first evaluation of the start point. `summarise` averages over 300 runs and returns the mean reported gain, mean true gain, their difference (`overstatement`), the fraction of runs with a negative true gain and evaluations per run.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/154-noisy-hill-climb-ratchet/tool.py --seed 7

## Reference output (seed 7)
    {
      "setting": {
        "iterations": 40,
        "eval_noise_sd": 0.5,
        "proposal_effect": "N(-0.05, 0.15)",
        "runs": 300
      },
      "policies": {
        "naive_ratchet": {
          "mean_reported_gain": 1.1391,
          "mean_true_gain": 0.0212,
          "overstatement": 1.1179,
          "p_true_gain_negative": 0.4933,
          "evals_per_run": 41.0
        },
        "reevaluate_incumbent": {
          "mean_reported_gain": -0.1115,
          "mean_true_gain": -0.4257,
          "overstatement": 0.3142,
          "p_true_gain_negative": 0.7533,
          "evals_per_run": 81.0
        },
        "margin": {
          "mean_reported_gain": 0.4993,
          "mean_true_gain": 0.0094,
          "overstatement": 0.4899,
          "p_true_gain_negative": 0.4767,
          "evals_per_run": 81.0
        },
        "averaged": {
          "mean_reported_gain": 0.2547,
          "mean_true_gain": 0.0488,
          "overstatement": 0.2059,
          "p_true_gain_negative": 0.4667,
          "evals_per_run": 321.0
        }
      },
      "good_proposals_mean_+0.05": {
        "naive_ratchet": {
          "mean_reported_gain": 1.4881,
          "mean_true_gain": 0.4424
        },
        "reevaluate_incumbent": {
          "mean_reported_gain": 1.8105,
          "mean_true_gain": 1.5296
        },
        "margin": {
          "mean_reported_gain": 1.114,
          "mean_true_gain": 0.6365
        },
        "averaged": {
          "mean_reported_gain": 2.1993,
          "mean_true_gain": 2.088
        }
      }
    }

## Reading the result
Most proposals are harmful (mean -0.05), so the true gain should be about zero or negative.
- `naive_ratchet`: reports a mean gain of 1.14 while the mean true gain is 0.02. The overstatement is 1.12, with 41 evaluations per run. The best-so-far acts as a high-water mark of noise; it accepts rarely, so true quality barely moves.
- `reevaluate_incumbent`: reports -0.11 but the true gain is -0.43, and 75% of runs end worse than they started. The comparison noise (sd 0.71 for a difference) is far larger than the proposal effects (sd 0.15), so acceptance is close to a coin flip and the quality drifts down. Its report is less inflated (overstatement 0.31) but the method is worse than the ratchet at preserving quality. A fairer-looking report does not mean a better outcome.
- `margin` reports 0.50 and the true gain is 0.01. It protects quality like the ratchet while using 81 evaluations per run, but still overstates by 0.49.
- `averaged` (321 evaluations per run) overstates least (0.21) and has the best true gain (0.05) in this setting.
- When proposals are good on average (+0.05), the ratchet reports 1.49 and delivers 0.44. Re-evaluation, margin and averaging deliver 1.53, 0.64 and 2.09. The ratchet leaves value on the table in addition to overstating it.
- The policies use different numbers of evaluations (41 to 321), so the comparison is not at equal cost.

## Use it on your own predictions
    from tool import simulate_tuning, summarise
    summarise(np.random.default_rng(0), "averaged", runs=300, noise_sd=0.3, prop_sd=0.1, n_iter=30)
Set `noise_sd` to the seed-to-seed or proxy-to-truth spread of your score, `prop_sd` to the size of change a typical tweak makes, and see what an acceptance rule would report against what it would deliver. The decision rule worth keeping is to re-measure the final candidate with fresh evaluations that were not used to select it.

## Limits
- The proposals are independent draws around the current quality, with no search strategy and no structure. Real tuning has directional moves.
- Evaluation noise is Gaussian with constant sd and independent across evaluations. A fixed proxy or a fixed truth has bias that repetition cannot average out, so these results describe noise only.
- The reported gain is defined by the last accepted score. Other reporting conventions differ in the size of the overstatement.
- The numbers depend strongly on `noise_sd` relative to `prop_sd`; the table is one setting.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
