# Toolkit 090 — Identifying whether an expression matrix is raw, normalised, log-transformed or z-scored

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

An expression matrix in an h5ad does not say what state it is in. Raw counts, counts scaled to a fixed total, log1p, log2(x+1) and z-scored values are all float arrays of the same shape. This item identifies the state from exact signatures (integer-ness, constant row sums, and what remains after undoing a log).

## Why it matters for the next edition
Metrics on expression are only meaningful on the expected scale. A model that predicts raw counts but is scored as if it were log-normalised (or the reverse) will look much worse or much better than it should, with no error. Detecting the state of your own file and of a reference file is a cheap check before upload. Which state the scorer expects comes from the task description and the official rules page; this tool only identifies the state.

## What the tool does
`detect_state(X, int_thresh=0.999, cv_thresh=1e-3)` tests in order:

1. Non-finite values: `non_finite`.
2. Negative values: `z_scored` if every gene has mean near 0 and sd near 1, otherwise `has_negatives`.
3. Nonzero values all integers (with a dtype-aware tolerance): `raw_counts`.
4. Row sums constant (CV < 1e-3): `normalised_total`, with `target_sum` = median row sum.
5. Maximum under 60: apply `expm1`, `2^x - 1` and `10^x - 1`. If the result is integer, the state is `log1p_counts` (and so on); if its row sums are constant, `log1p_normalised` (and so on) with the recovered target sum.
6. Otherwise `unrecognised_continuous`.

The tolerance in step 3 and 5 grows with the dtype's epsilon and the magnitude, so float32 files are handled. If float rounding is too coarse to test integer-ness, the check abstains (NaN) instead of guessing.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/090-expression-state-detect/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "true_target_sum": 5000.0,
      "results": [
        {
          "true": "raw_counts",
          "dtype": "float64",
          "detected": "raw_counts",
          "target_sum": null
        },
        {
          "true": "raw_counts",
          "dtype": "float32",
          "detected": "raw_counts",
          "target_sum": null
        },
        {
          "true": "normalised_total",
          "dtype": "float64",
          "detected": "normalised_total",
          "target_sum": 5000.0
        },
        {
          "true": "normalised_total",
          "dtype": "float32",
          "detected": "normalised_total",
          "target_sum": 5000.0
        },
        {
          "true": "log1p_counts",
          "dtype": "float64",
          "detected": "log1p_counts",
          "target_sum": null
        },
        {
          "true": "log1p_counts",
          "dtype": "float32",
          "detected": "log1p_counts",
          "target_sum": null
        },
        {
          "true": "log1p_normalised",
          "dtype": "float64",
          "detected": "log1p_normalised",
          "target_sum": 5000.0
        },
        {
          "true": "log1p_normalised",
          "dtype": "float32",
          "detected": "log1p_normalised",
          "target_sum": 5000.0
        },
        {
          "true": "log2p_normalised",
          "dtype": "float64",
          "detected": "log2p_normalised",
          "target_sum": 5000.0
        },
        {
          "true": "log2p_normalised",
          "dtype": "float32",
          "detected": "log2p_normalised",
          "target_sum": 5000.0
        },
        {
          "true": "z_scored",
          "dtype": "float64",
          "detected": "z_scored",
          "target_sum": null
        },
        {
          "true": "z_scored",
          "dtype": "float32",
          "detected": "z_scored",
          "target_sum": null
        },
        {
          "true": "unrecognised_continuous",
          "dtype": "float64",
          "detected": "unrecognised_continuous",
          "target_sum": null
        },
        {
          "true": "unrecognised_continuous",
          "dtype": "float32",
          "detected": "unrecognised_continuous",
          "target_sum": null
        }
      ],
      "all_correct": true
    }

## Reading the result
- The demo builds seven states from one synthetic count matrix and tests each in float64 and float32. All 14 detections match (`all_correct: true`).
- The target sum is recovered exactly for the normalised states: this seed used 5000, and `normalised_total`, `log1p_normalised` and `log2p_normalised` all report `target_sum: 5000.0`.
- The `unrecognised_continuous` case is a gamma-distributed matrix with no signature, and it is reported as such rather than forced into a class.
- The tool does not report `log2p_normalised` the same way for counts versus normalised data; `log1p_counts` gives no target sum because there is none.

## Use it on your own predictions
    import anndata as ad, numpy as np
    from tool import detect_state
    a = ad.read_h5ad("prediction.h5ad")
    X = a.X.toarray() if hasattr(a.X, "toarray") else np.asarray(a.X)
    r = detect_state(X)
    print(r["state"], r["target_sum"], r["features"])

Compare `r["state"]` and the target sum with what the task expects. Run it on any reference matrix you compare against, as well.

## Limits
- Signatures need the file to be left exactly as produced. Dropping genes after normalising breaks constant row sums; adding noise, clipping or rounding breaks integer-ness. These give `unrecognised_continuous`, which is a correct "I cannot tell".
- Scaled, then log-transformed with a pseudocount other than 1, is not recognised.
- Only the log bases 2, e and 10 with pseudocount 1 are tried.
- A matrix that happens to be integer-valued but is not counts (for example ranks) will be called `raw_counts`.
- Float16 files lose too much precision for the integer test and will usually come back unrecognised.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
