# Methods Kit 158 — Differential co-expression between two cell types

**Area** Gene networks · **Kind** build · **Dependencies** NumPy

Test whether a feature pair’s Pearson association differs between groups. Compare Fisher-transformed correlations and adjust the full set of pairwise tests for multiplicity.

**Background** Fisher, Biometrika, 1921, developed the correlation transform. Benjamini & Hochberg, Journal of the Royal Statistical Society Series B, 1995, developed the false discovery rate procedure.

## Where it helps

Use this to compare co-expression between two independently sampled cell states or cohorts after matching the expression scale and verifying variability.

## How it works

For group sizes n and m, divide atanh(rA) − atanh(rB) by the square root of 1/(n−3) + 1/(m−3). Convert to two-sided normal p-values and apply Benjamini–Hochberg to unique off-diagonal pairs.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/158-differential-coexpression-fisher-transform/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "strongest_pairs": [
        {
          "pair": [
            0,
            1
          ],
          "group_a": 0.906,
          "group_b": -0.882,
          "z": 22.113,
          "adjusted_p": 6.62e-107
        },
        {
          "pair": [
            4,
            6
          ],
          "group_a": -0.05,
          "group_b": 0.21,
          "z": -2.009,
          "adjusted_p": 0.416
        },
        {
          "pair": [
            3,
            4
          ],
          "group_a": 0.116,
          "group_b": -0.146,
          "z": 2.016,
          "adjusted_p": 0.416
        }
      ]
    }

</details>

## Reading the result

A planted pair switches from positive to negative association while the means stay near zero. The pair is ranked first by the adjusted test.

## Use it in your own project

`compare(a, b)` takes two (rows, genes) matrices with the same columns. It returns unique pair indices, group correlations, z statistics and adjusted p-values. Use statsmodels for multiple testing or DGCA in R for richer comparisons.

## Limits

The standard error assumes independent observations. Differential noise, composition and batch can produce changes. For paired or nested samples use an appropriate replicate-level resampling procedure.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
