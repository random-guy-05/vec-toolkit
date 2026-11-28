# Methods Kit 112 — Smoothed bootstrap (kernel density) sampling of cells

**Area:** generative · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

The simplest generator of "more cells like these" is to resample the cells you have. The plain bootstrap does that, but every generated cell is an exact copy of a real one. The smoothed bootstrap adds Gaussian noise to each resampled cell, which is the same as sampling from a kernel density estimate (KDE). This item implements both, the variance-corrected version that keeps the covariance, and two ways to pick the bandwidth.

**Background:** The bootstrap (Efron, Annals of Statistics 1979); the smoothed bootstrap and its variance correction (Silverman & Young, Biometrika 1987); kernel density estimation and the normal-reference bandwidth rule (Silverman, *Density Estimation for Statistics and Data Analysis*, Chapman & Hall 1986). This is a minimal NumPy implementation of these ideas.

## Where it helps
- Augmenting a small population of cells (a rare state, a single specimen) in a low-dimensional space such as a few principal components, without producing exact duplicates.
- A non-parametric baseline generator: any learned generative model of cells (items 104, 107, 109–111) should beat a smoothed bootstrap on held-out data before it is trusted.
- A KDE log-density that can rank how typical new cells are relative to a reference population.

## How it works
- Plain bootstrap: y = x_i with i drawn uniformly. Its covariance is the empirical covariance S (divisor n).
- Smoothed bootstrap: y = x_i + e, e ~ N(0, H) with H = h^2 S. This samples exactly from the KDE f_hat(y) = (1/n) sum_i N(y; x_i, H), and its covariance is S + H = (1 + h^2) S.
- Variance-corrected: y = m + (x_i - m + e) / sqrt(1 + h^2), with m the mean. Mean m and covariance S are kept exactly; the shape is still smoothed.
- Bandwidth. Silverman's normal-reference factor h = (4/(d+2))^(1/(d+4)) n^(-1/(d+4)) is optimal for Gaussian data. Leave-one-out (LOO) likelihood instead picks the h that maximises the mean of log f_hat_{-i}(x_i), where cell i is left out of its own density estimate. Both shrink as n grows.
- The KDE is evaluated with whitened (Mahalanobis) distances and a log-sum-exp, so it is stable in several dimensions.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generative/112-smoothed-bootstrap-kde/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "112-smoothed-bootstrap-kde",
      "seed": 7,
      "training_cells": 300,
      "dims": 5,
      "generated_cells": 1500,
      "bandwidth_factor": {
        "silverman_rule": 0.499,
        "leave_one_out": 0.585
      },
      "expected_trace_ratio_smoothed": 1.342,
      "held_out_mean_log_density": {
        "kde_silverman": -5.394,
        "kde_leave_one_out": -5.329
      },
      "samplers": {
        "plain_bootstrap": {
          "exact_copies_of_training_cells": 1.0,
          "covariance_trace_ratio": 1.015,
          "energy_distance_to_held_out": 0.0254
        },
        "smoothed": {
          "exact_copies_of_training_cells": 0.0,
          "covariance_trace_ratio": 1.343,
          "energy_distance_to_held_out": 0.0448
        },
        "smoothed_corrected": {
          "exact_copies_of_training_cells": 0.0,
          "covariance_trace_ratio": 1.015,
          "energy_distance_to_held_out": 0.0285
        },
        "fresh_real_sample": {
          "exact_copies_of_training_cells": 0.0,
          "covariance_trace_ratio": 1.07,
          "energy_distance_to_held_out": 0.0069
        }
      }
    }

## Reading the result
The training population is 300 cells from two states in a five-dimensional PCA-like space; each sampler generates 1500 cells, compared with 1500 held-out cells from the same population.

- Bandwidth: Silverman's rule gives h = 0.499 and leave-one-out likelihood picks 0.585. The LOO choice also gives the better held-out KDE log-density (-5.329 against -5.394 per cell), so here the data favour slightly more smoothing than the Gaussian rule.
- The plain bootstrap returns exact copies of training cells for every generated cell (fraction 1.0). Both smoothed samplers produce no copies (0.0).
- The uncorrected smoothed bootstrap inflates the covariance trace by 1.343, matching the expected 1 + h^2 = 1.342. The corrected version brings it back to 1.015, the same as the plain bootstrap (which reproduces the training covariance; the fresh real sample sits at 1.07 because the training set itself is a finite sample).
- Energy distance to held-out cells: plain 0.0254, corrected 0.0285, uncorrected 0.0448, against 0.0069 for a fresh real sample. The extra spread of the uncorrected sampler is visible; the correction removes most of that cost while still producing new cells. All three generators are limited by having only 300 training cells, which is why each is well above the fresh-sample value.

## Use it in your own project
- `smoothed_bootstrap(x, m, h, rng, corrected=False)` returns (m, d) generated cells from training cells `x` (n, d).
- `loo_bandwidth(x, hs=None)` returns the LOO-best factor and the LOO curve; `silverman_h(n, d)` gives the rule-of-thumb factor.
- `kde_logpdf(y, x, h)` gives log-densities of rows `y` under the KDE of `x`.
- Work in a low-dimensional space (5–20 principal components or an embedding) and decode back to genes with the loadings if needed (as in item 104). Fit per cell state or per condition if states differ a lot in spread, since a single H uses one shape for all of them.
- The LOO step costs O(n^2) memory; above a few thousand cells subsample for bandwidth selection, or use scikit-learn's `KernelDensity` (tree-based) and its cross-validation tools.

## Limits
- A KDE with one bandwidth matrix over-smooths tight states and under-smooths broad ones; adaptive bandwidths fix this but are not implemented.
- KDEs degrade quickly with dimension; on thousands of genes they effectively return the plain bootstrap plus noise.
- Smoothing cannot create structure absent from the data: generated cells stay near observed cells, so it does not extrapolate to new conditions.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
