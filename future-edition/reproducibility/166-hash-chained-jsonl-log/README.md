# Toolkit 166 — Crash-safe, hash-chained JSONL experiment log with a verifier

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A log that says "we tried 12 variants and kept this one" is only evidence if it cannot be quietly edited, and it has to survive a crash. Plain append-only files can lose half a line when a job is killed, and any line can be changed afterwards. This item gives a small log writer and verifier for both problems.

## Why it matters for the next edition
Challenge teams tune many variants against a proxy or a board. Auditors and organisers can ask how many variants were tried and in what order. A chained log makes edits and deletions visible after the fact, and a crash-safe writer means an overnight sweep that is killed mid-write still leaves a verifiable log.

## What the tool does
Each record is canonical JSON (sorted keys, compact separators) with three reserved fields: `seq` (0, 1, 2, ...), `prev` (the previous record's `h`, or 64 zeros for the first) and `h`, the SHA-256 of the record without `h`. `ChainedLog(path).append(record)` writes one line, flushes and calls `fsync`.

`verify(path)` checks every line: valid JSON, `h` matches the content (edit), `seq` is the expected number (deletion), `prev` matches the previous record's hash (deletion or reordering), and the file ends with a newline (no torn tail). On reopening, `ChainedLog` keeps the longest verifiable prefix, moves everything after it to a `.torn` sidecar, and appends a `recovered` record with the number of quarantined bytes.

The demo logs 12 variants with random alpha and proxy scores, simulates a crash, reopens, then tampers with copies.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/166-hash-chained-jsonl-log/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "clean": {
        "ok": true,
        "records": 12,
        "head_prefix": "eb9608467e0896f3"
      },
      "after_crash": {
        "ok": false,
        "errors": [
          "torn_tail(no newline)"
        ]
      },
      "after_reopen": {
        "ok": true,
        "records": 14,
        "last_events": [
          "recovered",
          "variant"
        ],
        "sidecar_exists": true
      },
      "edited_record": {
        "tampered_line": 6,
        "ok": false,
        "errors": [
          "6:hash_mismatch(edited)"
        ]
      },
      "deleted_record": {
        "tampered_line": 6,
        "ok": false,
        "errors": [
          "6:seq_gap(expected 5, got 6)",
          "6:prev_mismatch(deleted_or_reordered)"
        ]
      },
      "edited_and_rehashed": {
        "tampered_line": 6,
        "ok": false,
        "errors": [
          "7:prev_mismatch(deleted_or_reordered)"
        ]
      }
    }

## Reading the result
- The clean log verifies: 12 records, head hash prefix `eb9608467e0896f3`.
- After a simulated crash (half a line appended), `verify` reports exactly `torn_tail(no newline)`. After reopening, the log is `ok` again with 14 records: the 12 originals, a `recovered` record and the new variant; the sidecar file exists.
- Editing the proxy score on line 6 gives `6:hash_mismatch(edited)`. Deleting line 6 gives a `seq_gap(expected 5, got 6)` and a `prev_mismatch` at line 6.
- An editor who changes the score and recomputes that record's own hash is still caught, but one line later: `7:prev_mismatch`, because line 7 points to the old hash. A forger would have to rewrite every later line, which is why the head hash should be recorded elsewhere.

## Use it on your own predictions
    from tool import ChainedLog, verify
    log = ChainedLog("experiments.jsonl")
    log.append({"event": "variant", "name": "v03", "alpha": 0.4, "proxy_score": 71.2})
    verify("experiments.jsonl")      # {"ok", "records", "head", "errors"}
Record `head` somewhere you cannot edit later (a message to a collaborator, a file in a separate repository, the manifest of item 163). Keys `seq`, `prev` and `h` are reserved; `NaN` values are rejected by the JSON writer.

## Limits
- This is tamper evidence, not tamper prevention. Someone who controls the whole file can rebuild the entire chain. Its value comes from an externally recorded head hash or periodic checkpoints.
- Deleting records from the end of the log is invisible unless you know the expected head or record count.
- Records are not signed, and there is no clock source: timestamps are whatever you write.
- One writer per file. Concurrent appenders can interleave and break the chain; use one log per process.
- `fsync` behaviour depends on the file system and storage hardware.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
