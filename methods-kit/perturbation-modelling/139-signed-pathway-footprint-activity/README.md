# Methods Kit 139 — Pathway-footprint activity scores for perturbations

**Area** Perturbation modelling · **Kind** build · **Dependencies** NumPy

Summarize observed response effects using a signed prior footprint and a stratified gene-label null. Positive and negative footprint weights represent expected directions of change.

**Background** Schubert et al., Nature Communications, 2018, developed pathway responsive genes for activity inference (PROGENy). This example uses the idea of signed footprints with a simple permutation diagnostic.

## Where it helps

Use a predefined footprint to compare observed cell response profiles across samples while accounting for broad differences in measured gene detectability.

## How it works

Take the signed weighted sum of standardized effects and divide by the Euclidean norm of the footprint. Shuffle the effect vector within detectability strata to compare the observed value with random gene assignments that preserve those strata.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/139-signed-pathway-footprint-activity/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "signed_scores": [
        8.2919,
        -0.553,
        -0.7177
      ],
      "two_sided_permutation_p_values": [
        0.0025,
        0.5875,
        0.485
      ]
    }

</details>

## Reading the result

A footprint planted in the observed effects produces a large signed score relative to its stratified null. Unrelated footprints are included for comparison.

## Use it in your own project

`footprint_scores(effect, weights)` takes a (genes,) vector and (pathways, genes) signed weights. `permutation_pvalues` additionally takes one detectability label per gene. Use decoupler to apply curated footprints at scale.

## Limits

The null assumes comparable genes are exchangeable. Correlated genes can violate this assumption. Report the prior source and use biological replicates for inference about treatment effects.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
