# Methods Kit 116 — Hierarchical model of cells within specimens: generating specimen variation

**Area** Generative · **Kind** build · **Dependencies** NumPy

Estimate between-specimen and within-specimen variance with a Gaussian random-intercept model. Then simulate specimens whose cells share the same specimen effect.

**Background** Fisher, Statistical Methods for Research Workers, 1925, for analysis of variance. Searle, Casella & McCulloch, Variance Components, 1992.

## Where it helps

Use this to simulate a transformed expression trait or cell morphology measurement from a study with cells nested within animal specimens.

## How it works

For an equal number of cells in each specimen, the pooled within-specimen mean square estimates cell variance. The between-specimen mean square adds the number of cells times the specimen variance. Draw one intercept per simulated specimen and one residual per cell.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/116-hierarchical-specimen-simulation/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "estimated_within_variance": 0.912,
      "estimated_between_variance": 1.388,
      "intraclass_correlation": 0.603,
      "hierarchical_specimen_mean_variance": 1.739,
      "independent_specimen_mean_variance": 0.057
    }

</details>

## Reading the result

Independent cell draws reproduce some marginal spread. Only the hierarchical example preserves the extra variation of specimen averages and produces positive within-specimen correlation.

## Use it in your own project

`variance_components(observations)` takes a balanced (specimens, cells) matrix. Pass the returned mean and variances to `sample(rng, specimens, cells, mean, within, between)`. For unequal groups, use statsmodels MixedLM or lme4.

## Limits

The Gaussian model describes a transformed trait. A single intercept cannot represent specimen-dependent slopes or cell-state composition changes.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
