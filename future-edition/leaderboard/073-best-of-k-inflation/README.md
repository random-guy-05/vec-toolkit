# Toolkit 073 — A team's best row is inflated by how many times it submitted

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A board that shows each team's best of its submissions rewards volume. With submission-to-submission noise, the expected maximum of k equal-quality files rises with k. This item computes how much, estimates the noise from within-team spread, subtracts the expected inflation and checks the result on synthetic teams of known quality. Teams are invented.

## Why it matters for the next edition
Boards that report a best-of-k score cannot separate a better method from more draws. If per-submission noise comes from the scorer (cell sampling, random seeds) the effect can be a point or more, which is the size of many gaps between ranks. Organisers can cap submissions, average replicate scores, or publish the correction; participants can read the board knowing it favours high k.

## What the tool does
For iid Gaussian noise with sd `sigma`, the expected best of k equal-quality submissions is `mu + sigma * e_k`, where

`e_k = E[max of k standard normals] = integral x * k * phi(x) * Phi(x)^(k-1) dx`

(`e_1 = 0`, `e_2 = 1/sqrt(pi)`). `expected_max_normal(k)` integrates this numerically. `pooled_sd` estimates `sigma` from teams with at least two submissions, and the adjusted score is `best - sd * e_k`. On the synthetic field the true quality `mu` is known, so the raw and adjusted orders can be compared with the truth.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/073-best-of-k-inflation/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "sigma_true": 1.5,
      "sigma_pooled_estimate": 1.323,
      "e_k_examples": {
        "1": 0.0,
        "2": 0.5642,
        "5": 1.163,
        "10": 1.5388,
        "30": 2.0428,
        "60": 2.3193
      },
      "table": [
        {
          "team": "Birch",
          "k": 57,
          "best": 73.8153,
          "adjusted": 70.7725,
          "true_mu": 70.4481
        },
        {
          "team": "Hazel",
          "k": 8,
          "best": 73.2802,
          "adjusted": 71.3966,
          "true_mu": 72.0103
        },
        {
          "team": "Maple",
          "k": 8,
          "best": 72.9766,
          "adjusted": 71.093,
          "true_mu": 70.1581
        },
        {
          "team": "Larch",
          "k": 8,
          "best": 72.8078,
          "adjusted": 70.9242,
          "true_mu": 70.5353
        },
        {
          "team": "Kelp",
          "k": 13,
          "best": 72.4995,
          "adjusted": 70.2925,
          "true_mu": 70.7348
        },
        {
          "team": "Rowan",
          "k": 2,
          "best": 72.3513,
          "adjusted": 71.6048,
          "true_mu": 69.3136
        },
        {
          "team": "Aster",
          "k": 13,
          "best": 72.0401,
          "adjusted": 69.8331,
          "true_mu": 70.0018
        },
        {
          "team": "Juniper",
          "k": 43,
          "best": 71.5504,
          "adjusted": 68.6532,
          "true_mu": 69.0693
        },
        {
          "team": "Poppy",
          "k": 2,
          "best": 71.4319,
          "adjusted": 70.6854,
          "true_mu": 71.043
        },
        {
          "team": "Iris",
          "k": 7,
          "best": 71.4243,
          "adjusted": 69.6352,
          "true_mu": 69.2617
        },
        {
          "team": "Elm",
          "k": 12,
          "best": 70.7761,
          "adjusted": 68.6204,
          "true_mu": 69.318
        },
        {
          "team": "Ginkgo",
          "k": 1,
          "best": 69.9123,
          "adjusted": 69.9123,
          "true_mu": 70.0902
        },
        {
          "team": "Cedar",
          "k": 2,
          "best": 69.8969,
          "adjusted": 69.1504,
          "true_mu": 69.5888
        },
        {
          "team": "Nettle",
          "k": 3,
          "best": 69.8639,
          "adjusted": 68.7442,
          "true_mu": 68.6043
        },
        {
          "team": "Dahlia",
          "k": 2,
          "best": 69.4036,
          "adjusted": 68.6571,
          "true_mu": 68.6641
        },
        {
          "team": "Quince",
          "k": 17,
          "best": 68.7422,
          "adjusted": 66.3686,
          "true_mu": 67.9837
        },
        {
          "team": "Fern",
          "k": 1,
          "best": 67.626,
          "adjusted": 67.626,
          "true_mu": 68.5125
        },
        {
          "team": "Olive",
          "k": 1,
          "best": 66.7912,
          "adjusted": 66.7912,
          "true_mu": 69.9561
        }
      ],
      "kendall_tau_vs_truth": {
        "raw_best": 0.503,
        "adjusted": 0.556
      },
      "mean_abs_error_vs_truth": {
        "raw_best": 1.686,
        "adjusted": 0.747
      },
      "corr_k_with_best_minus_truth": 0.513
    }

## Reading the result
- `e_k` grows slowly: 0.5642 for k = 2, 1.163 for 5, 1.5388 for 10, 2.0428 for 30 and 2.3193 for 60. With a noise sd of about 1.3 to 1.5, a team with 60 submissions starts about 3 points ahead of a team with 1.
- The pooled noise estimate is 1.323 against a true 1.5.
- The top row `Birch` has k = 57 and a best of 73.8153. Its adjusted score is 70.7725 and its true quality 70.4481. `Hazel` (k = 8, best 73.2802, adjusted 71.3966) has the highest true quality, 72.0103, and rises to the top of the adjusted order.
- The correlation between k and the error `best - truth` is 0.513: teams that submitted more are overestimated more.
- Rank agreement with the truth improves from tau 0.503 to 0.556, and the mean absolute error falls from 1.686 to 0.747.
- Singletons (`Ginkgo`, `Fern`, `Olive`; k = 1) are unchanged, and they carry the full noise: `Olive` is 3.2 points below its true quality.

## Use it on your own predictions
    import numpy as np
    from tool import expected_max_normal, pooled_sd
    # subs: list of arrays, each team's submission scores
    sd = pooled_sd(subs)
    adjusted = [s.max() - sd * expected_max_normal(len(s)) for s in subs]

Per-submission noise has to come from somewhere: use replicate scores of the same file if the board gives them, otherwise within-team spread (which includes real changes between submissions and so overstates noise).

## Limits
- Gaussian iid noise and equal quality across a team's submissions. Improving teams have within-team spread from progress, not noise, which biases the estimate of sigma upwards and the correction too far down.
- Only the selection effect is corrected. A team whose best is a lucky draw still carries the draw.
- It does not know about submission caps or the aggregation the board uses.
- The adjusted score is for ranking comparison, not a published score.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
