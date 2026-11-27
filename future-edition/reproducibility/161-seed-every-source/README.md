# Toolkit 161 — Seeding every source of randomness, including Python's per-process string-hash order

**Area:** Agent-track reproducibility and engineering · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

A pipeline can seed NumPy, pass a same-process rerun, and still write a different file in every fresh process. The cause is that Python randomises the hash of strings per process, so iterating a `set` of gene names visits them in a different order each time. This item demonstrates the effect in real child interpreters and shows which coding patterns are immune.

## Why it matters for the next edition
Agent-track entries may be rebuilt from a locked prompt in a new process, on another day, by an auditor. Gene panels, cell-type names and stage labels are strings, and top-k gene selection, marker lists and tie-breaking are everywhere in temporal scRNA, 3D MERFISH and perturbation pipelines. When expression values tie (zeros, clipped values, equal means), the chosen subset follows set order, so a rebuild can select different genes and change the submission without any error message.

## What the tool does
A child program builds a synthetic panel of 40 gene names from a fixed seed and picks the top 8 in six ways. It prints one SHA-256 digest per way. The parent launches the child in fresh interpreters with `-s` and a minimal environment, in an empty temporary directory, once per `PYTHONHASHSEED`:

1. `set_iteration`: take the first k items of `[g for g in set_of_names]`.
2. `sorted_iteration`: `sorted(set_of_names)[:k]`.
3. `ranked_from_set`: sort a set by a key where every value ties, so the set order decides.
4. `ranked_with_tiebreak`: the same sort with key `(value, name)`.
5. `numpy_unseeded`: `default_rng()` with no seed.
6. `numpy_seeded`: `default_rng(seed)`.

A variant is reproducible if all hash seeds give one distinct digest. A second pass runs the same hash seed twice to separate the hash-order effect from true randomness.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/161-seed-every-source/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "child_processes": 4,
      "hash_seeds_used": [
        944902,
        625094,
        897213,
        684179
      ],
      "across_hash_seeds": {
        "set_iteration": {
          "distinct_outputs": 4,
          "reproducible": false
        },
        "sorted_iteration": {
          "distinct_outputs": 1,
          "reproducible": true
        },
        "ranked_from_set": {
          "distinct_outputs": 4,
          "reproducible": false
        },
        "ranked_with_tiebreak": {
          "distinct_outputs": 1,
          "reproducible": true
        },
        "numpy_unseeded": {
          "distinct_outputs": 4,
          "reproducible": false
        },
        "numpy_seeded": {
          "distinct_outputs": 1,
          "reproducible": true
        }
      },
      "same_hash_seed_twice": {
        "set_iteration": true,
        "sorted_iteration": true,
        "ranked_from_set": true,
        "ranked_with_tiebreak": true,
        "numpy_unseeded": false,
        "numpy_seeded": true
      },
      "lesson": "seed NumPy AND sort (or tie-break) anything iterated from a set of strings; set PYTHONHASHSEED in the launcher if hash order is unavoidable"
    }

## Reading the result
- With four different hash seeds, `set_iteration` and `ranked_from_set` give 4 distinct outputs out of 4 runs: the result depends on the hash seed, not on the pipeline seed (7 here). `numpy_unseeded` also gives 4.
- `sorted_iteration`, `ranked_with_tiebreak` and `numpy_seeded` give 1 distinct output: they are immune.
- With the same hash seed run twice, `set_iteration` and `ranked_from_set` become `true` (repeatable), while `numpy_unseeded` stays `false`. So a fixed `PYTHONHASHSEED` is a workaround for set order only, and it is unrelated to NumPy seeding.
- The practical rule in the `lesson` field: seed NumPy, and sort or tie-break anything that is iterated from a set of strings. Seeding NumPy alone leaves `set_iteration` and `ranked_from_set` non-reproducible.

## Use it on your own predictions
    from tool import seed_everything, hash_seed_is_fixed, run_child, reproducibility_table
    rng = seed_everything(7)          # seeds `random` and returns np.random.default_rng(7)
    hash_seed_is_fixed()              # True only if PYTHONHASHSEED was set to an integer before start-up
    # compare your own child program: run_child(seed, hash_seed, workdir) -> dict of digests
    runs = [run_child(7, h, workdir) for h in (1, 2, 3)]
    reproducibility_table(runs)       # {variant: {"distinct_outputs": n, "reproducible": bool}}
To test your own pipeline, replace `CHILD_CODE` with a script that prints a JSON object of digests of the artefacts you care about, then call it under several hash seeds. `PYTHONHASHSEED` must be set in the environment of the launching process; `seed_everything` cannot change it for the running interpreter.

## Limits
- Only string-hash order is covered. Dict order is insertion order in current Python and is not affected; `set` of integers is deterministic for small ints but not something to rely on.
- The tied-values setup is deliberately extreme (all means equal). With real, untied values, `ranked_from_set` would agree across hash seeds; it fails only on exact ties, which do occur after clipping, rounding or zero counts.
- Other process-level sources (thread count, BLAS, floating-point summation order, timestamps) are covered by other items in this area.
- The check launches child interpreters of the current Python only; it does not test other Python versions.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
