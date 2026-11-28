# Methods Kit 192 — Gaussian-process regression over developmental time with honest uncertainty

**Area:** generalization · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Fit a Gaussian process to expression across developmental time and inspect uncertainty between and beyond measured stages. The example compares known and fitted covariance parameters.

**Background:** Gaussian-process regression, Rasmussen & Williams, Gaussian Processes for Machine Learning, MIT Press 2006. This example implements exact Gaussian conditioning with a squared-exponential kernel.

## Where it helps

Model a continuous trajectory across a few developmental stages, and make the uncertainty increase where new measurements are far from observed stages.

## How it works

Combine an RBF time covariance with independent noise. Use a Cholesky factor to compute the conditional mean and variance of the latent curve. Estimate the length scale, signal scale and noise scale by maximising marginal likelihood.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/generalization/192-gaussian-process-developmental-time/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "192-gaussian-process-developmental-time",
      "seed": 7,
      "true_hyperparameters": {
        "length_scale_days": 1.5,
        "signal_sd": 1.0,
        "noise_sd": 0.25
      },
      "known_hyperparameters": {
        "coverage_95pct_between_stages": 0.9187,
        "coverage_95pct_extrapolating_to_day_15": 0.9591,
        "mean_posterior_sd_between_stages": 0.1107,
        "mean_posterior_sd_extrapolating": 0.7167
      },
      "fitted_by_marginal_likelihood": {
        "coverage_95pct_between_stages": 0.8531,
        "coverage_95pct_extrapolating_to_day_15": 0.6227,
        "mean_posterior_sd_between_stages": 0.1117,
        "mean_posterior_sd_extrapolating": 0.4675,
        "median_fitted_length_scale": 1.135,
        "median_fitted_signal_sd": 0.566,
        "median_fitted_noise_sd": 0.229
      },
      "posterior_sd_at_day_10_14_60_with_prior_sd_1": [
        0.0878,
        0.8242,
        1.0
      ]
    }

## Reading the result

With known parameters, the example reaches about 96% coverage in extrapolation. Coverage falls to about 62% after fitting the parameters on a short time course. Far from the data, the conditional standard deviation returns to the specified prior amplitude.

## Use it in your own project

Supply one-dimensional time and outcome arrays to `fit_hyperparameters(t, y)`, then call `posterior(t, y, tn, ell, sf, sn)`. Add the noise variance for a future noisy observation. Look at GPyTorch for larger and hierarchical Gaussian-process models.

## Limits

Point estimates of covariance parameters ignore uncertainty in those parameters. The prior mean and kernel shape drive distant extrapolation and should reflect the biological quantity being measured.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
