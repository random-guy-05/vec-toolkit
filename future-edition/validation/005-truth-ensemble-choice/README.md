# Toolkit 005 — Choosing a candidate by expected score over plausible truths

**Area:** Local validation and score prediction · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

The hidden truth is uncertain: its tempo, composition and geometry are all unknown. A single local proxy truth is one guess, and a candidate that commits to that guess scores best on it and loses when the guess is off. This item scores every candidate against several plausible truths and picks by expected score.

## Why it matters for the next edition
Extrapolation and unseen-stage tasks have no released truth to check against. Teams must build a local stand-in, and different stand-ins disagree. Choosing between candidate files by their score over a set of stand-ins is a cheap hedge against any one of them being wrong.

## What the tool does
- `skill`: illustrative skill, `100 - 50 * ||c - t||^2 / ||floor - t||^2`. It is 100 at the truth and 50 at the floor file.
- `score_matrix`: `S[j, k]` for candidate `j` against truth `k`. `ensemble_summary`: mean, sd, worst and 10th percentile per candidate.
- `choose(S, rule)`: `"mean"` (highest expected score), `"worst"` (best worst case) or `"single"` (best on truth 0 only).
- `World`: truth = centre + `s` * tempo direction + noise, with `s ~ U(-1, 1)` unknown; candidates sit at tempo positions -0.8 to 0.8; the floor is off-axis.
- `regret_simulation`: 300 random worlds, regret = best real score minus the real score of the chosen file.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/005-truth-ensemble-choice/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "example_8_truths": [
        {
          "candidate_tempo_position": -0.8,
          "score_vs_truth0": 74.6078,
          "ensemble_mean": 88.5186,
          "ensemble_sd": 11.8475,
          "ensemble_worst": 66.7057
        },
        {
          "candidate_tempo_position": -0.4,
          "score_vs_truth0": 81.8225,
          "ensemble_mean": 91.3888,
          "ensemble_sd": 8.2071,
          "ensemble_worst": 75.5101
        },
        {
          "candidate_tempo_position": 0.0,
          "score_vs_truth0": 91.5631,
          "ensemble_mean": 93.0689,
          "ensemble_sd": 3.6928,
          "ensemble_worst": 88.3434
        },
        {
          "candidate_tempo_position": 0.4,
          "score_vs_truth0": 96.8585,
          "ensemble_mean": 88.5327,
          "ensemble_sd": 8.1434,
          "ensemble_worst": 75.6418
        },
        {
          "candidate_tempo_position": 0.8,
          "score_vs_truth0": 98.2826,
          "ensemble_mean": 82.6003,
          "ensemble_sd": 13.2473,
          "ensemble_worst": 64.1259
        }
      ],
      "chosen": {
        "single": 4,
        "mean": 2,
        "worst": 2
      },
      "mean_regret_over_300_worlds": {
        "mean": 3.3526,
        "worst": 3.4513,
        "single": 6.0823
      }
    }

## Reading the result
- Against truth 0 alone, the candidate at tempo +0.8 is best (98.28) and the central one is third (91.56). Averaged over 8 plausible truths the central candidate is best (93.07) and the +0.8 one is the worst (82.60).
- The central candidate also has the smallest spread (sd 3.69 against 13.25) and the best worst case (88.34 against 64.13).
- `chosen`: single picks index 4 (the +0.8 candidate), mean and worst both pick index 2.
- Mean regret over 300 worlds: 3.35 (mean rule), 3.45 (worst-case rule), 6.08 (single truth). Using several truths roughly halves the regret.

## Use it on your own predictions
    from tool import skill, score_matrix, ensemble_summary, choose
    S = score_matrix(candidates, truths, floor)   # lists of 1-D arrays; S[j, k]
    summ = ensemble_summary(S)                    # dict of arrays: mean, sd, worst, p10
    best = choose(S, "mean")
Replace `skill` with your own scorer if you have one; `score_matrix` calls `skill(candidate, truth, floor)`, so edit that function or build `S` yourself and pass it to `ensemble_summary` and `choose`. The truths should span your real uncertainty (different tempos, different compositions), not be noise-jittered copies of one guess.

## Limits
- The truths in the demo are drawn from the same family that defines the real truth. Real stand-ins can all share the same bias, and then the ensemble does not help.
- The skill function is a squared-error stand-in, not an official metric.
- Choosing the central candidate wins here because the truth is symmetric around the centre. If the truths are skewed, the mean rule moves with them, which is correct only if the skew is real.
- The ensemble mean favours safe files and cannot find a risky file with a real chance of a much higher score.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
