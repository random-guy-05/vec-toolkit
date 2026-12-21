# Methods Kit 010 — Regressing out a covariate that is confounded with biology

**Area:** preprocessing · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

Regressing every gene on a technical covariate (log total counts, mitochondrial fraction, a batch or stress score) and keeping the residuals is a routine preprocessing step. When that covariate also differs between cell types, the regression takes part of the type difference with it. This item derives exactly how much is lost, checks the formula on simulated cells over a sweep of confounding strengths, and shows the fix: put the biology in the design matrix and remove only the covariate's column.

**Background:** Covariate regression of expression as offered in Seurat's scaling step (Satija et al., Nature Biotechnology 2015); the algebra is the Frisch–Waugh–Lovell theorem (Frisch & Waugh, Econometrica 1933; Lovell, JASA 1963). The related danger of correcting with an unbalanced design is discussed by Nygaard, Rødland & Hovig, Biostatistics 2016. This is a minimal NumPy illustration, not any package's code.

## Where it helps
Any scRNA-seq or spatial dataset where a "technical" covariate is partly biological: cardiomyocytes and other mitochondria-rich cells have a high mitochondrial fraction, large or highly transcribing cells have more total counts, cycling cells have more RNA, and in time courses depth often changes with stage. Before regressing such a covariate out, compute its R² with the cell types or stages you care about; the formula below tells you what fraction of their difference will survive.

## How it works
Let `t` be a 0/1 type indicator and `c` a covariate, and suppose a gene follows `y = a t + b c + noise`. Regressing `y` on `[1, c]` only gives the slope

    b_naive = b + a * cov(t, c) / var(c)

so the covariate coefficient absorbs some biology. Taking residuals `y - b_naive c` and comparing type means gives, exactly for in-sample OLS without noise,

    gap_after = a * (1 - R^2(t, c))

because the residual of `t` on `[1, c]` keeps only the part of `t` that `c` cannot predict. Genes with no covariate effect (`b = 0`) lose the same fraction, since the loss comes through `t`, not through `b`.

The fix is to fit `y ~ 1 + c + t` and subtract only `b_hat c`. This is the same as regressing on `c` within each type (Frisch–Waugh–Lovell), keeps `a` and removes `b c`. It fails when `c` is a function of `t` (`R^2 = 1`): the design is rank deficient and the two effects cannot be separated by any method. In practice `t` is often a clustering made from the same data, so the fix relies on clusters that are not themselves driven by the covariate.

The demo has 800 cells (40% type 1) and three gene groups: type effect only (`a = 1`), covariate effect only (`b = 0.8`), and both. The covariate is shifted by 0 to 4 SD in type 1.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/010-regressing-confounded-covariate/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "010-regressing-confounded-covariate",
      "seed": 7,
      "true_type_gap": 1.0,
      "true_covariate_coef": 0.8,
      "sweep": [
        {
          "covariate_shift_sd": 0.0,
          "r2_type_vs_covariate": 0.001,
          "type_gap_kept_fraction": {
            "predicted_1_minus_r2": 0.999,
            "naive_regression": 1.005,
            "type_in_design": 1.006
          },
          "covariate_coef_mean_true_0.8": {
            "naive_regression": 0.795,
            "type_in_design": 0.805
          },
          "spurious_covariate_coef_on_type_only_genes": -0.018
        },
        {
          "covariate_shift_sd": 0.5,
          "r2_type_vs_covariate": 0.038,
          "type_gap_kept_fraction": {
            "predicted_1_minus_r2": 0.962,
            "naive_regression": 0.967,
            "type_in_design": 1.006
          },
          "covariate_coef_mean_true_0.8": {
            "naive_regression": 0.851,
            "type_in_design": 0.805
          },
          "spurious_covariate_coef_on_type_only_genes": 0.092
        },
        {
          "covariate_shift_sd": 1.0,
          "r2_type_vs_covariate": 0.161,
          "type_gap_kept_fraction": {
            "predicted_1_minus_r2": 0.839,
            "naive_regression": 0.844,
            "type_in_design": 1.005
          },
          "covariate_coef_mean_true_0.8": {
            "naive_regression": 0.893,
            "type_in_design": 0.805
          },
          "spurious_covariate_coef_on_type_only_genes": 0.175
        },
        {
          "covariate_shift_sd": 2.0,
          "r2_type_vs_covariate": 0.455,
          "type_gap_kept_fraction": {
            "predicted_1_minus_r2": 0.545,
            "naive_regression": 0.548,
            "type_in_design": 1.005
          },
          "covariate_coef_mean_true_0.8": {
            "naive_regression": 0.923,
            "type_in_design": 0.805
          },
          "spurious_covariate_coef_on_type_only_genes": 0.237
        },
        {
          "covariate_shift_sd": 4.0,
          "r2_type_vs_covariate": 0.777,
          "type_gap_kept_fraction": {
            "predicted_1_minus_r2": 0.223,
            "naive_regression": 0.224,
            "type_in_design": 1.003
          },
          "covariate_coef_mean_true_0.8": {
            "naive_regression": 0.902,
            "type_in_design": 0.805
          },
          "spurious_covariate_coef_on_type_only_genes": 0.198
        }
      ],
      "covariate_equal_to_type": "not identifiable: design is rank deficient: the covariate is a function of the other columns"
    }

</details>

## Reading the result
With no shift, `R^2` is 0.001 and the type gap is kept (1.005). As the shift grows, the naive regression keeps 0.967, 0.844, 0.548 and 0.224 of the gap, against predicted `1 - R^2` values of 0.962, 0.839, 0.545 and 0.223; the small differences are noise. With the type in the design the kept fraction stays at 1.003 to 1.006 throughout, and the covariate coefficient is estimated at 0.805 (true 0.8) while the naive fit inflates it to as much as 0.923. Genes that have no covariate effect at all get a spurious covariate slope of up to 0.237 under the naive fit, which is the biology being attributed to the covariate. When the covariate is an exact function of the type, the joint fit refuses with a rank-deficiency error.

## Use it in your own project
`Y` is `(cells, genes)` log-normalised expression. Build designs with `design(c)` or `design(c, type_indicator, ...)` and call `regress_out(Y, C, remove=[1])`; `remove` lists the design columns to subtract (here the covariate), the rest stay in the data. `r2_type_covariate(t, c)` gives the expected kept fraction `1 - R^2` for a binary grouping; for several types use the R² of `c` on one-hot type indicators. For large data the same design-matrix idea is available as `vars.to.regress` in Seurat or `scanpy.pp.regress_out`; for count data prefer putting the covariate in a GLM (for example sctransform's model) over residualising log values.

## Limits
Linear, additive effects with a binary type; real covariate effects can be non-linear or type-specific (an interaction term would be needed). The exact formula holds for in-sample OLS on noise-free data; with noise it holds in expectation. Including the type in the design assumes the type labels are right and are not themselves caused by the covariate.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
