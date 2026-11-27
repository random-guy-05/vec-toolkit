# Toolkit 170 — Results that do not depend on the number of workers: fixed chunks, per-chunk seed streams, ordered reduction

**Area:** Agent-track reproducibility and engineering · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

A generator that splits work one part per worker and seeds each with `seed + worker_id` gives a different file on a 4-core laptop and a 16-core cloud machine, even with a fixed seed. The files are statistically equivalent but not byte-identical, so an auditor on another machine cannot reproduce the submission. This item shows the problem and the three rules that remove it.

## Why it matters for the next edition
Simulating cells or sampling spatial points for a heart or embryo prediction is easy to parallelise, and agent-written code often does it by default. If the number of workers is not an input to the result, rebuilds on any machine give the same predictions, and `n_workers` can safely stay out of the config hash (item 167).

## What the tool does
Three rules:
1. Split the work into chunks of a fixed size (`chunk_size=128` cells) that does not depend on the worker count.
2. Give chunk i its own stream, `default_rng(SeedSequence(seed, spawn_key=(i,)))`: a pure function of the root seed and the chunk index (`chunk_streams`).
3. Combine chunk results in chunk order (`invariant_parallel`); for sums, combine per-chunk partial sums with `math.fsum` (`invariant_reduce`).

`naive_parallel` splits `np.array_split(n_cells, workers)` and seeds worker w with `seed + w`. The demo generates 3,000 cells of 20 genes with Poisson counts and depth jitter on a thread pool with 1, 2, 3, 4 and 8 workers, with both designs.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/170-worker-count-invariance/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_cells": 3000,
      "worker_counts": [
        1,
        2,
        3,
        4,
        8
      ],
      "naive": {
        "distinct_outputs": 5,
        "digest_by_workers": {
          "1": "67e4c1c5e514138b",
          "2": "2e1b1460e30cd090",
          "3": "396d6cb2d5462d01",
          "4": "9a3dfaba3ed4127f",
          "8": "f135e7e88db3b79e"
        },
        "fraction_cells_changed_vs_1_worker": {
          "1": 0.0,
          "2": 1.0,
          "3": 1.0,
          "4": 1.0,
          "8": 1.0
        }
      },
      "invariant": {
        "distinct_outputs": 1,
        "digest_by_workers": {
          "1": "b86a56fd77419c19",
          "2": "b86a56fd77419c19",
          "3": "b86a56fd77419c19",
          "4": "b86a56fd77419c19",
          "8": "b86a56fd77419c19"
        },
        "reduction_distinct_values": 1
      },
      "summary_statistics_still_agree": {
        "naive_mean_count_range": 0.015649999999999942,
        "note": "the naive outputs are statistically equivalent but not byte-identical"
      }
    }

## Reading the result
- The naive design has 5 distinct outputs for 5 worker counts. Compared with the 1-worker result, a fraction 1.0 of cells change for 2, 3, 4 and 8 workers: not a few cells, every cell, because the streams are different.
- The invariant design gives the same digest, `b86a56fd77419c19`, for every worker count, and the fsum-reduced mean library size has one distinct value.
- The naive outputs are still statistically equivalent: the mean count differs by only about 0.016 across worker counts. That is why the problem goes unnoticed in summary plots and shows up only as a byte-level mismatch in a rebuild.

## Use it on your own predictions
    from tool import invariant_parallel, chunk_streams
    cells = invariant_parallel(seed=7, n_cells=25000, workers=8, mu=gene_means, chunk_size=128)
    # in your own code: for chunk i use  rng = chunk_streams(seed, n_chunks)[i]
Treat `chunk_size` as part of the configuration: it defines the result, unlike the number of workers.

## Limits
- Changing `chunk_size` changes the output. It must be recorded with the other parameters.
- The demo uses threads. With processes you still need to pass streams or `(seed, chunk_index)` to each task, not a generator object.
- Invariance of the random draws does not make floating-point reductions invariant; use fixed chunks and an ordered or exact combine, as in `invariant_reduce`.
- Libraries that use their own threads inside a step (BLAS) are not controlled here; see item 162 for recording those settings.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
