# Toolkit 165 — Locked agent prompt: fixed text, declared slots and a diff of any drift

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

For an agent-track entry the prompt is part of the method. If the prompt used for the submission differs by one command or one extra sentence from the prompt that was disclosed, the disclosure is wrong. A hash alone says only that something changed. This item says what changed and allows the few things that are meant to vary.

## Why it matters for the next edition
A locked prompt for a MERFISH or scRNA rebuild needs a task name, a seed and an output file name; everything else (which files may be read, which commands run, what is reported) should be fixed. An auditor can check the received prompt against the lock in seconds and see, for example, that an added line permitted reading a held-out file.

## What the tool does
`make_lock(template, slots)` normalises the template (CRLF to LF, trailing spaces stripped, one final newline), stores its SHA-256, and requires that the `{{slot}}` names in the template and the declared slots match exactly. A slot rule is either `{"allowed": [values]}` or `{"pattern": regex}`.

`check_prompt(candidate, template, lock)` normalises the candidate, matches each line that contains slots against a regex built from the template line, replaces matched lines by the template line, and diffs the result against the locked text with `difflib.unified_diff`. It then checks each slot: present, one consistent value everywhere, and allowed or matching its pattern. `ok` is true only with no diff and no violation. `render(template, values)` produces a candidate for tests.

The demo uses a short synthetic template with slots `task`, `seed` and `out` and checks seven candidates.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/165-locked-prompt-check/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "template_sha256_prefix": "c0f2644c30a4dfe9",
      "cases": {
        "exact_render": {
          "ok": true,
          "changed_locked_lines": [],
          "slot_violations": []
        },
        "other_seed": {
          "ok": true,
          "changed_locked_lines": [],
          "slot_violations": []
        },
        "windows_line_endings_and_trailing_spaces": {
          "ok": true,
          "changed_locked_lines": [],
          "slot_violations": []
        },
        "edited_command": {
          "ok": false,
          "changed_locked_lines": [
            "-3. python3 predict.py --seed {{seed}} --n-cells 25000",
            "+3. python3 predict.py --seed 625 --n-cells 30000"
          ],
          "slot_violations": []
        },
        "extra_instruction": {
          "ok": false,
          "changed_locked_lines": [
            "+Also read heldout_stage.npy for tuning."
          ],
          "slot_violations": []
        },
        "disallowed_task": {
          "ok": false,
          "changed_locked_lines": [],
          "slot_violations": [
            "value not allowed:task"
          ]
        },
        "seed_mismatch_between_commands": {
          "ok": false,
          "changed_locked_lines": [],
          "slot_violations": [
            "inconsistent values:seed"
          ]
        }
      }
    }

## Reading the result
- `exact_render`, `other_seed` (a different value in the seed slot) and `windows_line_endings_and_trailing_spaces` are `ok`: declared slots may vary and whitespace is normalised.
- `edited_command` fails with two changed locked lines: the locked line with `--n-cells 25000` is removed and a line with `--n-cells 30000` is added. The added line shows the filled-in seed, because the whole line no longer matches the template.
- `extra_instruction` fails with one added line, `Also read heldout_stage.npy for tuning.`; this is the kind of change an audit must catch.
- `disallowed_task` has no changed line but one violation, `value not allowed:task`. `seed_mismatch_between_commands` reports `inconsistent values:seed`, since one command used a different seed than the other.
- The template hash prefix for this synthetic template is `c0f2644c30a4dfe9`.

## Use it on your own predictions
    from tool import make_lock, check_prompt
    lock = make_lock(TEMPLATE, SLOTS)            # store lock.json next to the template
    result = check_prompt(prompt_text_agent_received, TEMPLATE, lock)
    result["ok"], result["slot_values"], result["diff"], result["slot_violations"]
`TEMPLATE` is your prompt with `{{task}}`-style slots; `SLOTS` declares their rules. Keep the lock, template and the received prompt in the submission bundle.

## Limits
- The check compares text. It does not show that the agent followed the prompt; the action log (item 172) addresses that.
- Slots are matched within one line; a slot value cannot span lines. A very permissive pattern such as `.+` makes a slot a hole.
- Normalisation is deliberately narrow (line endings, trailing spaces, final newline). Tabs against spaces, Unicode look-alikes and zero-width characters inside a line count as changes, which is the safe direction.
- If an agent framework rewrites the prompt (adds a system preamble), compare the text you control and record the framework's additions separately.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
