# Methods Kit 095 — Genes that change with distance to a tissue boundary

**Area:** spatial-methods · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Test for spatial expression trends toward or away from a segmented tissue boundary. The example fits within-specimen slopes and separates them from specimen-level shifts.

**Background:** Partial regression by residualisation, Frisch & Waugh, Econometrica 1933. Permutation inference with exchangeability blocks, Winkler et al., NeuroImage 2014. This example uses nearest polyline segments and a specimen fixed-effect model.

## Where it helps

Profile expression near a tissue edge, lumen or compartment border. Repeated specimens can differ in section size and expression level, so fit gradients within each specimen before pooling.

## How it works

Project each cell onto every finite boundary segment, clip the projection to the segment and keep the shortest distance. Centre distances and expression within each specimen to remove its intercept. Regress residual expression on residual distance and permute distance only within specimens.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/095-genes-vs-boundary-distance/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "095-genes-vs-boundary-distance",
      "seed": 7,
      "planted_slopes": [
        -1.2,
        0.0,
        1.8
      ],
      "unadjusted_slopes": [
        -0.078,
        1.891,
        2.613
      ],
      "specimen_adjusted_slopes": [
        -1.184,
        -0.031,
        1.801
      ],
      "within_specimen_permutation_p": [
        0.005,
        0.415,
        0.005
      ]
    }

</details>

## Reading the result

The unadjusted slope for the null gene is 1.891 because specimen size and expression shift together. The adjusted slope is −0.031 and the permutation p-value is 0.415. The two planted trends are recovered.

## Use it in your own project

Compute distances with `distance_to_boundary(coordinates, polyline)` for each section, then pass distances, an (n, genes) expression matrix and (n,) specimen labels to `boundary_trend`. Use Shapely for complex two-dimensional geometries and statsmodels for richer regression designs.

## Limits

This test assumes within-specimen cell exchangeability under the null. Spatial dependence, uneven sampling and nonlinear distance responses require a model or null designed for that structure.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
