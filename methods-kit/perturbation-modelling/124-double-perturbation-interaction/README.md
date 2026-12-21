# Methods Kit 124 — Additive versus epistatic double perturbations: fitting the interaction term

**Area:** Perturbation modelling · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

When two genes are perturbed together, the response is either the sum of the two single responses or something else. This item fits d_AB = c1 d_A + c2 d_B over genes and reads the genetic interaction from the coefficients and the residual, with bootstrap standard errors from resampling genes.

**Background:** a minimal NumPy implementation of the per-pair regression used to characterise genetic interactions in combinatorial Perturb-seq (Norman et al., Science 2019). It is not their full analysis.

## Where it helps
Combinatorial CRISPR screens read out by expression, and any paired-perturbation design (drug pairs, double knockouts in model organisms). It is the first diagnostic to run before building a model of combined effects: if most pairs are additive, a simple sum is a hard baseline to beat (see item 125).

## How it works
For genes i, d_AB[i] ~ c1 d_A[i] + c2 d_B[i], fitted by least squares without intercept. Reading the coefficients: (1, 1) additive; (1, 0) or (0, 1) one perturbation masks the other (epistasis, dominance); both above 1 synergy; both between 0 and 1 buffering. R^2 of the fit measures how much of the double response is explained by the singles; a low value means a new response, called neomorphic here. The interaction magnitude ||d_AB - (d_A + d_B)|| / ||d_A + d_B|| measures the distance from pure addition. Bootstrap over genes gives standard errors for c1 and c2. The labels use tolerances (tol = 0.25 on coefficients, R^2 of at least 0.85) that you should set from your own noise level.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/124-double-perturbation-interaction/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "124-double-perturbation-interaction",
      "seed": 7,
      "n_genes": 300,
      "pairs": [
        {
          "scenario": "additive",
          "c1": 0.983,
          "c2": 0.973,
          "se_c1": 0.01,
          "se_c2": 0.01,
          "r2": 0.984,
          "interaction_magnitude": 0.128,
          "call": "additive"
        },
        {
          "scenario": "synergy",
          "c1": 1.612,
          "c2": 1.621,
          "se_c1": 0.015,
          "se_c2": 0.016,
          "r2": 0.987,
          "interaction_magnitude": 0.643,
          "call": "synergistic"
        },
        {
          "scenario": "buffering",
          "c1": 0.501,
          "c2": 0.485,
          "se_c1": 0.007,
          "se_c2": 0.007,
          "r2": 0.95,
          "interaction_magnitude": 0.52,
          "call": "buffering"
        },
        {
          "scenario": "A dominant",
          "c1": 0.979,
          "c2": -0.015,
          "se_c1": 0.011,
          "se_c2": 0.011,
          "r2": 0.971,
          "interaction_magnitude": 0.727,
          "call": "A dominant"
        },
        {
          "scenario": "B dominant",
          "c1": 0.002,
          "c2": 0.99,
          "se_c1": 0.009,
          "se_c2": 0.008,
          "r2": 0.98,
          "interaction_magnitude": 0.66,
          "call": "B dominant"
        },
        {
          "scenario": "neomorphic",
          "c1": 0.984,
          "c2": 1.01,
          "se_c1": 0.02,
          "se_c2": 0.022,
          "r2": 0.351,
          "interaction_magnitude": 1.357,
          "call": "neomorphic (new response)"
        }
      ]
    }

</details>

## Reading the result
The additive pair gives c = (0.983, 0.973) with an interaction magnitude of 0.128, which is the noise floor of this simulation, not a real interaction. Synergy by a factor of 1.6 gives (1.612, 1.621), buffering by 0.5 gives (0.501, 0.485), and the two dominance cases give (0.979, -0.015) and (0.002, 0.99). The neomorphic pair keeps coefficients near 1 but R^2 drops to 0.351 because the double adds a response in genes untouched by either single; its interaction magnitude is 1.357. All six are labelled correctly. Bootstrap standard errors are about 0.01.

## Use it in your own project
    from tool import fit_pair, bootstrap_se, classify_pair
    c1, c2, r2, resid = fit_pair(dA, dB, dAB)   # three (genes,) vectors of effects vs control
    se = bootstrap_se(dA, dB, dAB)

Use effects estimated on the same normalised scale, preferably restricted to genes that respond to at least one perturbation. Replicate the double and single measurements if you can: the residual then has a noise floor you can measure.

## Limits
Noise in the single-perturbation effects biases c1 and c2 towards zero (regression dilution), so low-signal pairs look like buffering. Genes are treated as independent, which they are not, so the bootstrap standard errors are optimistic. The linear form cannot describe interactions that act on only some genes; inspect the residual vector gene by gene for those.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
