# Methods Kit 084 — Spatially variable genes with a kernel covariance test

**Area:** spatial-methods · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A spatially variable gene is one whose expression is more similar at nearby locations than at distant ones. This item tests that for every gene at once with a variance-component score test: no model fitting per gene, one eigen-decomposition per kernel, p-values from Imhof's inversion, several length scales combined by the Cauchy rule, and covariates (such as sequencing depth) regressed out so that technical gradients are not mistaken for biology.

**Background:** Kernel variance-component score test, as in SKAT (Wu et al., American Journal of Human Genetics 2011) and applied to spatial genes in SPARK (Sun, Zhu & Zhou, Nature Methods 2020); weighted chi-square tail by Imhof, Biometrika 1961; Cauchy combination, Liu & Xie, JASA 2020. A minimal NumPy implementation of the idea in SPARK, with Gaussian (not count) noise.

## Where it helps
Spot-based or imaging-based spatial transcriptomics, a 3D embryo with cell coordinates, or a spatial atlas where you need a first list of genes with spatial structure (to define domains, to pick markers for registration, or to check that a simulated tissue has spatial structure in the right genes). It scales to thousands of genes because the expensive part depends only on the coordinates.

## How it works
For one gene, y = X b + s + e with X the covariates (intercept, log library size, batch...), s ~ N(0, tau K) a spatial effect with kernel K, e ~ N(0, sigma^2 I). The score statistic for H0: tau = 0 is

    Q = e_hat' K e_hat / sigma_hat^2,   e_hat = M y,  M = I − X (X'X)^-1 X'

Under H0 (treating sigma_hat^2 as known) Q is distributed as sum_i lambda_i z_i^2 with z_i iid N(0, 1) and lambda_i the eigenvalues of M K M. Its tail is computed by Imhof's formula

    P(Q > x) = 1/2 + (1/pi) * int_0^inf sin(theta(u)) / (u rho(u)) du,
    theta(u) = (1/2) sum_i arctan(lambda_i u) − x u / 2,  rho(u) = prod_i (1 + lambda_i^2 u^2)^(1/4).

The x-free parts of the integrand are cached per spectrum, so all genes cost one matrix product. A Gaussian kernel exp(−d^2 / 2 l^2) is sensitive to patterns near scale l, so several l are tested and their p-values combined with the Cauchy rule T = sum_k w_k tan((0.5 − p_k) pi), p = 1/2 − arctan(T)/pi, which stays valid under the strong dependence between kernels. p-values are floored at 1e-8 (numerical accuracy of the integral).

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/084-svg-kernel-covariance-test/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "084-svg-kernel-covariance-test",
      "seed": 7,
      "n_spots": 300,
      "kernel_lengths": [
        0.05,
        0.12,
        0.3
      ],
      "null_genes": {
        "rejection_rate_at_0.05_per_kernel": [
          0.033,
          0.033,
          0.053
        ],
        "rejection_rate_at_0.05_combined": 0.027,
        "mean_p_combined": 0.519
      },
      "planted": {
        "gradient": {
          "p_per_kernel": [
            0.202,
            0.018,
            0.00263
          ],
          "p_combined": 0.00683
        },
        "hotspot": {
          "p_per_kernel": [
            1e-08,
            1e-08,
            7.25e-08
          ],
          "p_combined": 1.4e-08
        },
        "stripes": {
          "p_per_kernel": [
            7.68e-05,
            0.236,
            0.677
          ],
          "p_combined": 0.00023
        },
        "gradient_along_y": {
          "p_per_kernel": [
            1e-08,
            1e-08,
            1e-08
          ],
          "p_combined": 1e-08
        }
      },
      "depth_only_genes_flagged_at_0.05": {
        "without_covariate": 1.0,
        "with_log_library_covariate": 0.033
      },
      "imhof_versus_monte_carlo": {
        "tail_probability_target": [
          0.5,
          0.1,
          0.01
        ],
        "imhof": [
          0.5004,
          0.1007,
          0.0099
        ],
        "monte_carlo": [
          0.5,
          0.1,
          0.01
        ]
      }
    }

## Reading the result
- **150 null genes (with the depth covariate):** rejection rates at 0.05 are 0.033, 0.033 and 0.053 for the three kernels and 0.027 after combination, with mean combined p 0.519; the test is calibrated (slightly conservative after combination).
- **Planted patterns:** the hotspot and the y-gradient reach the 1e-8 floor. The stripes (period 0.25) are found only by the shortest kernel (p = 7.68e-05 at l = 0.05, against 0.236 and 0.677 at longer l); the combination keeps that signal (0.00023). The x-gradient is weaker (combined p = 0.00683) because the depth covariate itself varies along x and absorbs part of it, a real cost of adjusting for a confounded covariate.
- **Depth-only genes:** genes that follow sequencing depth (which varies across the tissue) are all flagged without the covariate (1.0) and almost none with it (0.033).
- **Imhof check:** at the Monte Carlo 50%, 90% and 99% points the Imhof tail is 0.5004, 0.1007 and 0.0099.

## Use it in your own project
- `kernel_score_test(Y, coords, length, covariates=None)`: `Y` is `(n_spots, n_genes)` normalised, log-transformed expression; `coords` `(n_spots, 2 or 3)`; `covariates` `(n_spots, p)` without the intercept. Returns p-values and Q.
- `svg_test(Y, coords, lengths, covariates)` returns per-kernel p-values `(n_genes, n_kernels)` and the Cauchy-combined p-values. Choose lengths from about one spot spacing to a third of the tissue size.
- `WeightedChi2(lam).sf(x)` and `cauchy_combination(P)` are general-purpose.

Apply Benjamini–Hochberg to the combined p-values. Memory is O(n^2) for the kernel, so this is for up to a few thousand spots; for larger data subsample spots, use SPARK-X (linear-time kernels) or a Nyström approximation. Production options: SPARK / SPARK-X (R) and squidpy's spatial autocorrelation tools.

## Limits
Gaussian noise on transformed data, not a count model (SPARK uses a Poisson mixed model). The plug-in sigma^2 makes the null approximate in small samples. Kernels are isotropic and stationary. A spatially varying cell-type composition makes many genes "spatially variable" for compositional reasons; add composition covariates if you want genes that vary within a cell type.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
