# Methods Kit 119 — Gibbs sampling for a Dirichlet-multinomial composition model

**Area** Generative · **Kind** build · **Dependencies** NumPy

Infer mixture membership of specimens with composition counts using a collapsed Gibbs sampler. Each component is a Dirichlet-multinomial distribution with fixed concentration parameters.

**Background** Mosimann, Biometrika, 1962, described the compound multinomial distribution. Gelfand & Smith, Journal of the American Statistical Association, 1990, developed Gibbs sampling applications.

## Where it helps

Use the example to study uncertain specimen membership given cell-type count profiles with extra variation among specimens.

## How it works

Integrate out the Dirichlet prior on mixture proportions. Update each label with probability proportional to its leave-one-out component count plus prior mass, multiplied by the Dirichlet-multinomial predictive likelihood for that specimen.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/119-gibbs-dirichlet-multinomial-mixture/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "posterior_component_prevalence": [
        0.7,
        0.3
      ],
      "recovery_fraction": 1.0,
      "first_five_component_probabilities": [
        [
          1.0,
          0.0
        ],
        [
          0.0,
          1.0
        ],
        [
          0.0,
          1.0
        ],
        [
          1.0,
          0.0
        ],
        [
          1.0,
          0.0
        ]
      ]
    }

</details>

## Reading the result

The posterior label probabilities reflect both the match to each composition profile and its inferred prevalence. Ambiguous specimens can have middling probabilities.

## Use it in your own project

`gibbs(counts, concentration, prior, rng, draws=250, burn=80)` takes (specimens, cell types), (components, cell types) and (components,) arrays and returns marginal class probabilities. Use PyMC or Stan for unknown component parameters.

## Limits

Component concentrations are supplied, and results depend on them. Check mixing with multiple chains. Small count totals and overlapping profiles leave substantial uncertainty.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
