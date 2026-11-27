# Toolkit 152 — Which interval to report from 3 to 8 seeds? A coverage harness

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Reruns of a stochastic method are expensive, so people report three to five of them with some kind of error bar. At that size the normal-z interval and the percentile bootstrap undercover badly, and a min-max range covers the mean only `1 - 2^(1-n)` of the time. This item measures the actual coverage of any interval procedure by simulation and shows that the Student t interval is the one that holds up for small n when the noise is roughly symmetric.

## Why it matters for the next edition
Seed-to-seed spread decides whether two methods or two settings can be told apart, and the number of reruns a participant can afford is small. An error bar from a procedure that covers 76% of the time when called 95% gives false confidence in a gap. The harness takes any interval function and any noise sampler, so participants can check the procedure they use on a noise shape like their own.

## What the tool does
`coverage(ci_fn, sampler, true_mean, n, reps, rng)` draws `reps` samples of size `n`, builds the interval from each and returns the fraction that contain the true mean and the mean width. Interval functions: `z_interval` (mean ± 1.96 SE), `t_interval` (mean ± `t_crit(level, n-1)` SE), `percentile_bootstrap` (500 resamples) and `min_max`. `t_crit` inverts the Student t distribution by bisection on an incomplete-beta implementation. For symmetric continuous noise the min-max range misses the mean only if all `n` values fall on one side, so its coverage is `1 - 2 * 0.5^n`.

Noise samplers are a normal and a right-skewed lognormal (sigma 0.8, centred to mean 0). 1500 replicates per cell.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/152-small-n-interval-coverage/tool.py --seed 7

## Reference output (seed 7)
    {
      "nominal": 0.95,
      "reps": 1500,
      "coverage": {
        "normal": {
          "z_interval": {
            "3": 0.8147,
            "5": 0.87,
            "8": 0.9,
            "20": 0.9307
          },
          "t_interval": {
            "3": 0.9553,
            "5": 0.9447,
            "8": 0.946,
            "20": 0.9487
          },
          "percentile_bootstrap": {
            "3": 0.756,
            "5": 0.8433,
            "8": 0.8933,
            "20": 0.93
          },
          "min_max_range": {
            "3": 0.758,
            "5": 0.95,
            "8": 0.99,
            "20": 1.0
          }
        },
        "right_skewed_lognormal": {
          "z_interval": {
            "3": 0.728,
            "5": 0.788,
            "8": 0.814,
            "20": 0.8753
          },
          "t_interval": {
            "3": 0.8827,
            "5": 0.868,
            "8": 0.8747,
            "20": 0.91
          },
          "percentile_bootstrap": {
            "3": 0.674,
            "5": 0.754,
            "8": 0.82,
            "20": 0.8767
          },
          "min_max_range": {
            "3": 0.6753,
            "5": 0.88,
            "8": 0.9653,
            "20": 0.9987
          }
        }
      },
      "t_crit_95": {
        "3": 4.303,
        "5": 2.776,
        "8": 2.365,
        "20": 2.093
      }
    }

## Reading the result
The standard error of a coverage near 0.95 from 1500 replicates is about 0.006.
- Normal noise, n = 3: the t interval covers 0.9553, the z interval 0.8147, the percentile bootstrap 0.756 and min-max 0.758 (theory 0.75). The t critical value at n = 3 is 4.303 against 1.96 for z, which is why the z interval is too narrow.
- Normal noise, larger n: t stays near 0.95 at 5, 8 and 20 seeds (0.9447, 0.946, 0.9487). z and the bootstrap climb slowly and are still at 0.93 at n = 20. Min-max coverage at n = 5 is 0.95 and at n = 8 it is 0.99, but only because the range is wide: it is not an interval with a chosen level.
- Skewed noise: no procedure reaches 95% at small n. The t interval covers 0.8827 at n = 3, 0.868 at n = 5 and 0.91 at n = 20; z and the bootstrap are lower still (0.728 and 0.674 at n = 3). The t interval is the best of the four, but it is not valid for skewed noise.
- So for a handful of seeds: report the t interval, report the n, and do not expect it to be right if the noise is skewed.

## Use it on your own predictions
    from tool import coverage, t_interval, t_crit
    cov, width = coverage(t_interval, lambda rng, n: my_noise_sampler(rng, n), 0.0, n=5, reps=2000,
                          rng=np.random.default_rng(0))
    lo, hi = t_interval(np.asarray(scores))      # the interval you would report
`sampler(rng, n)` must return `n` draws centred so that the true mean is the value you pass. Plug in noise with the skew and tail weight you see in your seeds.

## Limits
- The harness covers the mean of one method's scores across seeds. Intervals for differences between methods should use the paired analysis in item 150.
- Coverage is for independent, identically distributed seed noise. If seeds share structure, the effective n is smaller.
- Two noise shapes are shown. The skewed case is a mild one (lognormal sigma 0.8); heavier skew is worse.
- The percentile bootstrap uses 500 resamples; more resamples do not fix the undercoverage, which comes from small n.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
