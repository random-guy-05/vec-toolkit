# Toolkit 169 — Floating-point summation order: how far a float32 sum moves and when it flips a decision

**Area:** Agent-track reproducibility and engineering · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

Parallel code, a different BLAS, a different chunk size or shuffled rows change the order in which numbers are added. In float32 that moves the last bits of a sum, which is harmless for a score but not for a hard decision on near-tied values. This item measures both sides: how small the sum drift is, and when it matters.

## Why it matters for the next edition
Rebuilds on a different machine use a different summation order. Hard decisions taken on aggregated expression values, such as top-k gene selection, thresholds or cell-type argmax calls, can flip between machines although every summary statistic agrees to five digits. Knowing the size of the drift helps decide whether to compare outputs with a tolerance, and where an order-independent sum or an explicit tie-break is needed.

## What the tool does
For 200,000 float32 values with heavy tails and mixed signs:
- `order_variants(x, rng)` sums them in 15 ways: NumPy pairwise, reversed, sequential left-to-right and right-to-left, six shuffles, and chunked sums with 1, 2, 3, 4 and 8 workers.
- `exact_sum(x)` is `math.fsum` of the float64 values: correctly rounded and independent of order.
- The error bound is `|s_hat - s| <= gamma_(n-1) * sum|x_i|` with `gamma_m = m u / (1 - m u)` and `u = 2^-24` for float32 (function `gamma`).

Decision flip: 120 genes come in 60 exactly tied pairs (the second gene of a pair is a row-permutation of the first). The top 31 genes by mean are chosen after 8 random row orders, once with float32 means and `argsort`, and once with exact sums and `top_k(values, names, k)`, which breaks ties by gene name. Because 31 is odd, the cut falls inside a tied pair.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/169-summation-order-drift/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_values": 200000,
      "addition_orders_tried": 15,
      "distinct_float32_results": 4,
      "relative_spread": 1.140190380785744e-05,
      "max_abs_error_vs_exact": 1.6131739121046849,
      "error_bound_gamma_n": 17625.92566853644,
      "all_within_bound": true,
      "error_as_fraction_of_bound": 9.152279105456104e-05,
      "fsum_distinct_over_shuffles": 1,
      "top_k_selection": {
        "k": 31,
        "row_orders_tried": 8,
        "distinct_sets_float32_argsort": 2,
        "distinct_sets_exact_sum_with_name_tiebreak": 1
      }
    }

## Reading the result
- The 15 addition orders give only 4 distinct float32 results; the relative spread (max - min) / |sum| is about 1.14e-5.
- The largest error against the exact sum is 1.61, while the worst-case bound is 17,626, so the observed error is about 9e-5 of the bound (`all_within_bound: true`). The bound is real but very loose for typical data.
- `fsum_distinct_over_shuffles` is 1: the exact sum does not depend on order.
- The float32 selection gives 2 different top-31 sets over 8 row orders; the exact sum with a name tie-break gives 1. The sums themselves agree to about five digits while the chosen gene list changes.
- Exact counts such as `distinct_float32_results` can differ on another machine, because NumPy's pairwise summation and SIMD paths vary; the exact-sum rows and the bound check should not.

## Use it on your own predictions
    from tool import exact_sum, top_k, gamma
    means = np.array([exact_sum(X[:, j]) for j in range(X.shape[1])]) / X.shape[0]
    chosen = top_k(means, gene_names, k=50)       # descending by value, ties by name
    bound = gamma(n - 1) * np.abs(x.astype(float)).sum()    # worst-case float32 sum error
Use `order_variants(x, rng)` on a representative column of your own data to see the real spread.

## Limits
- `math.fsum` is exact but slow in pure Python; it is intended for final decisions, not inner loops.
- Tied pairs are constructed for the demo. In real data exact ties occur with zeros and clipped values, and near-ties within about 1e-5 relative need a tolerance-based rule, not just exact arithmetic.
- Only summation order is studied. Different libm results, fused multiply-add and non-associative reductions beyond sums are separate sources.
- The bound is a worst case; use the measured spread to choose a tolerance.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
