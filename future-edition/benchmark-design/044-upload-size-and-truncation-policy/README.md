# Toolkit 044 — Upload size changes plug-in scores, and head-truncation drops cell types

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When a metric is a plug-in estimate computed on whatever number of cells a participant uploads, the expected score depends on the upload size. Separately, a cell limit enforced by silently keeping the first L rows can remove entire cell types if the file is sorted. This item demonstrates both and tests three scoring policies.

## Why it matters for the next edition
Cell-level tasks accept uploads of different sizes, and an annual benchmark has a cell-count limit. Both the size effect and the truncation effect are properties of the scoring policy, not of the model's quality. A participant can gain by choosing n, or lose by file order, without changing the prediction.

## What the tool does
- `mmd2(x, y, bw, unbiased=False)`: Gaussian-kernel MMD^2, plug-in (V-statistic) or unbiased. The plug-in version has a positive bias of order 1/n even when the two distributions are identical.
- `fixed_m_score(sub, truth, bw, m, rng)`: draw exactly m rows from the upload and score those; rejects uploads with fewer than m rows.
- `run_demo(seed)`: same generator at upload sizes 250 to 2000 (8 repeats each), then a 2000-row type-sorted file cut to 1200 rows by head-truncation versus a random subsample.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/044-upload-size-and-truncation-policy/tool.py --seed 7

## Reference output (seed 7)
    {
      "bandwidth": 1.0,
      "mean_score_by_upload_size": {
        "250": {
          "biased_all_rows": 0.005891,
          "unbiased_all_rows": 0.000406,
          "fixed_m_biased": 0.005891
        },
        "500": {
          "biased_all_rows": 0.00355,
          "unbiased_all_rows": -3e-06,
          "fixed_m_biased": 0.005557
        },
        "1000": {
          "biased_all_rows": 0.002761,
          "unbiased_all_rows": 0.000176,
          "fixed_m_biased": 0.005561
        },
        "2000": {
          "biased_all_rows": 0.002128,
          "unbiased_all_rows": 2.8e-05,
          "fixed_m_biased": 0.005543
        }
      },
      "truncation_demo": {
        "file_rows": 2000,
        "cell_limit": 1200,
        "type_fractions_full_file": [
          0.494,
          0.308,
          0.198
        ],
        "type_fractions_head_truncated": [
          0.823,
          0.177,
          0.0
        ],
        "type_fractions_random_subsample": [
          0.494,
          0.298,
          0.207
        ],
        "mmd2_head_truncated": 0.010159,
        "mmd2_random_subsample": 0.002511
      }
    }

## Reading the result
- Plug-in (biased) MMD^2 falls from 0.005891 at 250 cells to 0.002128 at 2000, with the same generator. A bigger upload scores better for free.
- Unbiased MMD^2 is flat around zero (0.000406, -3e-06, 0.000176, 2.8e-05); it can be negative, which is expected for an unbiased estimator (check how your metric treats negatives).
- Fixed-m scoring is flat at about 0.0055–0.0059 for all sizes; size is no longer an advantage.
- Head truncation of the type-sorted file gives type fractions [0.823, 0.177, 0.0] against the full file's [0.494, 0.308, 0.198]: the last type vanishes. Its MMD^2 is 0.010159 versus 0.002511 for a random subsample.

Mitigation for organisers: pick one of (1) an unbiased estimator, (2) a fixed evaluation size m with random subsampling and a minimum upload size, or (3) an explicit rule published in advance. Over-limit files should be rejected, or randomly subsampled with a logged seed (see item 041); never cut by row order.

## Use it on your own scorer / predictions
    from tool import mmd2, fixed_m_score
    for n in (500, 1000, 2000):
        print(n, mmd2(sub[:n], truth, bw))               # does your score depend on n?
Resample the same prediction at several sizes through your own metric function and plot the mean score against n.

## Limits
- MMD^2 with a fixed bandwidth is a stand-in. The size dependence of other metrics (energy distance, neighbourhood scores) differs in size and sign.
- The truncation demo is sorted by type, a worst case; files sorted by other keys (batch, position) are not modelled.
- Fixed-m scoring adds sampling noise; average over several draws if that matters (item 051).

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
