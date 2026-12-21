# Methods Kit 140 — Bliss independence and synergy for combination perturbations

**Area** Perturbation modelling · **Kind** build · **Dependencies** NumPy

Estimate departure from Bliss independence for two observed fractional responses. The example resamples paired replicates to retain shared variation across conditions.

**Background** Bliss, Annals of Applied Biology, 1939, introduced the independent-action model.

## Where it helps

Use this for retrospective comparison of measured fractional responses from matched samples under two conditions and their combination, such as loss of a planar-cell morphology readout.

## How it works

For responses scaled from zero to one, the Bliss expectation under independent action is a + b − ab. Calculate the observed combined response minus that expectation within each replicate, then average the differences and bootstrap matched rows.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/140-bliss-independence-paired-readouts/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "independent_case": {
        "mean_excess": 0.002,
        "paired_95_percent": [
          -0.007,
          0.011
        ]
      },
      "above_independence": {
        "mean_excess": 0.102,
        "paired_95_percent": [
          0.093,
          0.11
        ]
      }
    }

</details>

## Reading the result

The simulated independent case is centred near zero. A positive combined deviation means the measured fraction exceeds the Bliss expectation on this scale.

## Use it in your own project

`bliss_expected(a, b)` broadcasts fractions. `paired_excess(replicates, rng, draws=3000)` takes a (replicates, 3) array of A, B and combined fractions. For full response surfaces and other reference models use SynergyFinder.

## Limits

The sign depends on the response scale and the independence reference. The estimator requires matched replicates. A deviation does not establish a molecular mechanism.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
