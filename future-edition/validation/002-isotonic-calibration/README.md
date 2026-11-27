# Toolkit 002 — Isotonic versus linear calibration of a proxy, by number of anchors

**Area:** Local validation and score prediction · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

A local proxy is usually monotone in the board score but often not linear: it saturates near the top or has a knee. Isotonic regression fits any monotone shape, but it needs more anchors than a line. This item measures where the crossover is, using LOO error on synthetic data.

## Why it matters for the next edition
Skill scores are bounded (50 at the floor, 100 at the split-half ceiling), so a proxy that is linear in the middle of the range tends to bend near the ends. Which calibration to use depends on how many scored anchors a team has, and that number is small early in a challenge and larger later.

## What the tool does
- `pava`: pool-adjacent-violators, the least-squares non-decreasing fit. Ties in the proxy are averaged first (`fit_isotonic`).
- `predict_isotonic`: linear interpolation between knots, flat outside the anchor range (no extrapolation).
- `loo_mae(x, y, kind)`: LOO mean absolute error for `"linear"` or `"isotonic"`.
- `simulate`: truth `real = 50 + 45 (1 - exp(-(proxy - 20)/s)) / (1 - exp(-50/s)) + N(0, 1.5^2)` with proxy in [20, 70]. Small `s` means a sharp knee; large `s` is nearly linear. 40 repetitions per anchor count.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/002-isotonic-calibration/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "truth": "real = 50 + 45 (1 - exp(-(proxy - 20)/s)) / (1 - exp(-50/s)) + N(0, 1.5^2), proxy in [20, 70]",
      "strong_curvature_s12": [
        {
          "n_anchors": 6,
          "loo_mae_linear": 5.8341,
          "loo_mae_isotonic": 3.7833,
          "isotonic_wins_fraction": 0.8
        },
        {
          "n_anchors": 12,
          "loo_mae_linear": 4.764,
          "loo_mae_isotonic": 2.2681,
          "isotonic_wins_fraction": 0.95
        },
        {
          "n_anchors": 24,
          "loo_mae_linear": 4.6009,
          "loo_mae_isotonic": 1.6937,
          "isotonic_wins_fraction": 1.0
        },
        {
          "n_anchors": 48,
          "loo_mae_linear": 4.5046,
          "loo_mae_isotonic": 1.46,
          "isotonic_wins_fraction": 1.0
        }
      ],
      "mild_curvature_s40": [
        {
          "n_anchors": 6,
          "loo_mae_linear": 2.6549,
          "loo_mae_isotonic": 3.3025,
          "isotonic_wins_fraction": 0.15
        },
        {
          "n_anchors": 12,
          "loo_mae_linear": 2.3164,
          "loo_mae_isotonic": 1.9248,
          "isotonic_wins_fraction": 0.65
        },
        {
          "n_anchors": 24,
          "loo_mae_linear": 2.0395,
          "loo_mae_isotonic": 1.6185,
          "isotonic_wins_fraction": 0.85
        },
        {
          "n_anchors": 48,
          "loo_mae_linear": 2.0859,
          "loo_mae_isotonic": 1.4559,
          "isotonic_wins_fraction": 1.0
        }
      ]
    }

## Reading the result
- Strong curvature (s = 12): isotonic wins at every anchor count. LOO MAE is 3.78 vs 5.83 at 6 anchors and 1.46 vs 4.50 at 48. The linear error plateaus near 4.5 because the bias from the wrong shape does not shrink with more anchors.
- Mild curvature (s = 40): the line wins at 6 anchors (2.65 vs 3.30; isotonic wins in only 15% of repetitions). Isotonic overtakes it from 12 anchors (1.92 vs 2.32) and is clearly better at 48 (1.46 vs 2.09).
- So the answer depends on both curvature and anchor count. With few anchors and a nearly linear proxy, keep the line.
- `isotonic_wins_fraction` is the share of the 40 repetitions in which isotonic had the lower LOO error. It reaches 1.0 only when the gap is large.

## Use it on your own predictions
    from tool import fit_isotonic, predict_isotonic, fit_linear, loo_mae
    model = fit_isotonic(proxy_anchor, board_anchor)      # (knots_x, fitted_y)
    pred = predict_isotonic(model, proxy_new)             # flat outside the anchor range
    e_lin = loo_mae(proxy_anchor, board_anchor, "linear")
    e_iso = loo_mae(proxy_anchor, board_anchor, "isotonic")
Compare `e_lin` and `e_iso` on your own anchors and pick the lower. With a handful of anchors the comparison itself is noisy.

## Limits
- The truth is one concave exponential family on a fixed range; real proxy-to-board curves can have other shapes, including non-monotone ones.
- Isotonic output is a step-like interpolation, with plateaus where the data are noisy, so it cannot rank two files that fall on the same plateau.
- Flat extrapolation means any file better than every anchor is capped at the best anchor's fitted value.
- One metric only, independent noise, no file-family structure.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
