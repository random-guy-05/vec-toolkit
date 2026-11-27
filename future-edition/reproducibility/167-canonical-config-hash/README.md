# Toolkit 167 — Canonical config hashing: same settings give the same run id, real changes give a new one

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Run ids derived from `hash(str(config))` or `json.dumps(config)` change when keys come in a different order, when a NumPy scalar appears, or when 25000 becomes 25000.0, and they ignore nothing, so a changed log path gives a new id. The opposite error is worse: two runs that really differ can share an id. This item gives a canonical form with an explicit list of keys that do not count.

## Why it matters for the next edition
Sweeps over interpolation or extrapolation settings produce hundreds of runs, and the files and logs are named by run id. A stable id means that a rebuild with the same settings finds the same cache entry and manifest, and that a result can be traced to one exact configuration. A real change in a weight, an alpha or the order of stages must produce a new id.

## What the tool does
`canonicalize(obj, ignore=DEFAULT_IGNORE, integral_floats_as_int=True)` returns a plain structure:
- dict keys sorted and required to be strings; keys in `ignore` (`verbose`, `log_dir`, `progress_bar`, `n_workers`, `notes`) removed at every depth;
- tuples, lists, sets (sorted) and NumPy arrays become lists; NumPy scalars become Python values;
- `-0.0` becomes `0`; floats with integral values below 2^53 become ints; NaN and inf raise `ValueError`;
- floats keep full `repr` precision, so `0.1 + 0.2` and `0.3` have different hashes, and list order is preserved (it can be meaningful).

`config_hash(cfg)` is the SHA-256 of the compact canonical JSON; `run_id(cfg, n=12)` is its first n hex characters. `naive_hash(cfg)` is the common `json.dumps(cfg, default=str)` hash, kept for comparison.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/167-canonical-config-hash/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "run_id": "89895c4cacc1",
      "same_hash_as_base": {
        "keys_reordered": {
          "canonical_same": true,
          "naive_same": false
        },
        "tuple_instead_of_list": {
          "canonical_same": true,
          "naive_same": true
        },
        "numpy_scalars": {
          "canonical_same": true,
          "naive_same": false
        },
        "integral_float": {
          "canonical_same": true,
          "naive_same": false
        },
        "ignored_keys_changed": {
          "canonical_same": true,
          "naive_same": false
        },
        "alpha_changed_in_last_digit": {
          "canonical_same": false,
          "naive_same": false
        },
        "weights_changed": {
          "canonical_same": false,
          "naive_same": false
        },
        "stage_order_swapped": {
          "canonical_same": false,
          "naive_same": false
        }
      },
      "nan_rejected": true,
      "full_float_precision_kept(0.1+0.2 != 0.3)": true,
      "note": "semantic changes (alpha, weights, stage order) must change the hash; representation changes and ignored keys must not"
    }

## Reading the result
- The run id for the demo configuration is `89895c4cacc1`.
- Reordered keys, a tuple in place of a list, NumPy scalars, `25000.0` for `25000`, and changed `verbose`, `log_dir` and `n_workers` all keep the canonical hash (`canonical_same: true`).
- The naive hash changes for four of those five (`naive_same: false`); the tuple case is the exception because `json.dumps` already writes tuples as lists. The naive hash's weak point is therefore key order, NumPy scalars, 25000.0 and logging fields.
- A change of 1e-12 in `alpha`, new `weights` and swapped stage order all change the canonical hash. Stage order is part of the setting, so it is not normalised away.
- `nan_rejected` is `true` and `full_float_precision_kept` is `true`.

## Use it on your own predictions
    from tool import config_hash, run_id
    cfg = {"task": "heart_extrap", "seed": 7, "model": {"alpha": 0.4, "stages": ["E9.5", "E10.5"]}, "n_workers": 8}
    run_id(cfg)                         # same id on any machine, for any key order
    config_hash(cfg, ignore=("verbose", "log_dir", "n_workers"))   # your own list of non-semantic keys
Decide the ignore list deliberately: keys that change results (seed, thread count if your code is not worker-invariant, see item 170) must not be on it.

## Limits
- The ignore list is a judgement. Dropping a key that actually matters makes two different runs share an id; the default `n_workers` is only safe for worker-count-invariant code.
- Keys in `ignore` are removed at all depths, including a nested key that happens to share a name.
- Treating 25000 and 25000.0 as equal is optional (`integral_floats_as_int=False`).
- Only config values are hashed. Code and input data are not; item 168 combines them.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
