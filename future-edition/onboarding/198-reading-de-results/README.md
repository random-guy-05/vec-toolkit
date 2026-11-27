# Toolkit 198 — Reading a differential-expression table without fooling yourself

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

A differential-expression (DE) table lists, for each gene, how much it changes between two conditions. Sorted by fold change, the top of the list looks like the answer. It often is not: lowly expressed genes have noisy fold changes and crowd the top, and the pseudocount silently shrinks them. This item builds pseudobulk data with known true fold changes and shows three reading rules on the table a newcomer would compute.

## Why it matters for the next edition
Perturbation tasks are about what changes under a knockout, and DE-style summaries are a natural way to describe and check a predicted response. If your predicted response chases noisy low-count genes, or you compare fold changes computed with different pseudocounts, you will misread both your prediction and the training data. How the official metrics treat DE is defined in veckit.

## What the tool does
600 genes, 3 replicate pseudobulk samples per condition (200 cells each), 15% of genes truly DE with |log2FC| between 0.8 and 1.5, biological replicate noise (log-normal SD 0.15) and Poisson counts. `de_table(A, B, pseudocount)` computes:
- mean CPM per condition, `log2FC = log2((mean_B + c) / (mean_A + c))` with pseudocount `c` in CPM;
- replicate sign agreement: the share of replicate pairs whose log2FC has the same sign as the overall one.

Genes are split into expression terciles. Rules shown:
1. low-count genes have noisier fold changes and crowd the top of a raw |log2FC| ranking;
2. the pseudocount shrinks fold changes, mostly for low-count genes, so always report it;
3. filtering on expression and replicate agreement before ranking gives a cleaner top list.

Formal tests (BH, power, effect-size thresholds) are in the statistics area.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/198-reading-de-results/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "genes": 600,
      "true_de_genes": 108,
      "by_expression_tier(pseudocount_1_cpm)": {
        "low": {
          "genes": 200,
          "null_gene_log2fc_sd": 0.555,
          "de_gene_corr_with_truth": 0.874
        },
        "mid": {
          "genes": 200,
          "null_gene_log2fc_sd": 0.225,
          "de_gene_corr_with_truth": 0.971
        },
        "high": {
          "genes": 200,
          "null_gene_log2fc_sd": 0.197,
          "de_gene_corr_with_truth": 0.985
        }
      },
      "pseudocount_effect": {
        "0.1": {
          "median_abs_log2fc_DE_low_tier": 1.12,
          "median_abs_log2fc_DE_high_tier": 1.216
        },
        "1.0": {
          "median_abs_log2fc_DE_low_tier": 1.065,
          "median_abs_log2fc_DE_high_tier": 1.215
        },
        "10.0": {
          "median_abs_log2fc_DE_low_tier": 0.967,
          "median_abs_log2fc_DE_high_tier": 1.211
        },
        "100.0": {
          "median_abs_log2fc_DE_low_tier": 0.469,
          "median_abs_log2fc_DE_high_tier": 1.165
        }
      },
      "top20_precision": {
        "raw_abs_log2fc": 0.6,
        "filtered_expr_and_agreement": 1.0
      },
      "top20_raw_from_low_tier": 12
    }

## Reading the result
- 108 of 600 genes are truly DE.
- **Noise by expression.** For genes that do not change, the log2FC SD is 0.555 in the low tier, 0.225 in the mid tier and 0.197 in the high tier. For DE genes, the correlation with the true fold change is 0.874, 0.971 and 0.985.
- **Pseudocount.** The median |log2FC| of low-tier DE genes goes 1.12 → 1.065 → 0.967 → 0.469 as the pseudocount goes 0.1 → 1 → 10 → 100 CPM, while high-tier genes barely move (1.216 → 1.165). Two tables with different pseudocounts are not comparable for low-count genes.
- **Top list.** Of the top 20 genes by raw |log2FC|, only 60% (precision 0.6) are truly DE, and 12 of the 20 come from the low tier. After dropping the lowest tercile and requiring all replicate pairs to agree in sign, the top 20 are all truly DE (precision 1.0).

## Use it on your own predictions
    from tool import de_table
    t = de_table(control_pseudobulk, ko_pseudobulk, pseudocount=1.0)   # samples x genes counts each
    keep = (t["mean_cpm"] > threshold) & (t["replicate_sign_agreement"] == 1.0)
Apply the same filter and pseudocount to your predicted response and to the training data before comparing them.

## Limits
- No formal statistics: no p-values, no multiple-testing control.
- Three replicates per condition; with fewer, sign agreement is weak evidence.
- Pseudobulk only; cell-type-specific responses are averaged out and composition changes appear as DE.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
