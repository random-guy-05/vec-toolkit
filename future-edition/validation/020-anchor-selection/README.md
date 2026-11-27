# Toolkit 020 — Which files to turn into calibration anchors

**Area:** Local validation and score prediction · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When the real score of a file is learned only by scoring it, the files you choose to score become the anchors. The natural habit is to score your best files, but those cluster in proxy space, so the calibration line is poorly determined exactly where it will be used. This item selects anchors to minimise prediction variance at the files you care about, and flags candidates outside the anchors' domain.

## Why it matters for the next edition
With a small number of scored submissions, anchors are scarce. Choosing them so that the calibration is well determined at the final candidates is a cheap design decision, and the domain check says when a candidate is too far from every anchor to trust the line.

## What the tool does
With features `f = [1, proxy metrics]` and noise `sigma^2`, the prediction variance at a target is `sigma^2 f' (X'X)^-1 f` (`avg_pred_var`, averaged over the intended finals).

- `greedy_i_optimal`: add, one at a time, the pool file that most reduces this average, then run exchange passes (swap a chosen file for an unchosen one while the criterion improves).
- `leverage` and `domain_flags`: a candidate's leverage `h = f'(X'X)^-1 f`; it is flagged as an extrapolation if it exceeds every anchor's own leverage, with a minimum interval inflation of `sqrt(1 + h)`.
- Demo: pool of 30 files with two proxy metrics, truth `real = 20 + 0.5 p1 + 0.3 p2`; the 3 best files are the intended finals (not scored); choose 6 anchors from the rest.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/020-anchor-selection/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "k_anchors": 6,
      "avg_target_pred_var_over_sigma2": {
        "greedy_i_optimal": 0.693,
        "top_k_by_proxy": 17.608,
        "random_median": 1.777
      },
      "simulated_target_rmse": {
        "greedy_i_optimal": 0.72,
        "top_k_by_proxy": 3.098
      },
      "greedy_anchor_proxies": [
        [
          40.211,
          44.781
        ],
        [
          76.687,
          45.178
        ],
        [
          57.803,
          63.886
        ],
        [
          62.14,
          59.671
        ],
        [
          41.427,
          42.921
        ],
        [
          58.648,
          62.654
        ]
      ],
      "target_domain_check_greedy": [
        {
          "leverage": 0.851,
          "interval_inflation": 1.361,
          "extrapolation": false
        },
        {
          "leverage": 0.53,
          "interval_inflation": 1.237,
          "extrapolation": false
        },
        {
          "leverage": 0.698,
          "interval_inflation": 1.303,
          "extrapolation": false
        }
      ],
      "target_domain_check_top_k": [
        {
          "leverage": 29.877,
          "interval_inflation": 5.557,
          "extrapolation": true
        },
        {
          "leverage": 11.174,
          "interval_inflation": 3.489,
          "extrapolation": true
        },
        {
          "leverage": 11.818,
          "interval_inflation": 3.58,
          "extrapolation": true
        }
      ],
      "far_candidate_check_greedy": [
        {
          "leverage": 3.608,
          "interval_inflation": 2.147,
          "extrapolation": true
        }
      ]
    }

## Reading the result
- Average prediction variance at the finals, in units of sigma^2: greedy I-optimal 0.69, a random 6-file choice (median of 200) 1.78, and the habit (the 6 best remaining files by proxy) 17.6.
- Simulated RMSE at the finals with noise sd 1: 0.72 for greedy anchors against 3.10 for the habit, a factor of 4.3.
- The greedy anchors (printed as proxy pairs) span the pool, from about (40, 45) to (77, 45) and (58, 64). The habit anchors sit close to the finals, so the slope is poorly determined.
- Domain check: for the greedy anchors the finals have leverage 0.53 to 0.85 and none is an extrapolation. For the habit anchors the leverages are 11.2 to 29.9 and all three are flagged. A far candidate at proxies (95, 90) has leverage 3.6, interval inflation at least 2.15, and is flagged.

## Use it on your own predictions
    from tool import features, greedy_i_optimal, avg_pred_var, leverage, domain_flags
    F_pool = features(pool_proxy_matrix)            # (n_files, n_metrics) -> adds an intercept column
    F_target = features(final_candidates_proxy)
    chosen = greedy_i_optimal(F_pool, F_target, k=6)      # indices into the pool
    domain_flags(F_pool[chosen], features(new_candidate_proxies))  # after anchors are scored
Select anchors before scoring any of them. Finals that are in the pool should be removed from it (as the demo does) if you do not intend to score them.

## Limits
- Optimal for a linear model. If the proxy-to-real relation is curved, a design that spans the range cannot see it, and anchors near the finals are more valuable than this criterion says.
- Assumes constant noise and independent anchors. Files from one family have correlated errors.
- The pool must contain files that are different enough in proxy space; otherwise the selection has nothing to spread.
- The simulated truth is exactly linear in two metrics, so the 4.3-fold RMSE gain is a best case.
- Leverage flags catch extrapolation in proxy space only, not a different kind of file at the same proxy values.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
