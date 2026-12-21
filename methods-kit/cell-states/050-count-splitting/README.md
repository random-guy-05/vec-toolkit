# Methods Kit 050 — Count splitting for inference after clustering

**Area:** Clustering and annotation · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example divides a count matrix into one copy for clustering and one for inference. It compares binomial thinning with a negative-binomial-aware split under known dispersion.

**Background:** Count splitting, Neufeld et al., Biostatistics 2024. Data thinning, Neufeld, Dharamshi, Gao & Witten, JMLR 2024. This example implements the core ideas in NumPy.

## Where it helps

Test marker genes after clustering a transcript count matrix where the independence assumptions of a count model are reasonable.

## How it works

For each Poisson count C, draw train from Binomial(C, eps) and use C minus train as test. For negative-binomial size b, first draw the binomial allocation probability from Beta(eps b, (1-eps)b). Under the respective model the two copies are marginally independent.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/cell-states/050-count-splitting/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "050-count-splitting",
      "seed": 7,
      "train_test_correlation_mean_over_genes": {
        "poisson_data_poisson_split": -0.001,
        "nb_data_poisson_split": 0.209,
        "nb_data_nb_split": -0.0
      },
      "false_positive_rate_one_homogeneous_population": {
        "poisson_data": {
          "naive": 0.264,
          "poisson_split": 0.048
        },
        "nb_data_size3": {
          "naive": 0.259,
          "poisson_split": 0.075,
          "nb_split": 0.049
        }
      },
      "two_real_groups_split_power": {
        "eps_0.2": {
          "true_DE_genes_found": 1.0,
          "null_genes_p_below_0.05": 0.053
        },
        "eps_0.5": {
          "true_DE_genes_found": 0.967,
          "null_genes_p_below_0.05": 0.065
        },
        "eps_0.8": {
          "true_DE_genes_found": 0.733,
          "null_genes_p_below_0.05": 0.053
        }
      }
    }

</details>

## Reading the result

The negative-binomial-aware split reduces count-copy correlation and approaches the nominal null rejection rate. Giving most counts to clustering weakens detection on the remaining test counts.

## Use it in your own project

Call `split_counts(C, eps, rng, size=None)` with a nonnegative integer matrix and optionally a known scalar or per-gene negative-binomial size. The R package datathin provides more distributions.

## Limits

Estimated dispersion, cell-specific dependence and shared normalisation can affect independence. The demonstration tests the model under controlled conditions.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
