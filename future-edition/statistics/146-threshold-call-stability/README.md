# Toolkit 146 — How stable is a thresholded DE call? Bootstrap call frequencies

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A rule such as "BH q < 0.05 and |mean diff| ≥ 0.25" turns a continuous effect into a yes/no call. Genes whose true effect is near the threshold are called in some replicates and not in others, so two replicates of the same biology produce different DE sets. This item estimates per-gene call frequencies by resampling cells and measures how much DE-set agreement two replicates lose by chance.

## Why it matters for the next edition
A prediction cannot be expected to match a truth DE set better than the truth matches another replicate of itself. If two replicates of the same simulated biology have Jaccard agreement of 0.82 on their call sets, then a perfect predictor of the underlying effects still scores below 1 on a gene-set overlap measure, and differences of a few points between submissions can be noise. Participants and organisers can use call frequencies to see which genes are borderline and to stop tuning against them.

## What the tool does
`call_frequency(x, y, rng, n_boot=40)` resamples cells within each group (same cell indices for every gene so BH sees a realistic panel), recomputes the rule and returns the fraction of replicates in which each gene is called. `jaccard(a, b)` compares two call sets.

`simulate` generates log-expression with 15% dropout for 150 genes whose true mean difference runs on a grid from 0 to 0.5 (so the truth is known exactly, with the threshold at 0.25). The demo bins genes by true delta, counts genes whose call frequency is between 0.1 and 0.9, and compares call sets from two independently simulated replicates of the same truth, with and without the genes within 0.05 of the threshold.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/146-threshold-call-stability/tool.py --seed 7

## Reference output (seed 7)
    {
      "genes": 150,
      "cells_per_group": 300,
      "threshold": 0.25,
      "mean_call_frequency_by_true_delta": {
        "0.0-0.1": 0.0067,
        "0.1-0.2": 0.0617,
        "0.2-0.3": 0.3975,
        "0.3-0.4": 0.8667,
        "0.4-0.5": 0.9967
      },
      "fraction_genes_unstable_0.1_to_0.9": 0.24,
      "replicate_A_calls": 68,
      "replicate_B_calls": 74,
      "jaccard_replicate_A_vs_B": 0.8205,
      "jaccard_excluding_genes_within_0.05_of_threshold": 0.9344
    }

## Reading the result
- Call frequency rises from 0.0067 for true delta 0 to 0.1, to 0.0617, 0.3975, 0.8667 and 0.9967 in the following bins. The step is spread over roughly 0.15 to 0.4, not a cliff at 0.25.
- 24% of genes have a bootstrap call frequency between 0.1 and 0.9.
- Replicate A calls 68 genes and replicate B calls 74. Their Jaccard agreement is 0.8205. Leaving out the genes within 0.05 of the threshold raises it to 0.9344, so most of the disagreement sits at the boundary.
- Because the true effects here are known exactly, 0.82 is an upper bound on the agreement a method can show against a single replicate of truth on this panel.

## Use it on your own predictions
    from tool import call_frequency, de_calls, jaccard
    freq = call_frequency(x_ctrl, x_pert, np.random.default_rng(0), n_boot=100)   # (cells, genes) arrays
    borderline = (freq > 0.1) & (freq < 0.9)
    jaccard(de_calls(x_ctrl, x_pert), de_calls(x_ctrl_b, x_pert_b))
Run it on a reference comparison to see how large the borderline set is. The bootstrap frequency describes one observed dataset's resampling noise, which is not the same as the distribution of calls across independent replicates, though here the two agree on direction.

## Limits
- The bootstrap resamples cells independently, so duplicated cells slightly sharpen the rank test, and it ignores specimen-level variation (item 147). Real replicate disagreement is larger.
- The deltas are evenly spread from 0 to 0.5, which puts about 20% of genes within 0.05 of the threshold. A real panel can have more or fewer.
- The rule is illustrative; check veckit for the official definition.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
