# Methods Kit 073 — Testing genes for association with pseudotime using splines

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** <10 s · **Dependencies:** NumPy

This example fits smooth expression curves along a single ordered lineage. Repeated permutations estimate whether the observed variance explained is unusually large.

**Background:** Spline-based trajectory expression analysis, Van den Berge et al., Nature Communications 2020 (tradeSeq). This example implements the core ideas in NumPy.

## Where it helps

Find genes with gradual or transient expression patterns after computing an independently supported pseudotime coordinate.

## How it works

Rescale pseudotime, place knots at its quartiles, and fit a cubic regression spline with truncated-power terms max(t-k, 0)^3. Compare its explained variance to the same fit under shuffled cell rows using a plus-one finite permutation p-value.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/073-spline-pseudotime-association/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "genes": [
        "increasing",
        "transient",
        "independent"
      ],
      "variance_explained": [
        0.819,
        0.859,
        0.069
      ],
      "permutation_p": [
        0.005,
        0.005,
        0.34
      ]
    }

</details>

## Reading the result

Both changing genes explain substantially more variance than the independent control. The transient curve can be missed by a linear slope.

## Use it in your own project

Call `association(time, expression, rng, n_permutations=199)` with a cell vector and a cells-by-genes matrix. Use tradeSeq or mgcv for count models, multiple lineages, and covariates.

## Limits

Permutations require exchangeable rows under the null. Apply appropriate specimen blocking and multiple-testing correction in real studies, and account for pseudotime estimated from the same genes.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
