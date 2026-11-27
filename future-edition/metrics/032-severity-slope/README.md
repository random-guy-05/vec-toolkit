# Toolkit 032 — Severity slope: why a perfect prediction can score below 1

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

A severity slope asks whether a predicted perturbation has the right overall size: the regression slope of predicted per-gene change on true per-gene change. This item shows two effects that pull the slope below 1 even for an exact prediction: noise in the truth estimate (regression dilution) and choosing genes by their noisy truth values (selection).

This is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definition.

## Why it matters for the next edition
For the perturbation task, a score that asks for magnitude can have a ceiling below 100 on the skill scale because the truth itself has finite cells. A participant who sees their severity at 0.7 may be doing as well as possible. It also matters for which direction the regression runs and whether genes were selected using the truth.

## What the tool does
`severity_slope(d_pred, d_true, mask=None) = sum(dp * dt) / sum(dt^2)`, a least-squares slope through the origin of prediction on truth. If the truth is observed with noise (`dt = delta + N(0, se^2)` on every gene) and the prediction is exact, the expected slope to first order is `sum(delta^2) / (sum(delta^2) + G * se^2)` (`expected_dilution`). The simulated truth has 500 genes, 100 with effects ~ N(0, 0.6^2). Results are means over 100 replicates.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/032-severity-slope/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "032-severity-slope",
      "seed": 7,
      "n_genes": 500,
      "replicates": 100,
      "mean_slope": {
        "exact_truth_pred_x0.5": 0.5,
        "pred_noise_0.3_exact_truth": 1.0142,
        "perfect_pred_truth_noise_0.15": 0.7138,
        "expected_dilution_formula": 0.7137,
        "reverse_regression_truth_on_pred_noise_0.3": 0.3829,
        "perfect_pred_on_truth_selected_|dt|>=0.25": 0.8201
      },
      "note": "illustrative reimplementation; check veckit for the official definition"
    }

## Reading the result
- A prediction at exactly half the truth gives 0.5, an exact answer.
- Noise in the prediction does not bias the slope: a prediction with noise SD 0.3 and an exact truth averages 1.0142.
- Noise in the truth does: a perfect prediction against a truth with SE 0.15 averages 0.7138, matching the formula's 0.7137. A model that is exactly right would be told its effects are about 29% too small.
- Selecting genes by |truth estimate| >= 0.25 recovers part of this (0.8201), but a different selection rule gives a different value, so the number cannot be corrected without knowing the rule.
- The reverse regression (truth on prediction, with prediction noise 0.3) gives 0.3829. The direction of the regression matters.

## Use it on your own predictions
    from tool import severity_slope, expected_dilution
    b = severity_slope(delta_pred, delta_true)                 # arrays over genes
    b_sel = severity_slope(delta_pred, delta_true, mask)       # boolean mask of selected genes
    ceiling = expected_dilution(delta_true_estimate, se_truth) # rough: uses the noisy estimate in place of delta

The ceiling needs a per-gene `se_truth` (a constant here). Estimate it from a split of the truth cells. Treat the slope as "size relative to what a perfect model would score", not as an absolute.

## Limits
- First-order formula with a constant SE; real data has gene-specific SE and correlated errors.
- The slope is through the origin, so a global offset is not removed.
- Using `delta_true_estimate` in `expected_dilution` includes its own noise, so it is only approximate.
- The official severity metric may differ in selection, scaling and regression form.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
