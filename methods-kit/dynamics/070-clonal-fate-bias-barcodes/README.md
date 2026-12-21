# Methods Kit 070 — Clonal fate bias from lineage barcodes shared across time points

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Heritable barcodes let you sample the same clone twice: once while its cells are still progenitors, and again after they have matured. The late cells tell you which fates the clone made, and the early sisters tell you what the progenitor state looked like. This item turns a late-cell barcode table into a clonal fate bias per clone and per early cell, shrinks small clones with an empirical-Bayes beta-binomial model, and flags significantly biased clones with an exact binomial test and Benjamini–Hochberg control.

**Background:** Clonal fate bias from barcodes sampled across time points, Weinreb, Rodriguez-Fraticelli, Camargo & Klein, Science 2020 (LARRY); the beta-binomial empirical-Bayes estimate is standard (e.g. Efron, *Large-Scale Inference*, 2010); multiple testing by Benjamini & Hochberg, JRSS B 1995. This is a minimal NumPy implementation of the idea, not the published analysis.

## Where it helps
- Analysing already acquired lineage-barcode time courses in embryos, organoids or haematopoiesis, where clones are sampled before and after a fate decision.
- Asking whether fate is already predictable from the progenitor transcriptome: regress the early cells' state on their clone's fate bias.
- Using later clonal observations to evaluate fate-prediction methods such as absorbing Markov chains (item 067) or transport (item 068).

## How it works
For clone `c` with `n_c` late cells of which `k_c` chose fate A:

- **Raw bias** `k_c / n_c`. Unbiased but very noisy for small clones.
- **Empirical Bayes.** Assume `p_c ~ Beta(a, b)` and `k_c ~ Binomial(n_c, p_c)`. Fit `(a, b)` by maximising the beta-binomial likelihood across clones,

      log P(k | n, a, b) = log B(k + a, n - k + b) - log B(a, b) + const,

  computed as finite sums of logs (no gamma function needed), on a grid over the prior mean and concentration `a + b`. The posterior mean `(k_c + a)/(n_c + a + b)` pulls small clones towards the population.
- **Test.** An exact two-sided binomial test of `k_c` against the population fraction `p0 = sum k / sum n`, then BH at level `q`. A clone of `n` cells cannot reach a p-value below `2 · 0.5^n` (for `p0 = 0.5`), so small clones are never flagged however biased they are.

Every early cell inherits its clone's estimate, which links fate to the progenitor state.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/070-clonal-fate-bias-barcodes/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "070-clonal-fate-bias-barcodes",
      "seed": 7,
      "n_clones": 600,
      "late_cells": 4871,
      "early_cells": 1217,
      "population_fraction_fate_A": 0.5098,
      "fitted_beta_prior": {
        "a": 1.449,
        "b": 1.402,
        "prior_mean": 0.5082,
        "concentration": 2.852
      },
      "rmse_vs_true_clone_bias": {
        "raw_fraction": 0.2523,
        "empirical_bayes": 0.1635
      },
      "rmse_clones_with_at_most_2_late_cells": {
        "n_clones": 150,
        "raw_fraction": 0.4075,
        "empirical_bayes": 0.2166
      },
      "binomial_test_bh_q0.1": {
        "clones_flagged": 65,
        "flagged_among_strongly_biased": 0.2462,
        "flagged_among_weakly_biased": 0.0702,
        "flagged_among_strong_clones_with_at_most_4_late_cells": 0.0,
        "flagged_among_strong_clones_with_at_least_12_late_cells": 0.6667
      },
      "spearman_early_state_vs_fate_bias": {
        "true_bias_per_clone": 0.8687,
        "eb_bias_per_early_cell": 0.6666
      },
      "null_clones_fraction_p_below_0.05": 0.015
    }

</details>

## Reading the result
600 clones contribute 4871 late cells and 1217 early cells; each clone's true chance of fate A rises with its early state along a progenitor axis. The fitted prior has mean 0.5082 (population fraction 0.5098) and concentration 2.852, so the clones are strongly heterogeneous. Shrinkage cuts the error against the true clone bias from 0.2523 (raw fraction) to 0.1635, and from 0.4075 to 0.2166 for the 150 clones with at most 2 late cells, where raw fractions can only be 0, 0.5 or 1. The binomial test with BH at 0.1 flags 65 clones: 0.2462 of the strongly biased clones (true bias more than 0.35 from the population) overall, none of those with at most 4 late cells, and 0.6667 of those with at least 12. The weakly biased group's 0.0702 is not all false positives, since many of those clones are still biased, just by less. Early-cell state correlates with the estimated fate bias at Spearman 0.6666, against 0.8687 for the true per-clone bias: fate is largely predictable before commitment here, and sampling noise hides part of it. On clones simulated without bias, 0.015 of tests give p < 0.05, below the nominal 0.05 because exact tests on small counts are conservative.

## Use it in your own project
    from tool import clone_counts, fit_beta_prior, posterior_mean, binom_test_two_sided, bh_reject
    clones, counts = clone_counts(clone_id, fate)   # late cells: clone_id (n,), fate (n,) in {0, 1}
    k, n = counts[:, 0], counts.sum(1)
    a, b = fit_beta_prior(k, n)
    bias = posterior_mean(k, n, a, b)                # (n_clones,), map to early cells by clone id

For more than two fates, use a Dirichlet-multinomial prior and test each fate against the rest. CoSpar and the LARRY analysis code cover larger multi-fate data sets with sparse clonal matrices.

## Limits
Clones that appear at only one time point carry no fate-bias information and are dropped. Sampling is assumed independent of fate; if one fate is lost more easily in dissociation or sorted out, the population fraction and every clone's bias shift. Sister cells sampled early have already been dividing, so the early state is that of the sampled sisters, not of the founding cell.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
