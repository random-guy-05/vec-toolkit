# Toolkit 142 — Mann–Whitney U is not a test of the mean, so DE rules add a mean-shift threshold

**Area:** Statistics and experimental design · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

The Mann–Whitney U test asks whether `P(X > Y) + 0.5 P(X = Y)` differs from 1/2. It does not ask whether the means differ. This item builds four classes of genes with known truth (null, pure shift, shape change with equal means, outlier-driven mean change) and shows which rule calls which class: rank test plus Benjamini–Hochberg alone, a mean threshold alone, or both together.

## Why it matters for the next edition
The challenge's DE metrics combine a Mann–Whitney U test, BH correction and a |Δ mean log| ≥ 0.25 threshold. A participant who optimises "the DE gene set" needs to know what that combined rule rewards. A prediction that changes the detection rate and level of a gene without changing its mean is significant on ranks but dropped by the threshold; a prediction that adds a few high outlier cells moves the mean but not the ranks. Knowing which genes can enter the called set under each reading tells you which predicted effects are worth modelling for perturbation, extrapolation and interpolation tasks.

## What the tool does
`de_calls(x, y, alpha=0.05, min_delta=0.25)` takes two cells-by-genes matrices on a log scale and returns, per gene, the AUC, the tie-corrected normal-approximation p, the BH q, `delta = mean(y) - mean(x)`, and three boolean masks: `mwu_bh` (q < alpha), `delta_only` (|delta| ≥ min_delta) and `combined` (both).

`simulate_panel` makes 60 genes in each class with 400 cells per group:
- null: same distribution in both groups.
- shift: every expressing cell moves up by 0.8 (mean +0.48, ranks move).
- shape: detection 0.9 to 0.3 and level 1 to 3, which cancels in the mean while the rank distribution changes.
- outlier: 5% of cells gain +7, which moves the mean by about +0.35 but barely moves ranks.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/142-mwu-is-not-a-mean-test/tool.py --seed 7

## Reference output (seed 7)
    {
      "cells_per_group": 400,
      "genes_per_class": 60,
      "rule": "BH q < 0.05 AND |mean diff| >= 0.25",
      "by_class": {
        "null": {
          "mean_auc": 0.5003,
          "mean_delta": 0.0003,
          "frac_mwu_bh": 0.0167,
          "frac_delta_only": 0.0,
          "frac_combined": 0.0
        },
        "shift": {
          "mean_auc": 0.6684,
          "mean_delta": 0.4784,
          "frac_mwu_bh": 1.0,
          "frac_delta_only": 1.0,
          "frac_combined": 1.0
        },
        "shape": {
          "mean_auc": 0.3356,
          "mean_delta": -0.0015,
          "frac_mwu_bh": 1.0,
          "frac_delta_only": 0.0,
          "frac_combined": 0.0
        },
        "outlier": {
          "mean_auc": 0.5245,
          "mean_delta": 0.3433,
          "frac_mwu_bh": 0.1667,
          "frac_delta_only": 0.8333,
          "frac_combined": 0.1667
        }
      }
    }

## Reading the result
- Null genes: mean AUC 0.5003 and 1.7% pass the rank test, but none pass the mean threshold or the combined rule in this run.
- Shift genes: AUC 0.668, mean delta 0.478, and all three masks are 1.0. These are the genes both readings agree on.
- Shape genes: AUC 0.336 and mean delta -0.0015. All of them are significant on ranks (`frac_mwu_bh` 1.0) and none pass the mean threshold, so `combined` is 0.0. A real change in how a gene is expressed is invisible to the combined rule.
- Outlier genes: AUC 0.5245 and mean delta 0.343. 83% pass the threshold alone, only 17% pass the rank test, and 17% pass the combined rule. The combined rule removes most outlier-driven genes, but not all of them: a mean change large enough to nudge the ranks gets through.
- So the combined rule is an intersection, not a compromise. It selects genes where the typical cell moves and the mean moves by at least the threshold.

## Use it on your own predictions
    from tool import de_calls
    res = de_calls(x_ctrl, x_pert, alpha=0.05, min_delta=0.25)   # (cells, genes) log-scale arrays
    called = res["combined"]                                   # boolean mask over genes
Compare `res["mwu_bh"]`, `res["delta_only"]` and `res["combined"]` for truth and prediction to see where the two disagree. This is an illustrative reimplementation in the style of the challenge's DE metric; check veckit for the official definition, including the exact log transform and sign convention.

## Limits
- The four gene classes are idealised. Real genes mix these behaviours and the class fractions above come from the simulation, not from data.
- Outlier results depend on the 5% / +7 choice. A larger share of outlier cells moves the ranks too.
- Cells are treated as independent (see item 147 for what that costs).

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
