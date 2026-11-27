# Toolkit 156 — Peeking after every seed: how much it inflates false positives, and boundaries that allow it

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Running one more seed, checking the test, and stopping as soon as p < 0.05 pushes the false-positive rate far above 5%. Group-sequential designs fix this with a stricter boundary at each look, chosen so the probability of ever crossing it under the null is the nominal level. This item calibrates Pocock (constant) and O'Brien–Fleming boundaries by simulation for any schedule of looks, and compares error, power and the average number of seeds used.

## Why it matters for the next edition
Comparing two methods by adding seeds until the difference looks significant is natural when each run is expensive and the budget is limited. It is also an optional-stopping design, and the usual 1.96 threshold no longer means 5%. Planned boundaries make stopping early legitimate: when the effect is large you stop sooner, and when there is none you still keep the error rate.

## What the tool does
After seed `n_k` the standardised statistic is `z_k = sum(d_1..d_{n_k}) / (sigma sqrt(n_k))`, where `d_i` is the per-seed score difference and `sigma` is its known SD (for example from a pilot). A design stops and rejects at the first look with `|z_k| >= b_k`. `calibrate(looks, kind, alpha)` finds, by simulating many null paths, the constant `c` such that the chance of ever crossing is `alpha`, for boundaries `b_k = c` (Pocock) or `b_k = c * sqrt(n_K / n_k)` (O'Brien–Fleming, strict early and close to 1.96 at the end). `compare` evaluates five designs on the same paths: naive peeking at 1.96 every look, a single look at the end, Bonferroni over the looks, Pocock and O'Brien–Fleming.

The demo looks after every seed from 3 to 30 (28 looks) with `effect` in units of the SD of the per-seed difference.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/156-sequential-peeking-boundaries/tool.py --seed 7

## Reference output (seed 7)
    {
      "looks": "after every seed from 3 to 30 (28 looks)",
      "boundaries_z": {
        "pocock_constant": 2.6763,
        "obrien_fleming_final": 2.1398,
        "obrien_fleming_first_look": 6.7666
      },
      "no_effect": {
        "naive_peek_every_look": {
          "reject_rate": 0.2409,
          "mean_seeds_used": 25.2379
        },
        "single_look_at_end": {
          "reject_rate": 0.0496,
          "mean_seeds_used": 30.0
        },
        "bonferroni_over_looks": {
          "reject_rate": 0.0143,
          "mean_seeds_used": 29.7389
        },
        "pocock": {
          "reject_rate": 0.0488,
          "mean_seeds_used": 29.082
        },
        "obrien_fleming": {
          "reject_rate": 0.0498,
          "mean_seeds_used": 29.6803
        }
      },
      "effect_0.5_sd": {
        "naive_peek_every_look": {
          "reject_rate": 0.8677,
          "mean_seeds_used": 13.8864
        },
        "single_look_at_end": {
          "reject_rate": 0.7786,
          "mean_seeds_used": 30.0
        },
        "bonferroni_over_looks": {
          "reject_rate": 0.4437,
          "mean_seeds_used": 24.5358
        },
        "pocock": {
          "reject_rate": 0.6324,
          "mean_seeds_used": 20.8928
        },
        "obrien_fleming": {
          "reject_rate": 0.7598,
          "mean_seeds_used": 22.8212
        }
      }
    }

## Reading the result
- Naive peeking at 1.96 after each of 28 looks rejects a true null 24.1% of the time, nearly five times 5%.
- With 28 looks, the calibrated Pocock boundary is 2.68 at every look; the O'Brien–Fleming boundary is 2.14 at the final look and 6.77 at the first (3 seeds), which means it practically never stops that early.
- Pocock holds the null rate at 4.88% and O'Brien–Fleming at 4.98% (20000 simulated paths, so the standard error is about 0.15 percentage points). A single look at the end gives 4.96%. Bonferroni over the 28 looks gives 1.43%, valid but wasteful, because consecutive looks use mostly the same data and are strongly correlated.
- With a true effect of 0.5 per-seed SDs: naive peeking rejects 86.8% and uses 13.9 seeds on average, but its error rate under no effect is 24%, so that power is not comparable. Among valid designs, a single look at 30 seeds has power 77.9% and always uses 30 seeds. O'Brien–Fleming has 76.0% power and uses 22.8 seeds on average. Pocock has 63.2% power with 20.9 seeds. Bonferroni has 44.4%.
- O'Brien–Fleming gives up about two points of power to save about seven seeds on average; Pocock gives up about fifteen points to save about nine.

## Use it on your own predictions
    from tool import calibrate, boundary_shape, z_paths, run_design
    looks = [4, 8, 12, 16, 20]
    c = calibrate(looks, "obrien_fleming", alpha=0.05, n_sims=200000)
    bounds = c * boundary_shape(looks, "obrien_fleming")
Compute `z_k` from your running per-seed differences with a fixed `sigma` from a pilot, and stop at the first look where `|z_k| >= bounds[k]`. Fix the looks and the boundary before the first seed is run.

## Limits
- Assumes a known per-seed SD and normal differences. With an estimated SD, early looks with few seeds need t-based boundaries; the z boundaries here are too lenient at n = 3.
- Boundaries are simulation quantiles with 40,000 paths by default, accurate to a couple of hundredths in z. Raise `n_sims` if the boundary matters.
- Stopping early gives a biased estimate of the effect size (it tends to be too large); the test is valid, the point estimate needs care.
- Looks must be planned. Deciding to peek after seeing the data is outside this analysis.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
