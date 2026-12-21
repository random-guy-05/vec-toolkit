# Methods Kit 129 — Donor-stratified response ratios with uncertainty

**Area** Perturbation modelling · **Kind** build · **Dependencies** NumPy

Estimate the geometric mean of paired treatment-to-control response ratios across donors. Each donor contributes one effect, even when the number of measured cells varies.

**Background** Hedges, Gurevitch & Curtis, Ecology, 1999, discuss log response ratios. Efron & Tibshirani, An Introduction to the Bootstrap, 1993, describes resampling independent units.

## Where it helps

Use donor-level ratios for positive morphology or expression summaries measured in paired control and treatment samples. Report the individual donor ratios alongside the pooled estimate.

## How it works

For each donor subtract the log of the control mean from the log of the treatment mean. Average these log effects and exponentiate. Resample entire donor pairs for a percentile interval.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/129-donor-stratified-response-ratios/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "donor_count": 12,
      "donor_level_ratio": 1.21,
      "donor_bootstrap_95_percent": [
        1.089,
        1.35
      ],
      "cell_weighted_ratio": 1.533
    }

</details>

## Reading the result

The naive pooled-cell ratio can disagree with the donor-level ratio when the donor with the greatest response also supplies the most cells.

## Use it in your own project

`paired_ratio(control, treatment, rng, draws=3000)` accepts two equally ordered vectors of positive donor means. For repeated measurements or zero-heavy expression use a grouped model such as statsmodels GEE or an appropriate GLMM.

## Limits

The estimator describes the typical multiplicative donor response. Zero means require a different model. Percentile intervals can be unreliable when donors are few or unrepresentative.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
