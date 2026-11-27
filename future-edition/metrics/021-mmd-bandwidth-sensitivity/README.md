# Toolkit 021 — Which prediction is "worse" under MMD can depend on the Gaussian bandwidth

**Area:** Metric reimplementations and their behaviour · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

A Gaussian-kernel MMD needs a bandwidth, and the ranking of two imperfect predictions can change with that choice. This item builds two predictions with different kinds of error (a fine-scale one and a coarse one), sweeps the bandwidth, and shows where the ranking flips. It also checks the large-bandwidth limit in closed form.

This is an illustrative reimplementation; check veckit (github.com/aristoteleo/veckit) for the official definition.

## Why it matters for the next edition
The challenge scores each metric on a skill scale where 50 is the floor and 100 is the split-half ceiling. If a distribution metric such as MMD is used on cell expression for the temporal scRNA task, or on 3D MERFISH point sets, a participant who tunes against a local copy needs to know whether their local ranking depends on a bandwidth that the organisers may set differently. Organisers writing the next edition's metric spec can use the same sweep to see how much the bandwidth choice matters before fixing it.

## What the tool does
Unbiased MMD^2 with a Gaussian kernel `k(a,b) = exp(-|a-b|^2 / (2 sigma^2))`:

`MMD2_u = (sum_{i!=j} Kxx)/(n(n-1)) + (sum_{i!=j} Kyy)/(m(m-1)) - 2 mean(Kxy)`

The truth is a 50/50 two-cluster mixture in 20 dimensions. Prediction A has the right proportions but within-cluster spread x1.35 (fine-scale error). Prediction B has the right spread but 70/30 proportions (coarse error). A same-distribution replicate is included as a noise reference. Sigma is swept as a multiple of the median pairwise distance of the truth. For large sigma, `sigma^2 * MMD2_u` tends to `|mean_x - mean_y|^2` plus a small finite-sample variance term, and the tool compares that closed form with the numerical value at `sigma = 1000 * median`.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/metrics/021-mmd-bandwidth-sensitivity/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "021-mmd-bandwidth-sensitivity",
      "seed": 7,
      "median_heuristic_truth_only": 8.5617,
      "sweep": [
        {
          "sigma_over_median": 0.2,
          "mmd2_A": 0.001782,
          "mmd2_B": 0.000344,
          "mmd2_replicate": 6.7e-05,
          "worse": "A"
        },
        {
          "sigma_over_median": 0.3,
          "mmd2_A": 0.013392,
          "mmd2_B": 0.004803,
          "mmd2_replicate": 1.2e-05,
          "worse": "A"
        },
        {
          "sigma_over_median": 0.5,
          "mmd2_A": 0.02115,
          "mmd2_B": 0.022941,
          "mmd2_replicate": -0.000302,
          "worse": "B"
        },
        {
          "sigma_over_median": 1.0,
          "mmd2_A": 0.006006,
          "mmd2_B": 0.026164,
          "mmd2_replicate": -0.000565,
          "worse": "B"
        },
        {
          "sigma_over_median": 2.0,
          "mmd2_A": 0.00067,
          "mmd2_B": 0.010228,
          "mmd2_replicate": -0.000271,
          "worse": "B"
        },
        {
          "sigma_over_median": 4.0,
          "mmd2_A": 6e-05,
          "mmd2_B": 0.002874,
          "mmd2_replicate": -8.1e-05,
          "worse": "B"
        },
        {
          "sigma_over_median": 16.0,
          "mmd2_A": 1e-06,
          "mmd2_B": 0.000186,
          "mmd2_replicate": -5e-06,
          "worse": "B"
        }
      ],
      "ranking_flips_at_sigma_over_median": [
        0.5
      ],
      "large_sigma_check": {
        "A_fine_error": {
          "sigma2_times_mmd2": 0.0183,
          "closed_form_limit": 0.0183
        },
        "B_coarse_error": {
          "sigma2_times_mmd2": 3.5066,
          "closed_form_limit": 3.5066
        }
      },
      "pooled_median_bandwidth_per_submission": {
        "replicate": 8.6336,
        "A_fine_error": 9.8153,
        "B_coarse_error": 8.2585
      },
      "note": "illustrative reimplementation; check veckit for the official definition"
    }

## Reading the result
- At sigma = 0.2x and 0.3x the median, prediction A is worse (MMD^2 0.001782 vs 0.000344, and 0.013392 vs 0.004803). From 0.5x upward B is worse (0.022941 vs 0.02115 at 0.5x, and 0.026164 vs 0.006006 at 1.0x). `ranking_flips_at_sigma_over_median` is `[0.5]`.
- At the median bandwidth (1.0x) B looks about 4x worse than A. At the small end the order is reversed. A small bandwidth looks at local structure and punishes A's fine-scale error; a large one looks at the mean and the coarse structure and punishes B.
- The replicate's MMD^2 is near zero and goes slightly negative (for example -0.000565 at 1.0x), as the unbiased estimator can. Differences between predictions at that scale are noise.
- The large-sigma check matches the closed form: `sigma2_times_mmd2` is 0.0183 for A and 3.5066 for B, equal to `closed_form_limit` to the printed digits. At large bandwidth MMD is only comparing means, so A's error is almost invisible.
- Using a bandwidth from the pooled sample (prediction plus truth) gives each submission its own bandwidth: 8.6336 for the replicate, 9.8153 for A, 8.2585 for B. Two submissions are then not scored with the same kernel.

## Use it on your own predictions
    from tool import mmd2_unbiased, median_heuristic, large_sigma_limit
    sigma = median_heuristic(truth)                  # truth: (n, genes) array; returns float
    for m in (0.25, 0.5, 1, 2, 4):
        print(m, mmd2_unbiased(pred_a, truth, m * sigma), mmd2_unbiased(pred_b, truth, m * sigma))

`mmd2_unbiased(x, y, sigma)` takes two cells-by-features arrays and a bandwidth. `median_heuristic(z)` returns the median pairwise distance. `large_sigma_limit(x, y)` returns the closed-form limit of `sigma^2 * MMD2_u`. If your ranking changes within the range you consider plausible, report the range instead of one number.

## Limits
- Two hand-built error types in 20 dimensions; the flip location (0.5x) depends on that construction and will move with the data.
- Uses all cells and a dense kernel matrix, so it is only practical for a few thousand cells per sample.
- The official metric's kernel, feature space and bandwidth rule may differ. This tool does not tell you what veckit does.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
