# Methods Kit 122 — Separating effects of multiple guides per cell with a linear model

**Area:** Perturbation modelling · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

At high multiplicity of infection each cell carries several guides, so the cells that have guide A also carry other guides more often than average. The simple contrast between cells with and without A then contains the effects of those other guides. A linear model that includes every guide indicator separates them and gives a standard error for each effect.

**Background:** linear-model deconvolution of multiple perturbations per cell, as used for high-MOI Perturb-seq (Dixit et al., Cell 2016). This is a minimal NumPy least-squares version, not their pipeline.

## Where it helps
High-MOI Perturb-seq and CRISPRi/a screens with several guides per cell; any design where perturbations overlap in cells by construction (shared vectors, paired guides, combinatorial libraries). It is also the baseline against which fancier models of combined effects should be compared.

## How it works
Per gene, y = b0 + sum_g b_g c_g + gamma^T w + e, where c_g is 1 when the cell carries guide g and w holds covariates such as library size. Least squares gives the coefficient vector (X^T X)^-1 X^T y, residual variance s^2 = RSS / (n - p), and standard errors from the diagonal of s^2 (X^T X)^-1. The naive contrast mean(y | c_g = 1) - mean(y | c_g = 0) equals the regression coefficient only when the guide indicators are uncorrelated. With ridge > 0 the guide coefficients are shrunk (the intercept is not), which helps when two guides are almost always together.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/perturbation-modelling/122-multi-guide-linear-model/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "122-multi-guide-linear-model",
      "seed": 7,
      "n_cells": 3000,
      "guide_pair_cooccurrence": {
        "P(guide1 | guide0)": 0.667,
        "P(guide1 | no guide0)": 0.05
      },
      "true_effect_guide1_on_genes_0_4": 0.0,
      "naive_contrast_guide1_on_genes_0_4": -0.626,
      "regression_guide1_on_genes_0_4": 0.002,
      "true_effect_guide1_on_genes_5_9": -1.0,
      "naive_contrast_guide1_on_genes_5_9": -1.023,
      "regression_guide1_on_genes_5_9": -1.038,
      "mean_abs_error_all_effects": {
        "naive": 0.0745,
        "regression": 0.0433
      },
      "false_positive_rate_at_abs_z_gt_1.96": {
        "naive_t": 0.12,
        "regression": 0.036
      }
    }

</details>

## Reading the result
Guide 1 is carried by 67% of the cells that carry guide 0 and by 5% of the others, and guide 0 truly lowers genes 0-4 by 1. The naive contrast for guide 1 on genes 0-4 is -0.626 although its true effect there is zero; the regression gives 0.002. On genes 5-9, which guide 1 really lowers by 1, the regression gives -1.038. The mean absolute error over all guide-gene effects is 0.0433 for the regression and 0.0745 for the naive contrast. For truly null guide-gene pairs the regression z-scores exceed 1.96 in 3.6% of cases, close to the nominal 5%; the naive effects, divided by the same standard errors, do so in 12%.

## Use it in your own project
    from tool import design_matrix, fit_ols
    X = design_matrix(calls, covariates)        # calls: (cells, guides) 0/1; covariates: (cells, q)
    coef, se, df = fit_ols(Y, X)                # Y: (cells, genes) log-normalised expression
    effects = coef[1:1 + calls.shape[1]]        # (guides, genes)

For read counts use a negative binomial GLM (statsmodels, glmGamPoi or edgeR in R) with the same design. For thousands of genes the function is already vectorised over genes.

## Limits
Effects are assumed additive across guides in a cell; interactions between guides are not modelled (see items 124 and 125 for that). Two guides that always co-occur cannot be separated at all, and ridge only makes the split arbitrary. Gaussian standard errors on log-expression are approximate for sparse genes.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
