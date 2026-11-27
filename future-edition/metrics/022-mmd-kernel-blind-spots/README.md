# Toolkit 022 — Which differences an MMD kernel can and cannot see

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

An MMD score is only as informative as its kernel. This item builds three predictions (mean shift, variance change, and a shape-only change with matched mean and covariance) and shows which of four kernels detects each one against a noise threshold.

This is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definition.

## Why it matters for the next edition
A submission can match per-gene means and covariances and still have the wrong cell-state structure, for example bimodal where the truth is unimodal. Whether the metric registers that depends on the kernel. Participants comparing local scorers, and organisers writing a metric spec for temporal scRNA or perturbation tasks, should know what a given kernel can and cannot distinguish.

## What the tool does
Biased (V-statistic) MMD^2: `mean Kxx + mean Kyy - 2 mean Kxy`, with four kernels:
- linear `a.b`: exactly `|mean_x - mean_y|^2`;
- degree-2 polynomial `(a.b + 1)^2`: sees means and covariances only;
- Gaussian at the median bandwidth, and at a quarter of it.

`match_moments` affinely maps a sample so its empirical mean and covariance equal a reference. The "shape-only" prediction is a three-gene bimodal sample moment-matched to the truth. The detection threshold for each kernel is mean + 4 SD of MMD^2 over 20 null replicates, which are Gaussian samples moment-matched to the truth, so the threshold reflects only noise beyond second moments.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/022-mmd-kernel-blind-spots/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "022-mmd-kernel-blind-spots",
      "seed": 7,
      "gaussian_median_sigma": 3.8105,
      "null_threshold_mean_plus_4sd_moment_matched": {
        "linear": 0.0,
        "poly2": 0.0,
        "gaussian_median": 0.000139,
        "gaussian_quarter_median": 0.004049
      },
      "results": {
        "mean_shift": {
          "linear": {
            "mmd2": 0.531253,
            "detected": true
          },
          "poly2": {
            "mmd2": 1.469957,
            "detected": true
          },
          "gaussian_median": {
            "mmd2": 0.020196,
            "detected": true
          },
          "gaussian_quarter_median": {
            "mmd2": 0.005818,
            "detected": true
          }
        },
        "variance_change": {
          "linear": {
            "mmd2": -0.0,
            "detected": false
          },
          "poly2": {
            "mmd2": 8.302584,
            "detected": true
          },
          "gaussian_median": {
            "mmd2": 0.017333,
            "detected": true
          },
          "gaussian_quarter_median": {
            "mmd2": 0.006484,
            "detected": true
          }
        },
        "shape_only_bimodal": {
          "linear": {
            "mmd2": 0.0,
            "detected": false
          },
          "poly2": {
            "mmd2": 0.0,
            "detected": false
          },
          "gaussian_median": {
            "mmd2": 0.000102,
            "detected": false
          },
          "gaussian_quarter_median": {
            "mmd2": 0.005664,
            "detected": true
          }
        }
      },
      "linear_equals_sq_mean_diff": {
        "linear_mmd2": 0.53125324,
        "sq_mean_diff": 0.53125324
      },
      "note": "illustrative reimplementation; check veckit for the official definition"
    }

## Reading the result
- Linear MMD^2 for the mean shift is 0.531253 and equals the squared mean difference (0.53125324 both ways). For the variance change it is 0.0 (same empirical mean), and for the shape-only case also 0.0. Both are undetected.
- The polynomial kernel detects the variance change (MMD^2 8.302584, threshold effectively 0) but returns 0.0 for the shape-only case, whose mean and covariance match the truth by construction.
- The Gaussian kernel at the median bandwidth (sigma 3.8105) detects mean and variance changes but not the shape-only case (0.000102 against a threshold of 0.000139).
- Only the Gaussian kernel at a quarter of the median detects the shape-only case: 0.005664 against a threshold of 0.004049, a margin of about 1.4x.
- Moment-matched nulls make the linear and polynomial thresholds collapse to the 1e-9 floor, so for those kernels "detected" means "not exactly zero". Treat those flags as structural, not statistical.

## Use it on your own predictions
    from tool import mmd2_v, k_linear, k_poly2, k_gauss, match_moments
    v = mmd2_v(pred, truth, lambda a, b: k_gauss(a, b, 0.25 * sigma))   # pred, truth: (cells, genes)
    null = [mmd2_v(match_moments(rng.normal(size=truth.shape), truth), truth, kern) for _ in range(20)]

`mmd2_v(x, y, kernel)` takes a kernel function of two arrays. `k_gauss(a, b, sigma)`, `k_linear(a, b)` and `k_poly2(a, b, c=1.0)` are provided. `match_moments(src, ref)` needs more cells than genes (it uses a Cholesky factor of the covariance). Build a null from your own data to see what "detected" means for your kernel.

## Limits
- The shape-only scenario is one construction (three bimodal genes in 8 dimensions). Other kinds of shape change may behave differently.
- The detection rule (mean + 4 SD, 20 replicates) is a rough screen, not a calibrated test.
- A V-statistic is used here, so values are positive by construction and not directly comparable with the unbiased MMD in item 021.
- The official metric's kernel may differ from all four.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
