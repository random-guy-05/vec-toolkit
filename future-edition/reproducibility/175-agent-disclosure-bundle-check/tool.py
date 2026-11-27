"""Agent-track disclosure bundle: a machine-checkable checklist with cross-file consistency checks.

A disclosure that lives in prose is hard to audit. This item defines a small
bundle layout that an agent-track team can ship next to a submission and a
checker that does more than test for file presence: it cross-checks that the
prompt matches its lock hash, that the manifest lists the submission with its
real hash, that every external data source names a licence and a use, that
human interventions are declared whenever the action log shows a human
actor, and that the rebuild script runs the same commands as the locked
prompt. Each check is marked required or recommended.

Bundle layout (all paths relative to the bundle root):
  prompt/locked_prompt.txt   prompt/lock.json {"sha256"}
  manifest.json {"outputs": [{"path", "sha256"}]}   submission/<file>
  environment.json   action_log.jsonl   external_data.json [{"name","licence","used_for"}]
  human_interventions.json [ ... ]   agent.json {"model", "version"}   rebuild.sh
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import shutil
import tempfile

import numpy as np


def _sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _json(p: pathlib.Path):
    try:
        return json.loads(p.read_text())
    except Exception:
        return None


def _commands(text: str) -> list[str]:
    return [m.group(1).strip() for m in re.finditer(r"^(?:\d+\.\s*)?(python3 [^\n]+)$", text, re.M)]


def check_bundle(root) -> dict:
    root = pathlib.Path(root)
    R, results = "required", []
    def add(cid, level, ok, detail=""):
        results.append({"id": cid, "level": level, "ok": bool(ok), "detail": detail})

    prompt, lock = root / "prompt/locked_prompt.txt", _json(root / "prompt/lock.json")
    add("prompt_present", R, prompt.exists())
    add("prompt_matches_lock", R, prompt.exists() and isinstance(lock, dict) and lock.get("sha256") == _sha(prompt))

    man = _json(root / "manifest.json")
    subs = sorted((root / "submission").glob("*")) if (root / "submission").exists() else []
    add("submission_present", R, len(subs) == 1, f"{len(subs)} files")
    listed = {o.get("path"): o.get("sha256") for o in (man or {}).get("outputs", [])} if isinstance(man, dict) else {}
    sub_ok = len(subs) == 1 and listed.get(f"submission/{subs[0].name}") == _sha(subs[0])
    add("manifest_lists_submission_hash", R, sub_ok)

    env = _json(root / "environment.json")
    add("environment_recorded", R, isinstance(env, dict) and {"python.version", "numpy.version"} <= set(env or {}))

    log_p = root / "action_log.jsonl"
    events = []
    if log_p.exists():
        for ln in log_p.read_text().splitlines():
            try:
                events.append(json.loads(ln))
            except json.JSONDecodeError:
                events.append(None)
    add("action_log_parseable", R, log_p.exists() and events and None not in events)

    ext = _json(root / "external_data.json")
    ext_ok = isinstance(ext, list) and all(isinstance(e, dict) and e.get("licence") and e.get("used_for") for e in ext)
    add("external_data_licensed_and_scoped", R, ext_ok)

    hum = _json(root / "human_interventions.json")
    human_events = [e for e in events if isinstance(e, dict) and e.get("actor") == "human"]
    add("human_interventions_file", R, isinstance(hum, list))
    add("human_interventions_match_log", R, isinstance(hum, list) and len(hum) >= len(human_events),
        f"{len(human_events)} human events in log, {len(hum) if isinstance(hum, list) else 'n/a'} declared")

    agent = _json(root / "agent.json")
    add("agent_identified", R, isinstance(agent, dict) and agent.get("model") and agent.get("version"))

    rb = root / "rebuild.sh"
    same_cmds = rb.exists() and prompt.exists() and _commands(rb.read_text()) == _commands(prompt.read_text())
    add("rebuild_script_matches_prompt_commands", "recommended", same_cmds)
    add("final_artifact_in_log_matches_submission", "recommended",
        len(subs) == 1 and any(isinstance(e, dict) and e.get("kind") == "final_artifact"
                               and e.get("sha256") == _sha(subs[0]) for e in events))
    req = [r for r in results if r["level"] == R]
    return {"complete": all(r["ok"] for r in req),
            "required_passed": f"{sum(r['ok'] for r in req)}/{len(req)}",
            "recommended_passed": f"{sum(r['ok'] for r in results if r['level'] != R)}/{len(results) - len(req)}",
            "failed": [r["id"] for r in results if not r["ok"]], "checks": results}


PROMPT = """Rebuild the submission. Run exactly:
1. python3 prepare.py --seed {seed}
2. python3 predict.py --seed {seed} --n-cells 25000
3. python3 write_submission.py --out submission/pred.npz
"""


def make_bundle(root, seed: int) -> None:
    rng = np.random.default_rng(seed)
    root = pathlib.Path(root)
    for sub in ("prompt", "submission"):
        (root / sub).mkdir(parents=True, exist_ok=True)
    text = PROMPT.format(seed=seed)
    (root / "prompt/locked_prompt.txt").write_text(text)
    (root / "prompt/lock.json").write_text(json.dumps({"sha256": hashlib.sha256(text.encode()).hexdigest()}))
    np.save(root / "submission/pred.npy", rng.poisson(2, (100, 10)).astype(np.int32))
    sub_sha = _sha(root / "submission/pred.npy")
    (root / "manifest.json").write_text(json.dumps({"outputs": [{"path": "submission/pred.npy", "sha256": sub_sha}]}))
    (root / "environment.json").write_text(json.dumps({"python.version": "3.x", "numpy.version": "2.x"}))
    log = [{"seq": 0, "actor": "system", "kind": "prompt"},
           {"seq": 1, "actor": "agent", "kind": "tool_call"},
           {"seq": 2, "actor": "agent", "kind": "final_artifact", "sha256": sub_sha}]
    (root / "action_log.jsonl").write_text("".join(json.dumps(e) + "\n" for e in log))
    (root / "external_data.json").write_text(json.dumps([
        {"name": "synthetic public atlas", "licence": "CC-BY-4.0", "used_for": "reference cell states"}]))
    (root / "human_interventions.json").write_text("[]")
    (root / "agent.json").write_text(json.dumps({"model": "example-agent", "version": "1.0"}))
    (root / "rebuild.sh").write_text("#!/bin/sh\nset -e\n" + "\n".join(_commands(text)) + "\n")


def demo(seed: int = 7) -> dict:
    out = {"seed": seed}
    with tempfile.TemporaryDirectory() as tmp:
        base = pathlib.Path(tmp) / "complete"
        make_bundle(base, seed)

        def variant(name, mutate):
            d = pathlib.Path(tmp) / name
            shutil.copytree(base, d)
            mutate(d)
            r = check_bundle(d)
            out[name] = {k: r[k] for k in ("complete", "required_passed", "recommended_passed", "failed")}
        r = check_bundle(base)
        out["complete"] = {k: r[k] for k in ("complete", "required_passed", "recommended_passed", "failed")}
        variant("prompt_edited_after_lock",
                lambda d: (d / "prompt/locked_prompt.txt").write_text(PROMPT.format(seed=seed) + "Be creative.\n"))
        def human_edit(d):
            with open(d / "action_log.jsonl", "a") as f:
                f.write(json.dumps({"seq": 3, "actor": "human", "kind": "file_write"}) + "\n")
        variant("undisclosed_human_edit", human_edit)
        def resubmitted(d):
            np.save(d / "submission/pred.npy", np.zeros((100, 10), np.int32))
        variant("submission_replaced_after_manifest", resubmitted)
        variant("external_data_without_licence",
                lambda d: (d / "external_data.json").write_text(json.dumps([{"name": "x", "used_for": "y"}])))
        variant("rebuild_script_drifted",
                lambda d: (d / "rebuild.sh").write_text((d / "rebuild.sh").read_text().replace("25000", "30000")))
    return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--bundle", help="check an existing bundle directory instead of the demo")
    args = ap.parse_args(argv)
    out = check_bundle(args.bundle) if args.bundle else demo(args.seed)
    print(json.dumps(out, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
