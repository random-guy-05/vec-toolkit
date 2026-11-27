# Toolkit 012 — Choosing K final files when their real scores are correlated

**Area:** Local validation and score prediction · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When a rule counts the best of K designated final files, the top K by expected score is not the best choice if they are near-duplicates: if one disappoints, so does the other. This item chooses the set that maximises the expected maximum, using a covariance built from shared method components.

## Why it matters for the next edition
Some editions may let teams designate more than one final. Variants of one method share errors (the same tempo assumption, the same cell-type mix), so their real scores are highly correlated. The expected maximum rewards a second file that fails in a different way.

## What the tool does
- Candidates have a mean `mu` and covariance `cov = L L' + diag(idio^2)` from loadings on three method-family components (invented numbers).
- For `K = 2`, Clark's formula is exact for normals: `E[max(X1, X2)] = mu1 Phi(a) + mu2 Phi(-a) + theta phi(a)`, `theta = sqrt(s1^2 + s2^2 - 2 rho s1 s2)`, `a = (mu1 - mu2)/theta` (`clark_emax2`).
- For any `K`, `best_subset` enumerates all subsets and estimates `E[max]` by Monte Carlo with the same standard normals for every subset (`emax_mc`).
- The CLI compares the top K by mean with the best subset.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/012-final-pick-portfolio/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "K": 2,
      "candidates": [
        {
          "name": "A_v3",
          "mean": 74.0,
          "sd": 2.0396
        },
        {
          "name": "A_v3_tweak",
          "mean": 73.9,
          "sd": 2.0396
        },
        {
          "name": "A_v2",
          "mean": 73.0,
          "sd": 1.8974
        },
        {
          "name": "B_v1",
          "mean": 72.8,
          "sd": 2.2804
        },
        {
          "name": "C_v1",
          "mean": 71.5,
          "sd": 2.571
        },
        {
          "name": "A_B_blend",
          "mean": 73.3,
          "sd": 1.7692
        }
      ],
      "corr_top2": 0.9615,
      "top_k_by_mean": {
        "files": [
          "A_v3",
          "A_v3_tweak"
        ],
        "expected_best": 74.1798,
        "clark_exact": 74.1792
      },
      "best_portfolio": {
        "files": [
          "A_v3",
          "B_v1"
        ],
        "expected_best": 74.7088,
        "clark_exact": 74.7132
      },
      "single_best_mean": 74.0
    }

## Reading the result
- The six invented candidates have means 71.5 to 74.0 and standard deviations 1.8 to 2.6. The top two by mean are `A_v3` (74.0) and `A_v3_tweak` (73.9), with correlation 0.96.
- That pair has expected best 74.18 (Monte Carlo 74.1798, Clark 74.1792), only 0.18 above the single best mean of 74.0.
- The best pair is `A_v3` with `B_v1`, which has a lower mean (72.8) but shares nothing with the A family: expected best 74.71 (Clark 74.7132). It gains 0.53 over the top-two choice. The Monte Carlo and Clark values agree to 0.005, which checks the simulation.
- The gain is small in absolute terms. A hedge across families matters more when the family means are close and the error in each is large.

## Use it on your own predictions
    from tool import clark_emax2, emax_mc, best_subset
    Z = np.random.default_rng(0).standard_normal((100000, n_candidates))
    idx, value = best_subset(mu, cov, K, Z)          # mu: (n,) means; cov: (n, n) covariance of real scores
    clark_emax2(mu_i, mu_j, sd_i, sd_j, rho)         # exact for K = 2
The hard part is `cov`. Build it from the shared parts of your candidates (the same family, the same external data, the same tempo guess); do not estimate it from a few anchors. `build_candidates` shows one way, with three family components plus per-file noise.

## Limits
- The covariance is invented. If your candidates are more or less correlated than assumed, the choice changes.
- Normality of real scores is assumed. Heavy tails or a single failure mode (a bug that breaks every variant of a family) are not captured.
- Assumes the rule counts the best of the designated finals. Check the real rule before using it.
- Enumerating subsets is exponential; fine for about 20 candidates and K up to 4.
- Monte Carlo error is about 0.005 at 100,000 draws; differences smaller than that are not meaningful.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
