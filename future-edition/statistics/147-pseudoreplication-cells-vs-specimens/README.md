# Toolkit 147 — Cells are not independent replicates: pseudoreplication versus specimen-level tests

**Area:** Statistics and experimental design · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

A cell-level test treats thousands of cells from a few specimens as independent samples. If specimens differ at all, the cells within one specimen are correlated and the cell-level false-positive rate climbs far above its nominal level. This item measures the inflation with a 4 versus 4 specimen design, shows the design-effect formula that predicts it, and compares cell-level tests with pseudobulk and exact specimen-label permutation.

## Why it matters for the next edition
The challenge's truth sets come from a handful of embryos or hearts per stage or condition, with thousands of cells each. A DE call computed on pooled cells tells you the specimens in this experiment differ, not that the condition matters. For perturbation tasks, for any local validation that compares a prediction against a truth with few specimens, and for any plan that assumes more cells means more evidence, the replicated unit is the specimen. Adding cells within the same specimens does not repair this.

## What the tool does
`simulate` makes two conditions with 4 specimens each and 250 cells per specimen: `value = effect * condition + specimen offset + N(0, 1) cell noise`, with specimen offsets `N(0, specimen_sd^2)`. Four tests are compared: `mwu_p` and `welch_t` on pooled cells, `welch_t` on specimen means (`pseudobulk`), and `specimen_permutation_p`, the exact permutation test on specimen means over all relabellings.

The design effect for `m` cells per specimen and intraclass correlation `rho` is

    DE = 1 + (m - 1) rho,    rho = sigma_specimen^2 / (sigma_specimen^2 + sigma_cell^2)

and the effective number of independent cells is `n_cells / DE`. `icc_oneway` is the ANOVA estimator of `rho`. `betainc` and `t_two_sided_p` implement the Student t distribution in pure Python so no SciPy is needed.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/147-pseudoreplication-cells-vs-specimens/tool.py --seed 7

## Reference output (seed 7)
    {
      "design": "2 conditions x 4 specimens x 250 cells, cell sd 1",
      "alpha": 0.05,
      "false_positive_rate_by_specimen_sd": {
        "0.0": {
          "cell_level_mwu": 0.07,
          "cell_level_welch": 0.075,
          "pseudobulk_welch": 0.04,
          "specimen_permutation": 0.03
        },
        "0.1": {
          "cell_level_mwu": 0.355,
          "cell_level_welch": 0.35,
          "pseudobulk_welch": 0.045,
          "specimen_permutation": 0.03
        },
        "0.3": {
          "cell_level_mwu": 0.7,
          "cell_level_welch": 0.705,
          "pseudobulk_welch": 0.025,
          "specimen_permutation": 0.03
        }
      },
      "icc_true_sd_0.3": 0.0826,
      "icc_estimated": 0.0536,
      "design_effect": 14.36,
      "effective_cells_per_condition": 69.6,
      "power_effect_0.5_specimen_sd_0.3": {
        "cell_level_mwu": 0.98,
        "cell_level_welch": 0.98,
        "pseudobulk_welch": 0.47,
        "specimen_permutation": 0.35
      },
      "note": "specimen_permutation with 4 vs 4 has smallest attainable p = 2/70 = 0.0286"
    }

## Reading the result
- With no specimen variation (`specimen_sd` 0.0), every test is near 5%: the cell-level tests reject 7.0% and 7.5% of 200 null datasets, within Monte Carlo noise of 0.05 (standard error about 0.015).
- With specimen sd 0.1, which is a tenth of the cell sd, cell-level tests reject 35% to 36% of null comparisons. At sd 0.3 they reject 70%. Pseudobulk Welch stays at 4.5% and 2.5%, and the specimen permutation test at 3.0% in both cases.
- The sd 0.1 inflation follows from the formula: `rho = 0.01 / 1.01 = 0.0099`, `DE = 1 + 249 * 0.0099 = 3.5`, so the true standard error is `sqrt(3.5) = 1.9` times what the cell test uses.
- For sd 0.3 the true `rho` is 0.0826; the estimate from the single simulated dataset is 0.0536 (8 specimens give a very noisy estimate), which gives `design_effect` 14.36 and 69.6 effective cells per condition out of 1000.
- The price of being valid is power. With a true effect of 0.5 and specimen sd 0.3, cell-level tests reject 98%, but that power belongs to tests that also reject 70% of nulls. Pseudobulk Welch has power 0.47 and specimen permutation 0.35. With 4 vs 4 specimens the smallest attainable permutation p is `2/70 = 0.0286`, so the permutation test is discrete and conservative (3% false positives).

## Use it on your own predictions
    from tool import pseudobulk, welch_t, specimen_permutation_p, icc_oneway, design_effect
    m0, _ = pseudobulk(values[cond == 0], specimen[cond == 0])   # one mean per specimen
    m1, _ = pseudobulk(values[cond == 1], specimen[cond == 1])
    t, df, p = welch_t(m0, m1);  p_perm = specimen_permutation_p(m0, m1)
    rho = icc_oneway(values, specimen); design_effect(cells_per_specimen, rho)
Compute the ICC per gene on real reference data to see how many cells a specimen is worth.

## Limits
- Specimen effects here are additive and shared across all cells in a specimen. Real specimen effects differ by cell type and gene.
- Balanced design only: equal cells per specimen. `icc_oneway` is the balanced-design estimator and is approximate otherwise.
- Pseudobulk on a mean assumes comparable cell composition across specimens; with composition shifts, the mean differs for a reason other than the condition.
- With few specimens, no test has much power; the table shows that, it does not fix it.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
