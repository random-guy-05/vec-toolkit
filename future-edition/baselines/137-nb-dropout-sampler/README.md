# Toolkit 137 — Sampling count cells from predicted means: Poisson vs a moment-fitted negative binomial

**Area:** baselines · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When a baseline predicts mean counts per type and gene, it still has to draw integer counts for each output cell. Drawing them as Poisson around the mean is the obvious choice and it is wrong for single-cell data: real counts are overdispersed, so Poisson gives too few zeros and too little variance. This item fits a per-type, per-gene negative binomial dispersion by the method of moments on training counts and shows that it restores the zero fraction and variance.

## Why it matters for the next edition
Several metric families respond to zeros and spread: detection-rate-sensitive distances, gene-gene co-variation, differential-expression tests on a knockout prediction, and any kernel distance on counts or log counts. If a temporal or perturbation baseline outputs counts, the count model is part of the prediction. Getting the means right and the zeros wrong is a common, silent loss.

## What the tool does
- **Truth:** simulator cells are Poisson around a lognormal rate, `y ~ Poisson(exp(x))`, `x ~ N(mu_k, Sigma_k)`. For one gene this gives mean `m = exp(mu + s^2/2)` and variance `m + m^2 (e^{s^2} - 1)`, i.e. a negative-binomial-like dispersion `theta = 1/(e^{s^2} - 1)`.
- **Moment fit:** for each type and gene in the training stage, `theta_hat = mean^2 / (var - mean)`, set to a large value (Poisson) when `var <= mean`.
- **Sampling:** NB as a gamma-Poisson mixture, `lambda ~ Gamma(theta, m/theta)`, `y ~ Poisson(lambda)`. Closed-form zero probability `P(0) = (theta/(theta+m))^theta`, vs `e^{-m}` for Poisson.
- Both generators get the exact target mean counts, so only the count model differs. The tool reports the per-gene zero-fraction error and the median log variance ratio for the largest type, the overall zero fraction, and a closed-form table of zero fractions for a range of means.

These are illustrative checks on synthetic counts, not challenge metrics.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/baselines/137-nb-dropout-sampler/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "137-nb-dropout-sampler",
      "seed": 7,
      "main_type": 1,
      "main_type_mean_count_median": 1.102,
      "theta_true_median": 3.734,
      "theta_hat_median": 3.589,
      "theta_log_corr": 0.873,
      "generators": {
        "poisson": {
          "zero_fraction_mean_abs_err": 0.0403,
          "zero_fraction_mean_signed_err": -0.0373,
          "log_variance_ratio_median": -0.3364,
          "total_zero_fraction": 0.3131
        },
        "nb_mom": {
          "zero_fraction_mean_abs_err": 0.0157,
          "zero_fraction_mean_signed_err": 0.0046,
          "log_variance_ratio_median": 0.0077,
          "total_zero_fraction": 0.3537
        },
        "truth": {
          "total_zero_fraction": 0.3498
        }
      },
      "closed_form_zero_fraction_at_theta_true_median": [
        {
          "mean_count": 0.1,
          "poisson": 0.904837,
          "nb": 0.906029
        },
        {
          "mean_count": 0.5,
          "poisson": 0.606531,
          "nb": 0.625478
        },
        {
          "mean_count": 1.0,
          "poisson": 0.367879,
          "nb": 0.412286
        },
        {
          "mean_count": 2.0,
          "poisson": 0.135335,
          "nb": 0.20157
        },
        {
          "mean_count": 5.0,
          "poisson": 0.006738,
          "nb": 0.041883
        },
        {
          "mean_count": 10.0,
          "poisson": 4.5e-05,
          "nb": 0.007727
        }
      ]
    }

## Reading the result
- Poisson sampling has a negative signed zero-fraction error (too few zeros) and a median log variance ratio around -0.3 (variance about 30% too low).
- The moment-fitted NB brings the zero-fraction error down by a factor of 2-3, its variance ratio is near 0, and its total zero fraction is close to the truth's.
- The fitted dispersion tracks the lognormal theory `1/(e^{s^2}-1)` (median and log-correlation shown).
- The closed-form table shows why depth matters: at mean 0.1 the two models agree, at mean 5 the NB has several times more zeros than Poisson. Deeper data make the choice more important, not less.

## Use it on your own predictions
    from tool import fit_theta_mom, sample_nb, generate
    mu_k, theta_k = fit_theta_mom(train_counts[train_labels == k])     # per type
    Y = generate(pred_mu, labels_out, rng, theta=theta_table)          # theta_table: (K, G)
    # pred_mu: (K, G) predicted mean counts at the target depth; labels_out: (m,) ints
Fit dispersion on raw counts of one homogeneous group (one type, one stage, one batch). Fitting on a mixture of types inflates the variance and gives a theta that is too small.

## Limits
- The method of moments is noisy for low-mean genes and few cells; consider shrinking theta across genes (for example toward a mean-dependent trend) before use.
- The simulator's truth is Poisson-lognormal, close to but not exactly NB; the NB still misses part of the tail shape.
- Dispersion is fitted at one stage and reused at the target. In the simulator within-type variability does not change with stage; on real data it can.
- Converting predicted log expression into mean counts needs a depth assumption; this item takes the mean counts as given.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
