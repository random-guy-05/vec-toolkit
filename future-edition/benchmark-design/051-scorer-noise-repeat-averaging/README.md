# Toolkit 051 — Scorer noise from random subsampling: how many repeats, and common random numbers

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

If a scorer evaluates m random cells per submission (for example because the subsample seed is kept secret, item 041), the score has evaluation noise. Two submissions with a small true gap can swap order from one evaluation to the next. This item measures the score SD against m and the number of averaged repeats K, the probability of an order swap, and what using the same truth subsample for all submissions does.

## Why it matters for the next edition
Cell-level tasks have metrics that are expensive on full uploads, so subsampling is attractive. The noise it adds is a design parameter: organisers choose m and K, and decide whether to share the truth subsample across submissions in one evaluation round. A board where the top places are decided by evaluation noise is not a board.

## What the tool does
- `energy_distance(x, y)`: plug-in energy distance (stand-in metric).
- `evaluate(sub, truth, m, K, rng, truth_idx=None)`: mean of K independent evaluations, each on m random cells of the submission and m random truth cells (or fixed truth indices `truth_idx[k]`, the common-random-numbers option).
- `run_demo(seed)`: two submissions with true shifts 0.10 (better) and 0.20 (worse); for m in (100, 300) and K in (1, 4, 16), 24 repetitions give the SD of one score, the SD of the score difference with independent truth subsamples and with shared ones, and the share of repetitions where the order swaps.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/051-scorer-noise-repeat-averaging/tool.py --seed 7

## Reference output (seed 7)
    {
      "true_shift_a": 0.1,
      "true_shift_b": 0.2,
      "reps": 24,
      "full_data_energy_a": 0.01009,
      "full_data_energy_b": 0.02144,
      "by_setting": {
        "m=100,K=1": {
          "score_sd": 0.02548,
          "diff_sd_independent_truth": 0.03788,
          "diff_sd_common_truth": 0.02619,
          "p_order_swap_independent": 0.5,
          "p_order_swap_common": 0.25
        },
        "m=100,K=4": {
          "score_sd": 0.00939,
          "diff_sd_independent_truth": 0.01722,
          "diff_sd_common_truth": 0.01434,
          "p_order_swap_independent": 0.083,
          "p_order_swap_common": 0.25
        },
        "m=100,K=16": {
          "score_sd": 0.00526,
          "diff_sd_independent_truth": 0.00756,
          "diff_sd_common_truth": 0.00889,
          "p_order_swap_independent": 0.083,
          "p_order_swap_common": 0.125
        },
        "m=300,K=1": {
          "score_sd": 0.00621,
          "diff_sd_independent_truth": 0.01173,
          "diff_sd_common_truth": 0.00922,
          "p_order_swap_independent": 0.208,
          "p_order_swap_common": 0.25
        },
        "m=300,K=4": {
          "score_sd": 0.00413,
          "diff_sd_independent_truth": 0.00806,
          "diff_sd_common_truth": 0.00648,
          "p_order_swap_independent": 0.083,
          "p_order_swap_common": 0.0
        },
        "m=300,K=16": {
          "score_sd": 0.00229,
          "diff_sd_independent_truth": 0.00391,
          "diff_sd_common_truth": 0.00281,
          "p_order_swap_independent": 0.0,
          "p_order_swap_common": 0.0
        }
      }
    }

## Reading the result
- The full-data energies are 0.01009 (better) and 0.02144 (worse), a gap of about 0.011.
- At m=100, K=1 the score SD is 0.02548, larger than the gap; the order swaps in 50% of repetitions (a coin flip). Averaging K=16 repeats cuts the SD to 0.00526 (about 4.8 times, near the square-root law) and the swap rate to 0.083.
- More cells per evaluation also helps: m=300, K=16 has SD 0.00229 and no swaps in 24 repetitions.
- Sharing the truth subsample across submissions lowered the SD of the score difference in 5 of the 6 settings (for example 0.02619 against 0.03788 at m=100, K=1), but not at m=100, K=16 (0.00889 against 0.00756). With 24 repetitions the swap probabilities are coarse (steps of 0.042), so differences of that size between settings are not reliable.

Mitigation for organisers: pick m and K from the target resolution (the smallest gap that must be ranked reliably), average several subsamples, share the truth subsample within a round where the metric allows it, and report a tie or a confidence band when the gap is below the SD.

## Use it on your own scorer / predictions
    from tool import evaluate
    rng = np.random.default_rng(0)
    scores = [evaluate(sub, truth, m=300, K=4, rng=rng) for _ in range(24)]   # SD of your scorer
Swap `energy_distance` for your metric inside `evaluate` and repeat the same submission to measure its noise before deciding m and K.

## Limits
- Two submissions that differ by a pure shift; the real structure of metric noise depends on the metric and the data.
- 24 repetitions per setting; swap probabilities are coarse.
- The energy distance here is a stand-in (illustrative reimplementation; check veckit for official definitions).

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
