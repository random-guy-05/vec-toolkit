# Toolkit 158 — Empirical-Bayes shrinkage of noisy per-gene effects

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Per-gene effect estimates (fold changes, perturbation shifts) come with very different standard errors, and the genes with the largest estimates are partly large because of noise. Empirical Bayes estimates the distribution of true effects from all genes at once and shrinks each estimate toward it, by more when its standard error is large. This item implements a normal-prior shrinker and a mixture-prior shrinker with a point mass at zero, fitted by EM, which also returns the local false sign rate.

## Why it matters for the next edition
Perturbation and stage-contrast tasks are built from per-gene effects measured in a few specimens, with large error for lowly expressed genes. A participant who picks the top genes by raw effect to calibrate a response, or to decide which genes a model must get right, selects the noisiest estimates, and the winner's-curse inflation is large (see below). Shrunken effects are better estimates of the underlying effect and carry an honest statement of sign certainty. The same shrinkage applies to any reference built from noisy per-gene contrasts.

## What the tool does
Given estimates `b_g` with known standard errors `s_g` and the model `b_g ~ N(beta_g, s_g^2)`:
- `normal_eb(b, s)`: prior `beta ~ N(0, tau^2)` with `tau^2 = mean(b^2 - s^2)` clipped at 0 (method of moments). Posterior mean `b tau^2 / (tau^2 + s^2)`.
- `mixture_eb(b, s, grid=GRID)`: prior `sum_k pi_k N(0, sigma_k^2)` over the grid `sigma_k` in {0, 0.05, 0.1, 0.2, 0.4, 0.8, 1.6}, where `sigma_0 = 0` is a point mass at zero. Weights `pi_k` come from EM on the marginal likelihood `b_g ~ N(0, sigma_k^2 + s_g^2)`. It returns the weights, posterior means and the local false sign rate `lfsr_g = min(P(beta_g >= 0 | data), P(beta_g <= 0 | data))`, the posterior probability that the sign is wrong. It is in the spirit of adaptive shrinkage (ashr), without being that package.

`simulate_effects` draws 2000 genes, 15% with `beta ~ N(0, 0.6^2)` and the rest exactly zero, with `s_g` log-uniform from 0.05 to 0.5.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/158-empirical-bayes-gene-effects/tool.py --seed 7

## Reference output (seed 7)
    {
      "genes": 2000,
      "true_fraction_zero": 0.853,
      "estimated_weight_on_zero": 0.8263,
      "mixture_weights": {
        "0.0": 0.8263,
        "0.05": 0.008,
        "0.1": 0.0,
        "0.2": 0.0001,
        "0.4": 0.0945,
        "0.8": 0.0711,
        "1.6": 0.0
      },
      "normal_prior_tau": 0.2445,
      "mse": {
        "raw": 0.0522,
        "normal_eb": 0.0202,
        "mixture_eb": 0.0125
      },
      "top_50_by_raw_abs_effect": {
        "mean_abs_true": 0.9351,
        "mean_abs_raw": 1.2719,
        "mean_abs_mixture_eb": 0.9718,
        "true_zero_among_them": 7
      },
      "lfsr_below_0.05": {
        "genes": 125,
        "wrong_sign_or_zero_rate": 0.0
      }
    }

## Reading the result
- 85.3% of the 2000 genes have a true zero effect; the fitted weight on the zero component is 0.8263. The remaining weight is on `sigma` 0.4 (0.0945) and 0.8 (0.0711).
- Mean squared error against the true effects: 0.0522 for the raw estimates, 0.0202 for the normal prior (tau 0.2445, one scale for a prior that is really "zero or large") and 0.0125 for the mixture prior. The mixture is the best because it shrinks the null genes to zero without shrinking the large effects as hard.
- Winner's curse: among the 50 genes with the largest raw |effect|, the mean raw |effect| is 1.2719, the mean true |effect| is 0.9351 and the mixture posterior mean is 0.9718. Seven of the 50 have a true effect of exactly zero.
- Genes with `lfsr < 0.05`: 125 of them, and the true sign matches the raw estimate's sign with a true non-zero effect in all 125 (`wrong_sign_or_zero_rate` 0.0). That is stricter than the 5% bound, which is expected for a conservative prior.

## Use it on your own predictions
    from tool import normal_eb, mixture_eb
    res = mixture_eb(effects, std_errors)      # arrays over genes
    res["posterior_mean"], res["lfsr"], res["weights"]
Use `effects` and `std_errors` from your own reference comparison (for example, per-gene log fold change and its standard error across specimens). Use the posterior means where you would otherwise use raw effects as targets, and `lfsr` to decide which gene signs to trust.

## Limits
- Standard errors are assumed known and the likelihood normal. Real standard errors are estimated, and for low counts the normal approximation is poor.
- The prior is symmetric around zero and a scale mixture on a fixed grid. Asymmetric effects (mostly down) are shrunk toward zero from both sides.
- The estimates for different genes are assumed independent given the prior.
- Shrinkage improves average error; it does not make any single gene's estimate right.
- This is an illustration of the method, not a replacement for a maintained implementation.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
