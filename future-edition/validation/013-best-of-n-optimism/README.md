# Toolkit 013 — Winner's curse when picking the best of N variants on a noisy proxy

**Area:** Local validation and score prediction · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

Score N variants with a noisy local estimate and keep the top one. Its estimate is biased upward, because the winner is partly the one whose error was most favourable. This item measures that bias, matches it to a closed form, and shows two fixes: shrinkage toward the mean and an independent second proxy.

## Why it matters for the next edition
Teams routinely generate dozens of variants and report the best local score. The reported number is optimistic by an amount that depends on N, the true spread among variants and the proxy error, all of which can be estimated. Quoting the corrected number keeps a team's claims honest, and avoids a letdown at the board.

## What the tool does
Variants have true scores `theta_i ~ N(m, tau^2)`; estimates are `x_i = theta_i + e_i`, `e ~ N(0, s^2)`, with `s` known from LOO calibration. The pick is `argmax x`.

- Expected bias of the pick: `E[x_max - theta_selected] = s^2 / sqrt(tau^2 + s^2) * e_N`, `e_N` the expected maximum of N standard normals (`optimism_formula`).
- Empirical-Bayes shrinkage (`eb_shrink`): `m + tau2/(tau2 + s^2) (x - m)` with `tau2 = var(x) - s^2`.
- Independent proxy: score only the winner again with a second, independent estimate.
- Simulated with `tau = 1`, `s = 1.5`, 4000 repetitions per N.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/013-best-of-n-optimism/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "true_spread_tau": 1.0,
      "proxy_error_s": 1.5,
      "rows": [
        {
          "n_variants": 2,
          "bias_naive": 0.7067,
          "bias_eb_shrunk": 0.1317,
          "bias_independent_proxy": 0.021,
          "formula_naive_bias": 0.706,
          "p_picked_truly_best": 0.693,
          "mean_regret": 0.2511
        },
        {
          "n_variants": 5,
          "bias_naive": 1.4573,
          "bias_eb_shrunk": 0.0741,
          "bias_independent_proxy": 0.0051,
          "formula_naive_bias": 1.4533,
          "p_picked_truly_best": 0.443,
          "mean_regret": 0.5097
        },
        {
          "n_variants": 10,
          "bias_naive": 1.9217,
          "bias_eb_shrunk": 0.0011,
          "bias_independent_proxy": 0.0274,
          "formula_naive_bias": 1.9146,
          "p_picked_truly_best": 0.3385,
          "mean_regret": 0.6643
        },
        {
          "n_variants": 30,
          "bias_naive": 2.5587,
          "bias_eb_shrunk": -0.0526,
          "bias_independent_proxy": -0.0146,
          "formula_naive_bias": 2.5544,
          "p_picked_truly_best": 0.209,
          "mean_regret": 0.8821
        }
      ]
    }

## Reading the result
- The naive bias is 0.71, 1.46, 1.92 and 2.56 points for N = 2, 5, 10, 30. The closed form gives 0.706, 1.453, 1.915, 2.554, so the formula is accurate here.
- Shrinkage leaves 0.13, 0.07, 0.00 and -0.05 points. The independent second proxy leaves 0.02, 0.01, 0.03 and -0.01. Both remove nearly all the bias.
- Selection is poor even when the estimate is fixed: the chance of picking the truly best variant falls from 0.69 (N = 2) to 0.34 (N = 10) and 0.21 (N = 30), with mean regret rising from 0.25 to 0.88 points. Shrinkage corrects the number you report, not which file you pick, because it preserves the order.
- Here `s` (1.5) is larger than the true spread `tau` (1.0). That is why a variant 2 points above the rest in the proxy is often not better in truth.

## Use it on your own predictions
    from tool import eb_shrink, optimism_formula, expected_max_std_normal
    corrected = eb_shrink(x_all_variants, s)[np.argmax(x_all_variants)]    # x_all_variants: calibrated estimates, s: proxy error sd
    optimism_formula(n, tau, s)                                             # expected upward bias of the winner
Use the estimates for all N variants you tried, not only the ones you kept. Take `s` from the LOO error of the calibration (item 001) and make sure the second proxy, if used, does not share errors with the first.

## Limits
- Assumes independent, equal-variance Gaussian proxy errors and a known `s`. If `s` is underestimated the correction is too small.
- Assumes variants are exchangeable (same prior mean). Variants from different families should be shrunk toward their own family means.
- The closed form uses a Monte Carlo estimate of `e_N` and holds for independent errors; shared errors between variants change the bias.
- The independent-proxy fix requires a truly independent second error source, which is rare when both proxies use the same local truth.
- `tau2` can be estimated as zero when N is small, which shrinks everything to the mean.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
