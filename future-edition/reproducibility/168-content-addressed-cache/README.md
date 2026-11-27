# Toolkit 168 — Content-addressed result cache keyed by code, config and input bytes

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Caching an OT solve or a large kNN graph saves hours, but a cache keyed only by function name and arguments returns the old result after the code or an input file changes, and the stale array then flows into a submission. This item keys the cache on everything that determines the answer.

## Why it matters for the next edition
Interpolation, extrapolation and perturbation pipelines repeat the same expensive step with small changes in code, config and data. With a content-addressed cache, a rebuild is faster and a changed input or edited function cannot silently reuse an old result, which is the failure that makes a rebuild not match the submission.

## What the tool does
The key is the SHA-256 of a JSON record with three parts:
- `function_digest(fn)`: qualified name plus the bytecode, names and constants of the function, recursively through nested code objects (frozenset constants are sorted);
- the canonical config JSON (sorted keys, NaN rejected);
- `array_digest(a)` of every input array: dtype string, shape and C-ordered bytes, so memory layout does not matter but dtype and shape do.

`ContentCache(root).get_or_compute(fn, arrays, config)` looks up the entry, re-hashes the stored bytes against the sidecar `.sha256`, and returns it on a match; otherwise it recomputes, writes to a temporary file and moves it into place atomically, then writes the sidecar. `stats` counts hits, misses and corrupted entries. `NaiveCache` (key: function name and config) is the anti-pattern.

The demo runs a neighbour-smoothing step through six events, including an edited function that keeps the same name.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/168-content-addressed-cache/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "events": [
        {
          "step": "first_call",
          "content_cache_correct": true,
          "naive_cache_correct": true
        },
        {
          "step": "repeat_call",
          "content_cache_correct": true,
          "naive_cache_correct": true
        },
        {
          "step": "input_changed",
          "content_cache_correct": true,
          "naive_cache_correct": false
        },
        {
          "step": "config_changed",
          "content_cache_correct": true,
          "naive_cache_correct": true
        },
        {
          "step": "code_changed_same_name",
          "content_cache_correct": true,
          "naive_cache_correct": false
        },
        {
          "step": "after_corruption",
          "content_cache_correct": true,
          "naive_cache_correct": true
        }
      ],
      "content_cache_stats": {
        "hits": 1,
        "misses": 5,
        "corrupt_recomputed": 1
      },
      "naive_cache_stats": {
        "hits": 4,
        "misses": 2
      },
      "function_digests_differ": true
    }

## Reading the result
- The content cache is correct at every step (`content_cache_correct: true` six times).
- The naive cache is wrong twice: after `input_changed` (one count in one cell changed) and after `code_changed_same_name` (a rewritten function with the same name), where it returns the old result.
- The content cache stats are `hits: 1, misses: 5, corrupt_recomputed: 1`: only `repeat_call` hits; the changed input, config and code all miss; and the flipped byte in the stored entry is detected and recomputed. The naive cache reports 4 hits and 2 misses; two of its four hits (`input_changed`, `code_changed_same_name`) returned stale results.
- `function_digests_differ` is `true`: the two versions are told apart even with the same name.

## Use it on your own predictions
    from tool import ContentCache
    cache = ContentCache("cache_dir")
    arr = cache.get_or_compute(ot_plan, {"a": mass_a, "b": mass_b, "cost": cost}, {"epsilon": 0.05})
`fn(**arrays, **config)` must return an array; arrays are passed by keyword. Put every input that matters into `arrays` or `config`.

## Limits
- The function digest sees the function's own bytecode and constants, not the globals, closures, default values or imported libraries it uses. A change in a helper function or in a library version does not change the key; include version strings in `config` or digest helpers explicitly.
- Bytecode differs between Python versions, so cache entries are not portable across interpreters (a safe failure: they simply miss).
- Only functions returning one NumPy array are supported, and `allow_pickle` is off.
- Randomness inside `fn` must be controlled through `config`.
- There is no eviction.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
