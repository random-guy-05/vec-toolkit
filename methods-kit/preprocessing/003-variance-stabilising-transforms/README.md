# Methods Kit 003 — Variance-stabilising transforms compared: log1p, shifted log, acosh and residuals

**Area:** preprocessing · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

Count noise grows with the mean. A transform that gives every gene the same noise level lets PCA, distances and linear models treat genes evenly. This item compares log(1+x), a shifted log whose pseudo-count is matched to the dispersion, the delta-method acosh transform for negative-binomial noise, and Pearson residuals. Variances are computed exactly from the negative-binomial pmf, so differences are not sampling noise.

**Background:** Delta-method variance-stabilising transforms for the negative binomial (as used for count data in DESeq, Anders & Huber, Genome Biology 2010); shifted-log pseudo-count 1/(4 alpha) and transformation comparison, Ahlmann-Eltze & Huber, Nature Methods 2023; Pearson residuals, Lause et al., Genome Biology 2021. This is a teaching comparison, not a reimplementation of those papers' benchmarks.

## Where it helps
Choosing the input to PCA, clustering or a regression on scRNA-seq or imaging counts. The comparison tells you which genes a transform will over- or under-weight: one with strongly mean-dependent variance lets highly expressed genes dominate distances. Change `alpha` to the overdispersion typical of your assay (a few hundredths for deeply sequenced cells, larger for noisy ones) to see how much the choice matters for your data.

## How it works
Counts follow `Var(x) = mu + alpha mu^2`. By the delta method, `g(x)` has variance about 1 when `g'(mu) = 1/sqrt(mu + alpha mu^2)`, which integrates to

    g(x) = acosh(2 alpha x + 1) / sqrt(alpha)

and tends to `2 sqrt(x)` as `alpha` goes to 0 (the Poisson square-root transform). A log with pseudo-count `1/(4 alpha)` has the same behaviour for large x up to a scale. log(1+x) uses a fixed pseudo-count and so is tuned to alpha = 1/4. Pearson residuals standardise by the model's mean and sd; their variance is 1 only if the mean and dispersion are correct, which here they are by construction (the best case).

The variance of each transform is the exact sum over the pmf of `(f(k) - E f)^2 p(k)`. The delta method is a first-order approximation, so the acosh variance is near 1, not exactly 1, and drifts with alpha.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/preprocessing/003-variance-stabilising-transforms/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "003-variance-stabilising-transforms",
      "seed": 7,
      "alpha": 0.1,
      "exact_variance_by_mean": {
        "mu=0.1": {
          "log1p": 0.045,
          "shifted_log": 0.011,
          "acosh": 0.35,
          "pearson_residual": 1.0
        },
        "mu=0.3": {
          "log1p": 0.117,
          "shifted_log": 0.03,
          "acosh": 0.863,
          "pearson_residual": 1.0
        },
        "mu=1": {
          "log1p": 0.252,
          "shifted_log": 0.077,
          "acosh": 1.567,
          "pearson_residual": 1.0
        },
        "mu=3": {
          "log1p": 0.294,
          "shifted_log": 0.129,
          "acosh": 1.433,
          "pearson_residual": 1.0
        },
        "mu=10": {
          "log1p": 0.195,
          "shifted_log": 0.139,
          "acosh": 1.094,
          "pearson_residual": 1.0
        },
        "mu=30": {
          "log1p": 0.137,
          "shifted_log": 0.122,
          "acosh": 1.057,
          "pearson_residual": 1.0
        },
        "mu=100": {
          "log1p": 0.115,
          "shifted_log": 0.111,
          "acosh": 1.052,
          "pearson_residual": 1.0
        },
        "mu=300": {
          "log1p": 0.108,
          "shifted_log": 0.107,
          "acosh": 1.052,
          "pearson_residual": 1.0
        }
      },
      "max_over_min_variance": {
        "mu_ge_3": {
          "log1p": 2.722,
          "shifted_log": 1.299,
          "acosh": 1.362,
          "pearson_residual": 1.0
        },
        "all_means": {
          "log1p": 6.533,
          "shifted_log": 12.636,
          "acosh": 4.477,
          "pearson_residual": 1.0
        }
      },
      "with_unequal_depth_sd0.5_mu30": {
        "acosh": 1.148,
        "shifted_log": 0.133,
        "log1p": 0.15,
        "pearson_residual_true_depth": 0.996
      },
      "with_equal_depth_mu30": {
        "acosh": 1.055,
        "shifted_log": 0.122,
        "log1p": 0.137,
        "pearson_residual_true_depth": 0.993
      }
    }

## Reading the result
At alpha = 0.1, the exact variance of acosh is 0.350 at mu = 0.1, 1.567 at mu = 1 and 1.052 at mu = 300: close to 1 for means of about 10 and above, and unstable below mu = 3 where counts are discrete and mostly zero. The variance of log(1+x) is 0.045, 0.252, 0.294 and then falls to 0.108 at mu = 300, so it first rises and then falls with expression, a max/min ratio of 6.5 over the whole range and 2.7 for mu of 3 and above. The shifted log is flat for mu of 3 and above (ratio 1.30) but its variance level is only about 0.11-0.14 and it collapses at low means (ratio 12.6 over the whole range); acosh has ratios 1.36 and 4.5. With unequal depths (sd 0.5 on the log scale) at mu = 30, the variance of acosh on depth-normalised counts moves from 1.055 to 1.148, while Pearson residuals computed with the true depth stay at 0.996: depth noise has to be modelled, not just divided out.

## Use it in your own project
`acosh_vst(x, alpha)`, `shifted_log(x, alpha)` and `log1p_transform(x)` take depth-normalised counts of any shape. `exact_variance(f, mu, alpha)` evaluates any transform `f` on a negative binomial with the given mean and dispersion, so you can test a transform of your own before using it. Estimate `alpha` per dataset (for example from the mean-variance trend of counts); with real data prefer the Pearson-residual item in this area or scTransform. Production routes: `scanpy.pp.log1p`, scTransform, or `transformGamPoi` in R.

## Limits
One dispersion for all genes, equal-depth exact calculations, and a single negative-binomial family. Real data have gene-specific dispersion, zero inflation from technology, and depth that cannot be divided out perfectly. Low-mean genes (mu below 1) are not stabilised by any of these transforms.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
