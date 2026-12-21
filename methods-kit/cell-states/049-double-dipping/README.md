# Methods Kit 049 — Double dipping in marker tests after clustering

**Area:** Clustering and annotation · **Kind:** teach · **Runtime:** <10 s · **Dependencies:** NumPy

Clustering and marker tests on the same measurements can manufacture low p-values in a homogeneous population. This simulation contrasts data-derived labels with independent labels and a feature split.

**Background:** Inference after clustering for single-cell measurements, Zhang, Kamath & Tse, Cell Systems 2019. This example implements the core ideas in NumPy.

## Where it helps

Diagnose whether a cluster annotation workflow reports confirmatory p-values for the same measurements that defined the groups.

## How it works

Generate a one-population matrix, derive two groups with k-means, then measure the fraction of genes with small approximate Welch p-values. Repeat using predefined random labels or held-out features with different amounts of cross-feature dependence.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/049-double-dipping/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "049-double-dipping",
      "seed": 7,
      "null_population": "200 cells, 100 genes, no discrete groups",
      "false_positive_rates": {
        "random_labels": {
          "fraction_of_genes_p_below_0.05": 0.053,
          "mean_genes_passing_bonferroni": 0.1
        },
        "cluster_then_test_same_genes": {
          "fraction_of_genes_p_below_0.05": 0.307,
          "mean_genes_passing_bonferroni": 7.85
        },
        "cluster_on_independent_genes": {
          "fraction_of_genes_p_below_0.05": 0.068,
          "mean_genes_passing_bonferroni": 0.1
        },
        "cluster_on_correlated_genes": {
          "fraction_of_genes_p_below_0.05": 1.0,
          "mean_genes_passing_bonferroni": 50.0
        }
      },
      "cluster_then_test_by_number_of_genes": {
        "2": 0.85,
        "10": 0.66,
        "50": 0.427,
        "200": 0.212
      }
    }

</details>

## Reading the result

Random labels give near-nominal rates. Clustering and testing on the same genes inflates the rate, also seen when clustering genes are correlated with the genes reserved for testing.

## Use it in your own project

Call `false_positive_rates(setting, reps, n, g, seed, alpha)` to reproduce the experiment. Use independent specimen data or the explicitly modelled count-splitting approach in item 050 for confirmatory analyses.

## Limits

This is a controlled null illustration. Dependence through cells, genes or preprocessing can persist after a naive feature split.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
