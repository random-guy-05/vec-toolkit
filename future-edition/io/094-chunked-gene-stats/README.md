# Toolkit 094 — Exact per-gene statistics over a matrix too large for memory

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

Per-gene means, variances, minima, maxima and non-zero counts are the first thing to compute on a large prediction or reference, and the `sum(x^2)/n - mean^2` shortcut fails in float32 when a column has a large offset. This item computes these statistics one row-chunk at a time with a stable merge formula and checks them against a full-matrix computation.

## Why it matters for the next edition
Reference and prediction matrices can be too big to densify (tens of thousands of cells by thousands of genes), and the checks in the other items (state detection, distribution checks, centring) all start with column statistics. Some columns carry large offsets: uncentred coordinates, or intensity-like values. A naive float32 accumulation of those gives a wildly wrong variance, with no error raised.

## What the tool does
`RunningStats` keeps `(n, mean, M2, min, max, nnz)` per gene. `update(chunk)` forms the same triple for the chunk and calls `merge`, which applies the pairwise formula of Chan et al.:

`delta = mean_b - mean_a`, `mean = mean_a + delta * n_b / n`, `M2 = M2_a + M2_b + delta^2 * n_a * n_b / n`.

The variance is `M2 / (n - ddof)`. The result equals the full-matrix value for any chunking. `chunked_stats(X, chunk_rows)` loops over row chunks and returns the stats plus per-cell totals; `X` can be an `np.memmap` or `np.load(..., mmap_mode="r")`, so only one chunk is in memory. `naive_var_float32` is the shortcut formula, for comparison.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/094-chunked-gene-stats/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "shape": [
        20000,
        300
      ],
      "chunk_rows": 1500,
      "chunk_MiB": 1.71661,
      "full_MiB": 22.8882,
      "max_rel_err_mean": 5.49944e-16,
      "max_rel_err_var": 3.26277e-13,
      "nnz_exact": true,
      "totals_max_abs_err": 0.0,
      "offset_genes_true_var": 1.00278,
      "offset_genes_naive_f32_var": 8.0,
      "offset_genes_naive_rel_err": 20.9644,
      "offset_genes_chunked_rel_err": 1.17883e-14
    }

## Reading the result
- A 20,000 x 300 float32 matrix is held on disk as a memmap and processed in 1500-row chunks (1.72 MiB each, against 22.9 MiB for the whole matrix).
- Against a float64 full-matrix computation, the chunked mean differs by at most 5.5e-16 relative and the variance by 3.3e-13 relative. Non-zero counts are exact and per-cell totals have zero error.
- Ten columns are set to about 10,000 plus unit noise. Their true variance is 1.00278. The naive float32 shortcut returns 8.0 (a median relative error of 20.96, that is 2096%), because `q/n - mean^2` subtracts two numbers near 1e8 whose float32 resolution is about 8. The chunked estimate has a median relative error of 1.2e-14.

## Use it on your own predictions
    import numpy as np
    from tool import chunked_stats
    X = np.load("pred_X.npy", mmap_mode="r")      # cells x genes, saved as .npy
    st, totals = chunked_stats(X, chunk_rows=2000)
    print(st.mean[:5], st.var()[:5], st.nnz[:5])

For an h5ad, pass an object that supports `X[s:e]` slicing and `.shape` (for a backed AnnData, `a.X` can be sliced by row). Dense chunks are assumed; convert a sparse chunk with `.toarray()` inside a small wrapper.

## Limits
- Exact in float64 arithmetic; the chunk values are converted to float64, so the original float32 rounding in the data is part of the data.
- Per-gene statistics only: no covariance, quantiles or medians (those need other algorithms).
- Column statistics of a sparse matrix are computed after densifying each chunk.
- Speed is NumPy speed. There is no parallelism.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
