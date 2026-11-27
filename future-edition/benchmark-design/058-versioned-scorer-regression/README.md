# Toolkit 058 — Versioned scorer releases with golden-fixture regression tests

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A scorer that changes between editions, or in the middle of one, can silently reorder a board. This item shows a small regression harness: seeded fixtures with edge cases, a golden record of fixture hashes and scores for each released scorer version, and a comparison that only lets a change through when a version bump declares it.

## Why it matters for the next edition
The scorer is code and will be refactored between annual editions. A pure refactor must not move any score; an intended change must be announced and versioned. Without fixtures, a one-line change (for example a different degrees-of-freedom convention in a standardisation) can alter every score without anyone noticing.

## What the tool does
- `fixture_set(seed)`: seven seeded (submission, truth) pairs, including a constant gene, duplicated cells, and a tiny n.
- `array_hash(*arrays)`: sha256 over shape and float64 bytes, to check that the fixture itself did not change.
- `golden_record(scorer, version, fixtures)`: version, hashes and scores.
- `compare(golden, scorer, new_version, fixtures, rtol, atol)`: returns `PASS` (no change), `PASS_DECLARED_CHANGE` (changed, and major or minor version differs), or `FAIL` (changed under a patch bump, or a fixture hash differs).
- Three example scorer versions: a summation-order change, a silent ddof change, and the same ddof change declared as 1.1.0.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/058-versioned-scorer-regression/tool.py --seed 7

## Reference output (seed 7)
    {
      "fixtures": {
        "gaussian_0": "4064e0ec90db7517",
        "gaussian_1": "98cbe210af2a1afb",
        "gaussian_2": "5e63a0ed9a429c15",
        "gaussian_3": "447b19933d6b5778",
        "constant_gene": "44952fe93671d13c",
        "duplicate_cells": "026bafb621ccf3f9",
        "tiny_n": "6cbfe8484169c8e2"
      },
      "reports": [
        {
          "from": "1.0.0",
          "to": "1.0.0",
          "status": "PASS",
          "fixture_hash_mismatch": [],
          "n_changed": 0
        },
        {
          "from": "1.0.0",
          "to": "1.0.2",
          "status": "PASS",
          "fixture_hash_mismatch": [],
          "n_changed": 0
        },
        {
          "from": "1.0.0",
          "to": "1.0.1",
          "status": "FAIL",
          "fixture_hash_mismatch": [],
          "n_changed": 7
        },
        {
          "from": "1.0.0",
          "to": "1.1.0",
          "status": "PASS_DECLARED_CHANGE",
          "fixture_hash_mismatch": [],
          "n_changed": 7
        }
      ],
      "tampered_fixture_report": {
        "status": "FAIL",
        "hash_mismatch": [
          "tiny_n"
        ]
      }
    }

## Reading the result
- Re-running 1.0.0 on the golden record gives `PASS` with 0 changed fixtures.
- A summation-order refactor (1.0.2) gives `PASS`: its differences are below the tolerance (rtol 1e-9).
- The ddof refactor under a patch bump (1.0.1) gives `FAIL` with 7 of 7 fixtures changed.
- The same code declared as 1.1.0 gives `PASS_DECLARED_CHANGE`: the change is allowed because it is announced.
- Altering one fixture (`tiny_n`) is caught by the hash check and reported as `FAIL` with `hash_mismatch: ["tiny_n"]`.

Mitigation for organisers: keep golden records in the scorer repository, run the comparison in continuous integration, make a score-changing release a minor or major version and re-score the affected board (or archive it with the old version), and publish the scorer version next to every board.

## Use it on your own scorer / predictions
    from tool import fixture_set, golden_record, compare
    gold = golden_record(my_scorer_v1, "1.0.0", fixtures)      # fixtures: {name: (submission, truth)}
    report = compare(gold, my_scorer_v2, "1.0.1", fixtures)
Store `gold` as JSON. For your own fixtures, add edge cases that hurt your metric (empty types, missing genes, ties).

## Limits
- Seven small fixtures do not exercise a real scorer's code paths; coverage is your job.
- Stored hashes assume the same float64 byte layout; fixtures made from other dtypes need their own hash rule.
- Tolerances are a judgement call: too tight flags harmless numerical changes, too loose misses small real ones.
- The "declared change" rule checks that the version moved, not that a change log exists.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
