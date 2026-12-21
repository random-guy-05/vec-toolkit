# Methods Kit 069 — Estimating proliferation and death rates from gene signatures for growth terms

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

Population models and transport between time points need a growth rate for every cell. A practical estimate scores each cell on a proliferation signature and an apoptosis signature, maps the scores to bounded birth and death rates, and uses `exp((birth - death) dt)` as the expected number of descendants. This item implements the control-matched signature score, the rate map and the multiplier, and checks them on synthetic counts with planted dividing and dying cells.

**Background:** Signature scoring with expression-matched control genes, Tirosh et al., Science 2016 (the scheme behind Seurat's AddModuleScore and scanpy's score_genes); signature-derived birth and death rates as a growth prior for transport, Schiebinger et al., Cell 2019. This is a minimal NumPy implementation of the idea, not the published software.

## Where it helps
- Giving unbalanced transport (item 068) or population-balance models (item 078) a per-cell growth prior.
- Comparing proliferation between regions or stages of an embryo, or between a perturbation and its control.
- Any signature score where the signature genes are unusually high or low expressed (cell cycle, stress, hypoxia).

## How it works
1. Log-normalise counts: `x = log1p(counts / library size · 10^4)`.
2. Signature score with matched controls. Bin genes by mean expression (25 quantile bins). For each signature gene `g`, draw up to 50 control genes from its bin, excluding signature genes:

       score = mean_g [ x_g - mean(x over controls of g) ]

   Without controls, a signature made of highly expressed genes scores high in every cell. Keeping one control set per signature gene, rather than pooling the union of controls, keeps the bins weighted as in the signature; this matters when the signature crowds into a few bins of a small panel.
3. Robust z-score each signature (median and MAD), then map to bounded rates:

       birth = b0 + (b1 - b0) logistic(slope (z_p - c_p))
       death = d0 + (d1 - d0) logistic(slope (z_a - c_a))
       g = birth - death,   expected descendants after dt = exp(g dt)

The bounds, centres and slope are modelling choices, not estimates; set them from known doubling times of your system where you can.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/069-growth-rates-from-signatures/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "069-growth-rates-from-signatures",
      "seed": 7,
      "n_cells": 1500,
      "n_genes": 600,
      "auc_proliferation_score_vs_proliferating": 0.9722,
      "auc_apoptosis_score_vs_apoptotic": 0.9787,
      "null_signature_of_highly_expressed_genes": {
        "mean_raw_minus_global_mean": 1.3997,
        "mean_control_subtracted": 0.015
      },
      "mean_net_growth_by_state": {
        "quiescent": 0.077,
        "proliferating": 0.5477,
        "apoptotic": -0.6974
      },
      "mean_expected_descendants_dt_1": {
        "quiescent": 1.0974,
        "proliferating": 1.786,
        "apoptotic": 0.5316
      },
      "rate_bounds_respected": true
    }

</details>

## Reading the result
In 1500 synthetic cells over 600 genes, proliferating cells raise a 30-gene proliferation signature 1.3-fold and apoptotic cells raise a 30-gene apoptosis signature 1.4-fold. The proliferation score separates proliferating cells with AUC 0.9722 and the apoptosis score separates apoptotic cells with AUC 0.9787. A null signature of 30 highly expressed genes with no biology behind it sits 1.3997 above the global mean when scored raw, but 0.015 after control subtraction. Mean net growth is 0.077 for quiescent, 0.5477 for proliferating and -0.6974 for apoptotic cells, so after one time unit a cell is expected to leave 1.0974, 1.786 and 0.5316 descendants on average. All rates stay inside their bounds.

## Use it in your own project
    from tool import log_normalise, module_score, rates_from_scores, expected_descendants
    X = log_normalise(counts)                         # counts: (n_cells, n_genes)
    sp = module_score(X, prolif_idx, rng)             # prolif_idx: column indices of signature genes
    sa = module_score(X, apop_idx, rng)
    birth, death, g = rates_from_scores(sp, sa)
    w = expected_descendants(g, dt)                   # (n_cells,) growth multipliers

Use established gene lists (for example cell-cycle S and G2/M genes, and apoptosis genes) mapped to your panel. For large data, scanpy's `score_genes` does the scoring on sparse matrices; Waddington-OT and moscot accept the resulting growth rates directly.

## Limits
The rate map is an assumption: a signature score is a proxy for cycling, not a measured rate, and apoptosis signatures are weak in most scRNA data because dying cells are lost during dissociation. With few genes per bin (small targeted panels) the control sets overlap heavily and the correction is noisier. Robust z-scores are relative to the cells you pass in, so score all time points together if rates should be comparable.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
