# Toolkit 175 — Agent-track disclosure bundle: a machine-checkable checklist with cross-file checks

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A disclosure in prose is hard to audit, and a checklist that tests only whether files exist can be satisfied with empty files. This item checks that the files agree with each other.

## Why it matters for the next edition
Agent-track teams may be asked to show the prompt, the environment, the action log, external data and any human intervention behind a submission. A bundle that is consistent across those files lets an organiser verify an entry in seconds, and shows the team where its own disclosure has gaps before submitting.

## What the tool does
Bundle layout (relative paths): `prompt/locked_prompt.txt` and `prompt/lock.json`, `manifest.json`, one file in `submission/`, `environment.json`, `action_log.jsonl`, `external_data.json`, `human_interventions.json`, `agent.json`, `rebuild.sh`.

`check_bundle(root)` runs ten required checks (prompt present and matching its lock hash, a single submission file whose hash is listed in the manifest, environment recorded, action log parseable, external data each with a licence and purpose, a human-interventions file whose length covers the human events in the log, agent model and version) and two recommended ones (`rebuild.sh` runs the same `python3` commands as the prompt, and the log's `final_artifact` hash equals the submission). It returns `complete`, pass counts, the failed ids and each check's detail.

`make_bundle(root, seed)` writes a consistent synthetic bundle used by the demo, which then applies five defects to copies.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/175-agent-disclosure-bundle-check/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "complete": {
        "complete": true,
        "required_passed": "10/10",
        "recommended_passed": "2/2",
        "failed": []
      },
      "prompt_edited_after_lock": {
        "complete": false,
        "required_passed": "9/10",
        "recommended_passed": "2/2",
        "failed": [
          "prompt_matches_lock"
        ]
      },
      "undisclosed_human_edit": {
        "complete": false,
        "required_passed": "9/10",
        "recommended_passed": "2/2",
        "failed": [
          "human_interventions_match_log"
        ]
      },
      "submission_replaced_after_manifest": {
        "complete": false,
        "required_passed": "9/10",
        "recommended_passed": "1/2",
        "failed": [
          "manifest_lists_submission_hash",
          "final_artifact_in_log_matches_submission"
        ]
      },
      "external_data_without_licence": {
        "complete": false,
        "required_passed": "9/10",
        "recommended_passed": "2/2",
        "failed": [
          "external_data_licensed_and_scoped"
        ]
      },
      "rebuild_script_drifted": {
        "complete": true,
        "required_passed": "10/10",
        "recommended_passed": "1/2",
        "failed": [
          "rebuild_script_matches_prompt_commands"
        ]
      }
    }

## Reading the result
- The complete bundle passes 10/10 required and 2/2 recommended checks.
- Each defect fails exactly the checks it should: an edited prompt fails `prompt_matches_lock`; a human `file_write` in the log with an empty interventions file fails `human_interventions_match_log`; a submission replaced after the manifest fails both `manifest_lists_submission_hash` and (recommended) `final_artifact_in_log_matches_submission`; external data without a licence fails `external_data_licensed_and_scoped`.
- `rebuild_script_drifted` (30000 cells where the prompt says 25000) fails only the recommended check: `complete` stays `true` with `recommended_passed: 1/2`. Whether a script drift should be required is a policy choice for the organisers.
- The demo bundle uses placeholder content (for example `numpy.version: 2.x`) and a made-up agent name.

## Use it on your own predictions
    python3 future-edition/reproducibility/175-agent-disclosure-bundle-check/tool.py --bundle path/to/bundle
    from tool import check_bundle
    r = check_bundle("path/to/bundle")
    r["complete"], r["failed"]
The check does not modify the bundle. Adapt the layout constants in `check_bundle` if your bundle differs.

## Limits
- The layout and the required/recommended split are invented for this toolkit; they are not an official challenge format.
- Consistency is not honesty. A consistent bundle can still describe a different process from the real one.
- `human_interventions_match_log` compares counts, not content; the validator in item 172 checks the log itself.
- The environment check looks only for two keys; use item 162 for a real fingerprint.
- The rebuild script comparison reads only lines that start with `python3`.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
