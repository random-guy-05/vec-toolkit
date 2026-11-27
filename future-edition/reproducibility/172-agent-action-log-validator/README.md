# Toolkit 172 — Agent action log: a minimal schema and a validator for audits

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

If an agent produced a submission, the action log is the evidence of what it did. A log is only useful to an auditor if it is complete and consistent: a dropped result, a read of a file nobody declared or an unexplained hand edit of the final file each undermine it. This item defines a small schema and checks these properties mechanically.

## Why it matters for the next edition
Agent-track entries may be audited. A validated log lets an auditor check quickly that the run began with the locked prompt, that only declared inputs were read, that every tool call was answered, and that the submission hash equals the last file written. A hand edit after the agent finished is not forbidden by this tool, but it is flagged so that it can be disclosed.

## What the tool does
Every event has `seq`, `t` (non-decreasing), `actor` (`agent`, `human` or `system`) and `kind`, plus kind-specific fields (for example `sha256` for the prompt, `call_id` and `tool` for a tool call, `path` and `sha256` for file events). `validate(events, locked_prompt_sha256=None, declared_inputs=None)` returns `ok`, `errors` and `disclosures_required`.

Checks include: `bad_field`, `unknown_kind`, `unknown_actor`, `seq_not_contiguous`, `time_goes_backwards`, `first_event_not_prompt`, `prompt_not_locked_version`, `duplicate_call_id`, `result_without_call`, `call_without_result`, `read_of_undeclared_file`, `read_hash_differs_from_last_write`, `final_hash_not_last_write` and `no_final_artifact`. A human `file_write` creates a `human_file_write` disclosure, not an error.

`synthetic_log(seed)` builds a 16-event log; `mutations(ev, seed)` derives six corrupted variants.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/172-agent-action-log-validator/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_events": 16,
      "clean": {
        "ok": true,
        "errors": [],
        "disclosures": []
      },
      "dropped_tool_result": {
        "ok": false,
        "errors": [
          "call_without_result"
        ],
        "disclosures": []
      },
      "human_edit_then_final": {
        "ok": true,
        "errors": [],
        "disclosures": [
          "human_file_write"
        ]
      },
      "read_hash_mismatch": {
        "ok": false,
        "errors": [
          "read_hash_differs_from_last_write"
        ],
        "disclosures": []
      },
      "clock_backwards": {
        "ok": false,
        "errors": [
          "time_goes_backwards"
        ],
        "disclosures": []
      },
      "undeclared_input_read": {
        "ok": false,
        "errors": [
          "read_of_undeclared_file"
        ],
        "disclosures": []
      },
      "edited_prompt": {
        "ok": false,
        "errors": [
          "prompt_not_locked_version"
        ],
        "disclosures": []
      }
    }

## Reading the result
- The clean log is `ok` with no errors and no disclosures.
- Each mutation produces exactly one error code and no others: `dropped_tool_result` gives `call_without_result`; `read_hash_mismatch` gives `read_hash_differs_from_last_write`; `clock_backwards` gives `time_goes_backwards`; `undeclared_input_read` (a read of a held-out-named file nobody declared) gives `read_of_undeclared_file`; `edited_prompt` gives `prompt_not_locked_version`.
- `human_edit_then_final` is `ok: true` with disclosure `human_file_write`: a human replaced the submission file and the log is consistent about it, so it passes validation but must be declared. A log that hides the edit would fail `final_hash_not_last_write`.

## Use it on your own predictions
    from tool import validate
    events = [json.loads(line) for line in open("action_log.jsonl")]
    result = validate(events, locked_prompt_sha256=lock_hash,
                      declared_inputs={"data/train_counts.npy": sha_of_train})
    result["ok"], result["errors"], result["disclosures_required"]
If your agent framework logs in another format, convert it to these eight kinds; extra fields such as `args` are allowed and ignored.

## Limits
- The log is self-reported. The validator checks consistency, not that the logged actions were the only actions. Pair it with a hash-chained log (item 166) and the lineage graph (item 171).
- Reads are checked against declared inputs and earlier writes only; reads through a tool call that does not log them are invisible.
- Timestamps are checked only for order.
- The schema is minimal and invented here; it is not a challenge format.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
