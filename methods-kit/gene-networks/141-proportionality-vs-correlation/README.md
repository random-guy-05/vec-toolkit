# Methods Kit 141 — Proportionality versus correlation for compositional expression

**Area:** Gene regulatory networks · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Sequencing counts give each gene's share of a cell's reads, not its absolute amount. The share depends on how deeply the cell was sampled and on what every other gene is doing. This item implements the centred log-ratio (clr) transform and the proportionality coefficient rho_p, and shows on synthetic counts why they are safer than Pearson correlation for finding co-regulated genes.

**Background:** Proportionality as a measure of association for relative data; Lovell et al., "Proportionality: a valid alternative to correlation for relative data", PLoS Computational Biology 2015, and the rho_p form of Quinn et al., Scientific Reports 2017. The clr transform is from Aitchison's work on compositional data (1986). This is a minimal NumPy implementation of the idea, not of the published package.

## Where it helps
- scRNA-seq or spatial count matrices where cells differ in depth or in capture efficiency, and you want pairs of genes that move together.
- A first filter before heavier network inference: keep pairs with high rho_p, then test direction with other items in this area.
- Any readout that is a share of a total (cell-type fractions, cell-type mixtures in spots), where closure creates negative correlations that are not biology.

## How it works
1. clr per cell: z_ig = log(x_ig + c) - mean_g' log(x_ig' + c). Multiplying every gene in a cell by one factor adds the same constant to every log value, and the centring removes it. So clr values do not depend on depth, and clr of shares equals clr of absolute amounts.
2. For genes i and j, rho_p = 1 - var(z_i - z_j) / (var(z_i) + var(z_j)) = 2 cov(z_i, z_j) / (var(z_i) + var(z_j)). It is 1 when the ratio x_i / x_j is constant across cells, 0 when the genes are unrelated, and lies in [-1, 1]. Unlike a ratio-only variance, it is scaled so that high-variance gene pairs are comparable with low-variance ones.
3. The pseudocount c matters for sparse genes. Large c shrinks all values toward zero; c around 0.5 to 1 is a common start. Zero-inflated genes still need care.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/141-proportionality-vs-correlation/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "141-proportionality-vs-correlation",
      "seed": 7,
      "n_cells": 300,
      "n_genes": 60,
      "planted_pairs": 20,
      "all_pairs": 1770,
      "mean_pearson_raw_counts_unrelated_pairs": 0.8655,
      "mean_rho_p_unrelated_pairs": -0.0145,
      "auc_planted_vs_other_pairs": {
        "pearson_raw_counts": 0.933,
        "pearson_log_shares": 0.9662,
        "rho_p_clr": 0.9985
      },
      "fraction_of_unrelated_pairs_called_at_90pct_recall": {
        "pearson_raw_counts": 0.1994,
        "pearson_log_shares": 0.0623,
        "rho_p_clr": 0.004
      },
      "max_abs_change_in_rho_p_when_every_cell_is_rescaled": 0.0,
      "closure_artifact_dominant_gene_vs_others": {
        "mean_pearson_absolute": -0.0067,
        "mean_pearson_shares": -0.7724,
        "mean_rho_p_from_shares": -0.0505,
        "mean_rho_p_from_absolute": -0.0505
      }
    }

## Reading the result
With 60 genes, 20 planted co-regulated pairs and a strong per-cell depth factor, unrelated pairs have a mean raw-count Pearson correlation of 0.8655, because depth moves every gene together. The mean rho_p of unrelated pairs is -0.0145. Ranking planted pairs above the rest gives an AUC of 0.933 for raw correlation, 0.9662 for correlation of log shares, and 0.9985 for rho_p. The practical difference shows in the second block: choosing the cut that recovers 90 percent of planted pairs, raw correlation also calls 19.94 percent of unrelated pairs, log shares 6.23 percent, and rho_p 0.4 percent.

Rescaling every cell by an arbitrary factor changes rho_p by 0.0 (to 10 places). In the closure check, one dominant gene is independent of the other 29 in absolute amount (mean correlation -0.0067), but in shares the mean correlation is -0.7724. rho_p computed from shares equals rho_p from absolute amounts (-0.0505 in both).

## Use it in your own project
`rho_p(X, pseudo=0.5)` takes a (cells, genes) non-negative matrix and returns a (genes, genes) matrix; `clr(X, pseudo)` returns the transformed matrix. Select a few thousand informative genes first, because the matrix is genes x genes. For large data, move to a dedicated package such as propr (R), and for noisy sparse genes consider a depth-aware count model before taking logs.

## Limits
- Proportionality is symmetric: it finds co-varying genes, not direction or causation.
- Zeros and pseudocounts shape the result for low-count genes.
- clr uses all genes as the reference. If most genes change together, the shared change is removed and apparent associations can shift.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
