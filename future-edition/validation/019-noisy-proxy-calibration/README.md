# Toolkit 019 — Calibrating a proxy that changes with subsample or seed

**Area:** Local validation and score prediction · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Many local proxies are not deterministic: they change with the cell subsample or the random seed. A calibration fitted on anchor proxies averaged over R replicates is attenuated by that noise. A quick candidate measured with fewer replicates is noisier than the anchors, and the same line over-trusts it. This item measures the replicate variance and shrinks predictions accordingly.

## Why it matters for the next edition
Large 3D MERFISH files are scored on subsamples, and distribution metrics change with the subsample. Teams often evaluate anchors carefully (many replicates) and candidates quickly (one). Shrinking the quick evaluations toward the mean reduces error; blindly correcting for noise in the other direction does the opposite.

## What the tool does
Model: replicate `x_r = x_true + e_r`, `e ~ N(0, s_e^2)`; `x_true = a + b real + u`. The anchors use the mean over `R` replicates. For a candidate with `m` replicates, the best linear predictor with known moments uses

    beta_m = cov(y, x_bar) / (var(x_bar) - s_e^2 / R + s_e^2 / m)

with `s_e^2` the pooled within-file replicate variance (`pooled_within_variance`). For `m = R` this equals ordinary least squares. `predict(cal, x_cand_mean, m, rule)` has three rules: `plain` (OLS, ignores `m`), `full` (`beta_m`), `capped` (`beta` with `min(m, R)`). The demo uses 12 anchors, `R = 3`, candidates with `m = 1, 3, 30`, 1500 repetitions.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/019-noisy-proxy-calibration/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "anchors": 12,
      "anchor_replicates_R": 3,
      "true_s_e2": 6.25,
      "mean_estimated_s_e2": 6.1928,
      "mean_anchor_reliability": 0.8383,
      "by_candidate_replicates": [
        {
          "candidate_replicates_m": 1,
          "rmse_plain": 3.7914,
          "rmse_full": 3.5694,
          "rmse_capped": 3.5694
        },
        {
          "candidate_replicates_m": 3,
          "rmse_plain": 2.6105,
          "rmse_full": 2.6105,
          "rmse_capped": 2.6105
        },
        {
          "candidate_replicates_m": 30,
          "rmse_plain": 1.9157,
          "rmse_full": 2.1682,
          "rmse_capped": 1.9157
        }
      ]
    }

## Reading the result
- The pooled replicate variance is estimated well: mean 6.19 against the true 6.25. The anchors' reliability (the share of variance in the replicate mean that is signal) is 0.84.
- One-replicate candidate (m = 1): plain OLS has RMSE 3.79; the shrunk predictor 3.57. About 6% better, for free.
- Three replicates (m = R): all rules are identical (2.61), by construction.
- Thirty replicates (m = 30): plain gives 1.92; the full de-attenuation gives 2.17, worse, because with 12 anchors the larger slope amplifies slope-estimation error. The capped rule equals plain (1.92).
- Practical rule from the table: shrink when the candidate is noisier than the anchors, never inflate, and better still evaluate candidates with as many replicates as anchors.

## Use it on your own predictions
    from tool import calibrate, predict, pooled_within_variance
    # reps: (n_anchor_files, R) replicate proxy values; y: real scores
    cal = calibrate(reps, y)                          # moments, pooled s_e^2, reliability
    yhat = predict(cal, x_cand_mean, m, rule="capped")    # m = replicates averaged for the candidate
Run the proxy several times per anchor, with different subsamples or seeds, to obtain `reps`; with `R = 1` the within-file variance cannot be estimated.

## Limits
- Assumes equal replicate noise for all files and a Gaussian, additive error. Noise that depends on the file (larger for large files) needs a per-file variance.
- Replicates must be independent draws of the same noise; reusing overlapping subsamples understates `s_e^2`.
- With few anchors the slope itself is uncertain, which is why inflating is not recommended; the gain from shrinking is a few percent in this setup.
- Does not address bias in the proxy, only its replicate noise.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
