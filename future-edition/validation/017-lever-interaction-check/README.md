# Toolkit 017 — Do separately measured improvements add up? A factorial check

**Area:** Local validation and score prediction · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Each of several improvements to a file may gain a few points on its own, but if they fix the same underlying error their gains overlap, and the sum of the single gains overstates what the combination delivers. This item runs a full 2^k factorial on a local proxy and reports the sum of single gains, the measured gain with everything on, the pairwise interactions and the best subset.

## Why it matters for the next edition
A write-up that says "base 70, plus 6.5 for lever A, plus 5.9 for lever B..." makes a claim about the combination that nobody tested. Local scoring is cheap, so the factorial can be run before any number is quoted or any file is chosen.

## What the tool does
- `factorial_design(k)` gives all 2^k on/off settings; `additivity_report(score_fn, k)` evaluates `score_fn` on each and reports base, single gains, their sum, the all-on gain, the overestimate, the best subset and the pairwise interactions (`fit_effects`, least squares on 1, `z_i`, `z_i z_j`).
- Quadratic model for the demo: `score(z) = 100 - c ||e - sum_i z_i d_i||^2`, where `e` is the file's error and `d_i` is what lever `i` removes. Then exactly `main_i = 2c e.d_i - c ||d_i||^2` and `interaction_ij = -2c d_i.d_j`; levers with overlapping directions (`d_i.d_j > 0`) are sub-additive.
- Demo: 4 levers, base score 70, overlap 0.5, with and without proxy noise sd 0.5.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/017-lever-interaction-check/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "levers": 4,
      "noise_free": {
        "base": 70.0,
        "individual_gains": [
          6.465,
          5.878,
          6.036,
          6.437
        ],
        "sum_of_individual_gains": 24.816,
        "measured_all_on_gain": 19.848,
        "overestimate_if_summed": 4.968,
        "best_subset": [
          1,
          1,
          1,
          1
        ],
        "best_subset_gain": 19.848,
        "pairwise_interactions": [
          [
            0.0,
            -0.827,
            -0.686,
            -1.081
          ],
          [
            -0.827,
            0.0,
            -0.725,
            -0.916
          ],
          [
            -0.686,
            -0.725,
            0.0,
            -0.733
          ],
          [
            -1.081,
            -0.916,
            -0.733,
            0.0
          ]
        ]
      },
      "with_proxy_noise_sd_0.5": {
        "sum_of_individual_gains": 21.329,
        "measured_all_on_gain": 19.107,
        "best_subset": [
          1,
          1,
          1,
          1
        ]
      }
    }

## Reading the result
- The four single gains are 6.47, 5.88, 6.04 and 6.44, summing to 24.82. All four together gain 19.85, so the sum overstates by 4.97 points (25%).
- The six pairwise interactions are all negative, between -0.69 and -1.08, and they add to -4.97. For this model the overestimate equals the sum of the pairwise interactions, since there are no higher terms.
- The best subset is all four levers, but with a gain far below 24.8. If the interactions had been more negative, the best subset would leave some levers off.
- With proxy noise sd 0.5 the same world gives a sum of single gains of 21.33 and an all-on gain of 19.11, so the apparent overestimate is 2.22 instead of 4.97. The base score enters every single gain, so noise in it is counted four times in the sum. One noisy factorial can understate overlap.

## Use it on your own predictions
    from tool import factorial_design, additivity_report, fit_effects
    def score_fn(z):             # z: 0/1 vector of length k; return the local proxy score of the file built with those levers
        return my_local_score(build_file(z))
    rep = additivity_report(score_fn, k)
    rep["sum_of_individual_gains"], rep["measured_all_on_gain"], rep["best_subset"], rep["pairwise_interactions"]
k = 5 needs 32 builds and k = 6 needs 64. To reduce proxy noise, average several evaluations per setting.

## Limits
- The check is on the local proxy. If the proxy does not see an interaction that the real board does, it will not show here.
- A full factorial grows as 2^k. For many levers, test pairs or a fractional design.
- `fit_effects` has no three-way terms; if three levers interact, the pairwise numbers are an approximation (the measured all-on gain is still exact).
- The quadratic model is one convenient case of overlap. Real levers can also interact positively.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
