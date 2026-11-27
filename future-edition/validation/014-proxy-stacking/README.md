# Toolkit 014 — Combining several proxies: pseudo-BMA and stacking, with nested LOO

**Area:** Local validation and score prediction · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A team usually has more than one local proxy. Choosing the best one on LOO error is itself a fit, and averaging them equally lets weak or duplicate proxies drag the result. This item compares four ways to combine proxies, scored by nested leave-one-out so the weights are chosen without the held-out anchor.

## Why it matters for the next edition
Gene-level, composition-level and geometry-level proxies each capture part of what the board scores. Proxies built from the same local truth share errors. Stacking weights handle duplicates better than likelihood weights, and nested LOO shows whether combining actually beats the best single proxy.

## What the tool does
Each proxy `j` is calibrated by a line `real ~ a_j + b_j proxy_j`; `loo_matrix` gives each anchor's LOO prediction from each proxy (closed-form PRESS).

- `pseudo_bma_weights`: `w_j ~ exp(ll_j)` from the LOO Gaussian log-likelihood.
- `stacking_weights`: simplex-constrained least squares on the LOO predictions, solved exactly by enumerating supports.
- `nested_loo`: for each held-out anchor, recompute the LOO matrix and the weights on the remaining anchors, then predict. Rules: best single proxy by inner LOO, equal weights, pseudo-BMA, stacking.
- Synthetic: 12 anchors, 4 proxies: p1 good but with an error shared with p4, p2 noisy but independent, p3 nearly noise, p4 a near-copy of p1. 60 repetitions.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/014-proxy-stacking/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_anchors": 12,
      "proxies": [
        "p1 good+shared err",
        "p2 noisy independent",
        "p3 near-noise",
        "p4 near-copy of p1"
      ],
      "nested_loo_mae": {
        "best_single_by_inner_loo": 1.9802,
        "equal_weights": 2.2572,
        "pseudo_bma": 1.8239,
        "stacking": 1.6648
      },
      "single_proxy_loo_mae": [
        1.8846,
        2.5162,
        6.1922,
        2.1153
      ],
      "example_weights": {
        "pseudo_bma": [
          0.2308,
          0.0199,
          0.0,
          0.7493
        ],
        "stacking": [
          0.1358,
          0.3726,
          0.0,
          0.4915
        ]
      }
    }

## Reading the result
- Nested LOO MAE: stacking 1.66, pseudo-BMA 1.82, best single by inner LOO 1.98, equal weights 2.26. Stacking is best.
- Single proxies (calibrated and used alone): p1 1.88, p2 2.52, p3 6.19, p4 2.12. Stacking beats even the best single proxy chosen with hindsight (p1), and equal weights is worse than p1 alone because p3 is weighted 25%.
- Example weights on one fresh draw: pseudo-BMA puts 0.75 on p4 and 0.23 on p1, so it picks one of two near-copies mostly by chance and gives p2 only 0.02. Stacking gives p4 0.49, p1 0.14 and p2 0.37, and p3 0.0: it keeps the independent proxy p2, which reduces the shared error.
- "Best single by inner LOO" is worse than the best proxy used alone (1.98 against 1.88): selecting the best proxy from 12 anchors picks the wrong one in some folds.

## Use it on your own predictions
    from tool import loo_matrix, stacking_weights, pseudo_bma_weights, nested_loo
    P = loo_matrix(Xp, y)                  # Xp: (n_anchors, n_proxies) local proxy values; y: real scores
    w = stacking_weights(P, y)             # simplex weights (<= 10 proxies)
    errs, singles = nested_loo(Xp, y)      # honest MAE of each rule and of each proxy alone
For a new file, calibrate each proxy on all anchors, predict from each, and combine with `w`. Report `nested_loo` error, not the in-sample error of the weights.

## Limits
- With 12 anchors and four proxies the weights are noisy; the demo averages 60 repetitions for the error table but the weights table is a single draw.
- Support enumeration is 2^m subsets; fine for up to about 10 proxies.
- Linear calibration per proxy and a convex combination. No intercept shift per proxy beyond its own line.
- Assumes the new file looks like the anchors. Stacking weights do not protect against a file that fools every proxy.
- `project_simplex` is a helper included for completeness and is not used by `stacking_weights`.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
