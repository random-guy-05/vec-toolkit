# Toolkit 150 — Comparing two methods across the same seeds: paired tests and how many seeds you need

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When two methods are scored on the same set of truths, seeds, held-out stages or specimens, most of the variation in a score is shared difficulty. An unpaired test leaves that variance in the denominator and cannot see small gains. A paired test works on the per-seed difference and removes it. This item gives a paired t interval, an exact sign-flip test, an unpaired Welch test for contrast, and a calculator for the number of seeds each design needs.

## Why it matters for the next edition
Participants decide between candidate methods using a handful of reruns or held-out splits, and the leaderboard offers only a few scored submissions. Whether a 0.5-point difference is real depends on how many paired comparisons you have and how large the spread of the per-seed difference is, not on the spread of the scores. This item turns that into a number of runs to budget before starting.

## What the tool does
`paired_t(a, b, level=0.95)` computes `d = b - a`, the mean difference, its t-based confidence interval and the p-value. `sign_flip_p(a, b)` is the paired permutation test that flips the sign of each difference: exact over all `2^n` sign patterns for `n <= 16`, Monte Carlo with the +1 rule above that. `welch_p(a, b)` is the unpaired test.

`seeds_needed(delta, sd, alpha=0.05, power=0.8, paired=True)` returns the smallest `n` with `(t_{alpha/2, df} + t_{beta, df}) * se <= delta`, where `se = sd / sqrt(n)` for the paired case (`sd` is the SD of the per-seed difference) and `se = sd * sqrt(2/n)` for the unpaired case (`sd` is the SD of one method's scores, `n` is runs per method). It uses central t quantiles, a common approximation that is slightly optimistic compared with the noncentral t.

`simulate_scores` generates `score = base + difficulty[seed] + gain * (method B) + noise`, with difficulty sd 2.0, noise sd 0.4, 8 seeds and a true gain of 0.5.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/150-paired-seed-comparison/tool.py --seed 7

## Reference output (seed 7)
    {
      "setting": {
        "seeds": 8,
        "difficulty_sd": 2.0,
        "noise_sd": 0.4,
        "true_gain": 0.5
      },
      "one_experiment": {
        "corr_A_B": 0.9667,
        "paired_mean_diff": 0.118,
        "paired_ci95": [
          -0.2366,
          0.4726
        ],
        "paired_t_p": 0.4573,
        "sign_flip_exact_p": 0.4297,
        "unpaired_welch_p": 0.8863
      },
      "power_over_sims": {
        "paired_t": 0.585,
        "sign_flip": 0.565,
        "unpaired_welch": 0.0
      },
      "seeds_needed_for_80pct_power": {
        "paired": 13,
        "unpaired_per_method": 263
      }
    }

## Reading the result
- Scores of A and B are correlated at 0.9667 across seeds, because difficulty is shared.
- In the one experiment shown, the paired mean difference is 0.118 with a 95% interval of -0.237 to 0.473 and p = 0.457; the exact sign-flip p is 0.430. The true gain is 0.5. This draw happened to give a small estimate, and its interval (upper end 0.473) just misses the true value; with 8 seeds the interval is wide, and about 1 in 20 intervals miss. The unpaired Welch p is 0.886.
- Over 400 simulated experiments with the same 8 seeds, the paired t test detects the real gain 58.5% of the time and the sign-flip test 56.5%. The unpaired Welch test never does (0.0). It is not just low power. The Welch standard error treats the large shared difficulty as independent noise in the two means, so its denominator is far too large for a quantity that, in this design, barely varies.
- With a gain of 0.5 and per-seed difference SD of `sqrt(2) * 0.4 = 0.566`, 80% power needs 13 paired seeds. The unpaired design with the same data-generating process needs 263 runs per method (2.04 is the SD of a single method's scores), about twenty times more.

## Use it on your own predictions
    from tool import paired_t, sign_flip_p, seeds_needed
    r = paired_t(scores_a, scores_b)            # arrays aligned by seed / truth / specimen
    r["mean_diff"], r["ci"], r["p"]
    sign_flip_p(scores_a, scores_b)
    seeds_needed(delta=0.5, sd=diff.std(ddof=1))   # pilot estimate of the SD of the paired difference
The pairing must be real: the same seeds must mean the same truth sample, split or specimen for both methods. Estimate the SD of the paired difference from a pilot of a few seeds and treat it as uncertain.

## Limits
- Differences are assumed independent across seeds and roughly symmetric. With 8 or fewer seeds, normality cannot be checked.
- The gain is the same on every seed. If a method wins on some truths and loses on others, the paired mean hides that.
- `seeds_needed` depends on a plug-in SD that is itself uncertain at small n.
- Seeds are random draws of the method; they sample method randomness, not the truth, unless the truth also varies by seed.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
