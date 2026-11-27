# Toolkit 024 — Which genes a distance-based metric actually listens to

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Squared Euclidean distance between cells is a sum of per-gene terms, so a gene's share of the variance is its share of the distance budget. This item measures that share for raw counts, log1p and z-scored data, and shows the choice reversing which of two predictions an MMD calls worse.

This is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definition.

## Why it matters for the next edition
Expression spans orders of magnitude. If a metric works on raw or lightly transformed values, a few high-count genes can own the score and marker genes that define cell types can count for almost nothing. A prediction that gets cell-type structure wrong could then look fine, and one that is only slightly off on a few abundant genes could look bad. Participants choosing a local preprocessing, and organisers choosing a feature space, can check this before trusting a ranking.

## What the tool does
Per-gene share of the mean pairwise squared distance equals `var_j / sum(var)` (`variance_shares`), and `effective_genes = 1 / sum(share^2)` counts how many genes the metric effectively uses. Three transforms are compared: `raw`, `log1p`, and `z` (log1p then standardise using the truth's mean and SD). The simulation has 30 genes with mean counts from 0.3 to 316, six low-expressed marker genes that define two cell types, and three high genes. Prediction A loses the marker structure; prediction B has the three highest genes scaled by +10%. Each is scored by an unbiased Gaussian MMD^2 with the median pooled squared distance as bandwidth.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/024-gene-scaling-in-kernels/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "024-gene-scaling-in-kernels",
      "seed": 7,
      "n_genes": 30,
      "by_transform": {
        "raw": {
          "top3_gene_share": 0.7527,
          "marker_genes_share": 0.0009,
          "effective_genes": 4.35,
          "mmd2_A": 0.00023,
          "mmd2_B": 0.01515,
          "worse": "B"
        },
        "log1p": {
          "top3_gene_share": 0.2347,
          "marker_genes_share": 0.3672,
          "effective_genes": 23.78,
          "mmd2_A": 0.01716,
          "mmd2_B": 0.00115,
          "worse": "A"
        },
        "z": {
          "top3_gene_share": 0.1,
          "marker_genes_share": 0.2,
          "effective_genes": 30.0,
          "mmd2_A": 0.00627,
          "mmd2_B": 0.00162,
          "worse": "A"
        }
      },
      "note": "illustrative reimplementation; check veckit for the official definition"
    }

## Reading the result
- On raw counts the top three genes carry 0.7527 of the distance budget and the six marker genes 0.0009. The effective number of genes is 4.35 of 30.
- With log1p the effective number rises to 23.78 and the markers carry 0.3672. With z-scoring every gene has an equal share (effective genes 30.0, markers 0.2 = 6/30).
- The ranking reverses: on raw counts B ("+10% on three high genes") is worse (MMD^2 0.01515 vs 0.00023 for A). With log1p, A, which lost the cell-type structure, is worse (0.01716 vs 0.00115), and with z-scoring A is worse too (0.00627 vs 0.00162).
- A prediction that destroys cell-type structure scores almost as well as the truth on raw counts (0.00023, near the noise level).

## Use it on your own predictions
    from tool import transform, variance_shares, effective_genes, mmd2_unbiased_median
    zt = transform(truth_counts, "z", truth_counts)          # (cells, genes); ref = truth for statistics
    zp = transform(pred_counts, "z", truth_counts)
    print(effective_genes(variance_shares(zt)), mmd2_unbiased_median(zp, zt))

Run `variance_shares` on your own truth to see which genes dominate under each transform, and compare rankings across transforms before relying on one. Statistics (`ref`) come from the truth only, so the prediction does not influence its own scaling.

## Limits
- One synthetic count model (negative-binomial-like). Real data has dropout, library-size effects and correlated genes that change the shares.
- z-scoring gives equal weight to noise genes too, so it is not automatically better; this item only shows what changes.
- The MMD uses the median of pooled squared distances as the bandwidth parameter, which may differ from the official metric.
- The ranking flip depends on the two hand-built error types.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
