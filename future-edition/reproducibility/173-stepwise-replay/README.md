# Toolkit 173 — Stepwise replay: record every intermediate once, find the first step that stops reproducing

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When a rebuild does not match, an end-to-end rerun shows that everything after some point differs, which hides where the change entered. This item records the intermediates once so that every later check is local.

## Why it matters for the next edition
Prediction pipelines for the next edition have several stages (normalise, project, cluster, smooth, sample counts). If a library update changes one stage in the last float bits, the final file can still differ or, as here, can come out unchanged. A stepwise replay names the stage that stopped reproducing even when later stages hide or amplify the change.

## What the tool does
`record(steps, x0, seed, store)` runs a list of `(name, fn(x, seed))` steps, saves the input and each output as `.npy` and returns each step's SHA-256. `replay_stepwise(steps, seed, store, rec)` re-executes step i on the recorded output of step i-1, compares the hash to the record and reports `reproduces` and the maximum absolute difference; `replay_end_to_end` feeds each step the replayed output of the previous one. `first_divergence(report)` gives the first non-reproducing step.

The toy pipeline has five steps: normalise (log1p of depth-scaled counts), project (a seeded random projection), cluster (k-means with a seeded start), smooth (mix a point with its cluster mean) and to_counts (Poisson sampling). The demo changes `project` to compute in float32.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/173-stepwise-replay/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "unchanged_pipeline_first_divergence": null,
      "changed_step": "project (float32 instead of float64)",
      "stepwise": {
        "first_divergence": 1,
        "divergent_steps": [
          "project"
        ],
        "steps": [
          {
            "name": "normalise",
            "reproduces": true,
            "max_abs_diff": 0.0
          },
          {
            "name": "project",
            "reproduces": false,
            "max_abs_diff": 2.07e-05
          },
          {
            "name": "cluster",
            "reproduces": true,
            "max_abs_diff": 0.0
          },
          {
            "name": "smooth",
            "reproduces": true,
            "max_abs_diff": 0.0
          },
          {
            "name": "to_counts",
            "reproduces": true,
            "max_abs_diff": 0.0
          }
        ]
      },
      "end_to_end": {
        "first_divergence": 1,
        "divergent_steps": [
          "project",
          "cluster",
          "smooth"
        ],
        "steps": [
          {
            "name": "normalise",
            "reproduces": true,
            "max_abs_diff": 0.0
          },
          {
            "name": "project",
            "reproduces": false,
            "max_abs_diff": 2.07e-05
          },
          {
            "name": "cluster",
            "reproduces": false,
            "max_abs_diff": 2.07e-05
          },
          {
            "name": "smooth",
            "reproduces": false,
            "max_abs_diff": 1.13e-05
          },
          {
            "name": "to_counts",
            "reproduces": true,
            "max_abs_diff": 0.0
          }
        ]
      }
    }

## Reading the result
- The unchanged pipeline replays with no divergence (`null`).
- With the float32 projection, the stepwise replay shows only `project` as non-reproducing (maximum absolute difference 2.07e-05); `cluster`, `smooth` and `to_counts` reproduce, because each starts from the recorded input.
- The end-to-end replay reports `project`, `cluster` and `smooth` as divergent (differences 2.07e-05, 2.07e-05 and 1.13e-05), so it blames three steps for one change.
- `to_counts` reproduces end to end although its inputs changed: the Poisson draws absorbed the tiny change. A final-file hash check would have said "reproduced" and missed the changed stage. The exact differences depend on the BLAS in use; the pattern is what to look for.

## Use it on your own predictions
    from tool import record, replay_stepwise, first_divergence
    steps = [("normalise", normalise), ("project", project), ...]      # each fn(x, seed) -> ndarray
    rec = record(steps, x0, seed, store_dir)                           # during the original run
    report = replay_stepwise(steps_in_new_environment, seed, store_dir, rec)
    first_divergence(report)                                           # step index or None
Steps must take and return one NumPy array; wrap multi-array stages in a stacking function.

## Limits
- The store holds a full copy of every intermediate, which can be large for real cell-by-gene arrays; record hashes only and keep arrays for the stages you suspect.
- Steps must be deterministic given `(x, seed)`; a step with hidden randomness shows up as non-reproducing at every replay.
- Only array-to-array stages are supported, and `reproduces` means exact byte equality of the `.npy` bytes.
- It finds the first changed step but not why; use item 164 to look at the bytes and item 169 for summation order.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
