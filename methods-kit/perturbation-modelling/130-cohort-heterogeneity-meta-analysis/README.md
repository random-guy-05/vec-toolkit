# Methods Kit 130 — Comparing fixed and random effects when cohorts disagree

**Area** Perturbation modelling · **Kind** build · **Dependencies** NumPy

Pool independent cohort effect estimates with common-effect and random-effects models. The example shows how disagreement changes weighting and uncertainty.

**Background** DerSimonian & Laird, Controlled Clinical Trials, 1986, introduced the method-of-moments variance estimate. Higgins & Thompson, Statistics in Medicine, 2002, developed I².

## Where it helps

Use this when several independent cohorts report the same cell-level contrast after cohort-specific processing.

## How it works

First pool effects with inverse-variance weights. Cochran Q measures their weighted spread. The DerSimonian–Laird estimator converts excess spread into an estimated between-cohort variance, which is added to each sampling variance before pooling again.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/130-cohort-heterogeneity-meta-analysis/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "similar_cohorts": {
        "common_effect": 0.2769,
        "common_se": 0.0292,
        "random_effects_mean": 0.2769,
        "random_se": 0.0292,
        "q": 1.523,
        "tau_squared": 0.0,
        "i_squared": 0.0
      },
      "different_cohorts": {
        "common_effect": 0.2239,
        "common_se": 0.0292,
        "random_effects_mean": 0.4044,
        "random_se": 0.1189,
        "q": 63.2229,
        "tau_squared": 0.0751,
        "i_squared": 0.9209
      }
    }

</details>

## Reading the result

With similar effects, the pooled estimates nearly agree. With heterogeneous effects, random effects spreads weight more evenly and accounts for additional uncertainty.

## Use it in your own project

`pool(effects, variances)` takes matched one-dimensional vectors of independent estimates and their squared standard errors. For correlated effects, small samples or REML use R metafor.

## Limits

Ensure all cohorts estimate the same quantity on the same scale. The Wald intervals use normal quantiles and can be too narrow with few studies. I² describes observed heterogeneity relative to sampling error.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
