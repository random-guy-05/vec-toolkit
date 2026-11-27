# Toolkit 148 — Permutation tests done right: the +1 rule and stratified shuffles

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Permutation tests are valid for any statistic, but only if the shuffled labels are exchangeable under the null. Two details decide whether the p-value is trustworthy: report `(1 + k) / (1 + B)` rather than `k / B`, and shuffle only within the levels of a nuisance factor (stage, slide, batch) when that factor is unevenly split between groups. This item implements both and shows what goes wrong without them.

## Why it matters for the next edition
Perturbed and control embryos or cells are rarely balanced across stage, specimen or slide. A free label shuffle then answers "do the two groups differ?", which is true because of the imbalance, instead of "does the label matter among comparable cells?". Participants who build custom statistics (a cell-type composition shift, a spatial summary, a median) have no off-the-shelf test for them, and a permutation test is the practical choice, so they need to know when it is valid.

## What the tool does
`permutation_test(values, mask, rng, stat=diff_means, n_perm=999, strata=None, alternative="two-sided")` returns the observed statistic and the Monte Carlo p-value

    p = (1 + #{|T*| >= |T_obs|}) / (1 + B)

which is exactly valid for Monte Carlo B and can never be 0. `permuted_masks(mask, rng, n_perm, strata)` shuffles labels within each stratum, preserving group counts per stratum. `exact_permutation_p` enumerates all relabellings for small N.

`confounded_sample` makes expression depend on stage (two stages, effect 1.0) while the "perturbed" label is 75% late-stage and the control label 25%. The label has no effect at all in the first test and an effect of 0.6 in the second.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/148-permutation-test-exchangeability/tool.py --seed 7

## Reference output (seed 7)
    {
      "n_perm": 199,
      "sims": 200,
      "extreme_split_p_with_plus_one": 0.005,
      "smallest_possible_p": 0.005,
      "balanced_null_heavy_tailed_median_stat": {
        "rejection_rate_0.05": 0.045,
        "mean_p": 0.5289
      },
      "stage_confounded_no_label_effect": {
        "unstratified_rejection_rate": 0.695,
        "stratified_rejection_rate": 0.05
      },
      "stage_confounded_label_effect_0.6_stratified_power": 0.855
    }

## Reading the result
- With 199 permutations the smallest possible p is 0.005 (`smallest_possible_p`). A perfect split of two groups gets exactly 0.005 (`extreme_split_p_with_plus_one`), not 0. Reporting 0 would claim more than 199 shuffles can support.
- On balanced null data with a heavy-tailed (Cauchy) sample and the median difference as statistic, the rejection rate at 0.05 is 0.045 over 200 simulations (standard error about 0.015), and the mean p is 0.5289. The test is valid for a statistic with no standard null distribution.
- With the stage confound and no label effect, the unstratified test rejects 69.5% of the time and the stage-stratified test 5.0%. The unstratified rejection is real signal, but of the wrong kind: it detects that the groups have different stage mixes.
- With a true within-stage label effect of 0.6, the stratified test has power 0.855.

## Use it on your own predictions
    from tool import permutation_test, diff_means, diff_medians
    obs, p = permutation_test(values, is_perturbed, np.random.default_rng(0),
                              stat=diff_medians, n_perm=9999, strata=stage_labels)
`stat(values, mask)` is any function returning a number. Choose strata for every factor that differs between the groups and could affect the value (stage, specimen of origin where cells are exchangeable within it, slide). Use more permutations when you need small p-values: the floor is `1/(B+1)`.

## Limits
- Valid only if labels are exchangeable within strata under the null. Cells within a specimen are not exchangeable with cells from other specimens, so for specimen-level inference shuffle specimen labels (item 147).
- Stratifying removes the confounded signal; it cannot recover information when a stratum contains only one group, and strata with one group contribute no information.
- With a plain mean difference across strata, the statistic is not the most powerful choice when stratum effects vary; the test remains valid.
- Monte Carlo error in p is about `sqrt(p (1 - p) / B)`.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
