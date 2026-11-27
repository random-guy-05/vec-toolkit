# Toolkit 048 — A sanity suite of degenerate submissions that a scorer must not reward

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Before a scorer goes live, run a fixed set of degenerate files through it and check that each lands in an expected skill band. This item provides six such files and a runner that works with any scorer function, and shows a metric that rewards a zero-spread constant file next to one that does not.

## Why it matters for the next edition
Predictions at unseen stages and for perturbations are point clouds or profiles. A single metric that looks only at the mean, or only at precision, can score a degenerate file highly. A pre-release suite catches this class of problem for every task type and every edition, including after scorer changes.

## What the tool does
`degenerates(truth, prev, rng)` makes six files: truth copy, previous-stage copy, constant truth mean (all cells equal to the mean profile), gene-permuted truth, one cell repeated, and unrelated noise. `run_suite(scorer, truth, prev, rng)` converts each to a skill `50 + 50 (floor - err) / (floor - ceil)`, where floor is the previous-stage copy and ceiling is a split-half of truth, and checks the skill against `EXPECTATIONS`, a list of `(name, low, high)` bands. The demo runs two scorers: mean-profile correlation and energy distance.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/048-degenerate-submission-sanity-suite/tool.py --seed 7

## Reference output (seed 7)
    {
      "expected_bands": {
        "truth_copy": [
          95.0,
          null
        ],
        "previous_stage_copy": [
          45.0,
          55.0
        ],
        "constant_truth_mean": [
          null,
          75.0
        ],
        "gene_permuted_truth": [
          null,
          55.0
        ],
        "single_cell_repeated": [
          null,
          55.0
        ],
        "unrelated_noise": [
          null,
          50.0
        ]
      },
      "mean_profile_correlation": {
        "skill": {
          "truth_copy": 102.74,
          "previous_stage_copy": 50.0,
          "constant_truth_mean": 102.74,
          "gene_permuted_truth": -164.77,
          "single_cell_repeated": 23.85,
          "unrelated_noise": -126.46
        },
        "flagged": [
          "constant_truth_mean"
        ]
      },
      "energy_distance": {
        "skill": {
          "truth_copy": 111.03,
          "previous_stage_copy": 50.0,
          "constant_truth_mean": -211.47,
          "gene_permuted_truth": -77.11,
          "single_cell_repeated": -348.05,
          "unrelated_noise": -675.84
        },
        "flagged": []
      }
    }

## Reading the result
- Mean-profile correlation gives the constant-mean file a skill of 102.74, the same as the truth copy, and is flagged (`flagged: ["constant_truth_mean"]`). Its other degenerate files get low skills (single repeated cell 23.85, gene-permuted -164.77, noise -126.46).
- Energy distance gives the constant-mean file -211.47 and passes every band (`flagged: []`). The truth copy gets 111.03, above 100, because the ceiling is a split-half (see item 043).
- The previous-stage copy is exactly 50 by construction in both, so it checks the floor anchor, not the metric.

Mitigation for organisers: keep a degenerate-file suite as a regression gate for every scorer version (item 058), extend it with each failure found, and combine metrics that look at different aspects (mean, spread, composition) so that no single degenerate file does well on all.

## Use it on your own scorer / predictions
    from tool import run_suite, make_world
    rows, flags = run_suite(my_distance_fn, truth, prev, np.random.default_rng(0))
`my_distance_fn(pred, truth)` must return a number where lower is better. For your own task, replace `make_world` with your real truth and previous-stage arrays.

## Limits
- Six files do not cover everything; the suite finds failures, it cannot certify the absence of others.
- The bands are choices made for this demo; set your own for your skill scale.
- Metrics here are stand-ins (illustrative reimplementation; check veckit for official definitions).

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
