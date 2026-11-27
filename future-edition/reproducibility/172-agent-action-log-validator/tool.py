"""Agent action log: a small schema and a validator for agent-track audits.

If an agent produced the submission, the action log is the evidence of what
it did. A log is only useful to an auditor if it is complete and internally
consistent. This item defines a minimal event schema (prompt, plan,
tool_call, tool_result, file_read, file_write, note, final_artifact) and a
validator that checks: required fields and types per event kind; contiguous
sequence numbers; non-decreasing timestamps; every tool call answered by
exactly one later result; file reads consistent with earlier writes; the
first event is the prompt and its hash matches the locked prompt; the
declared final artefact hash equals the last write to that path; and any
human-authored file write (an intervention that must be disclosed).
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json

import numpy as np

KINDS = {
    "prompt": {"sha256": str},
    "plan": {"text": str},
    "tool_call": {"call_id": str, "tool": str},
    "tool_result": {"call_id": str, "status": str},
    "file_read": {"path": str, "sha256": str},
    "file_write": {"path": str, "sha256": str},
    "note": {"text": str},
    "final_artifact": {"path": str, "sha256": str},
}
COMMON = {"seq": int, "t": (int, float), "actor": str, "kind": str}
ACTORS = {"agent", "human", "system"}


def validate(events: list[dict], locked_prompt_sha256: str | None = None,
             declared_inputs: dict | None = None) -> dict:
    """declared_inputs: {path: sha256} of files provided before the run."""
    errs, warns = [], []
    def E(i, code, msg=""): errs.append({"seq": i, "code": code, "detail": msg})
    def W(i, code, msg=""): warns.append({"seq": i, "code": code, "detail": msg})

    written = dict()                     # path -> last sha written in run
    known = dict(declared_inputs or {})  # path -> sha allowed for reads
    open_calls, last_t, final = {}, None, None
    for idx, ev in enumerate(events):
        s = ev.get("seq", idx)
        for f, ty in COMMON.items():
            if not isinstance(ev.get(f), ty) or isinstance(ev.get(f), bool):
                E(s, "bad_field", f); break
        kind = ev.get("kind")
        if kind not in KINDS:
            E(s, "unknown_kind", str(kind)); continue
        for f, ty in KINDS[kind].items():
            if not isinstance(ev.get(f), ty):
                E(s, "bad_field", f"{kind}.{f}")
        if ev.get("actor") not in ACTORS:
            E(s, "unknown_actor", str(ev.get("actor")))
        if ev.get("seq") != idx:
            E(s, "seq_not_contiguous", f"position {idx}")
        t = ev.get("t")
        if isinstance(t, (int, float)) and last_t is not None and t < last_t:
            E(s, "time_goes_backwards", f"{t} < {last_t}")
        if isinstance(t, (int, float)):
            last_t = t
        if idx == 0 and kind != "prompt":
            E(s, "first_event_not_prompt")
        if kind == "prompt" and locked_prompt_sha256 and ev.get("sha256") != locked_prompt_sha256:
            E(s, "prompt_not_locked_version")
        if kind == "tool_call":
            if ev["call_id"] in open_calls:
                E(s, "duplicate_call_id", ev["call_id"])
            open_calls[ev["call_id"]] = s
        if kind == "tool_result":
            if ev["call_id"] not in open_calls:
                E(s, "result_without_call", ev["call_id"])
            else:
                del open_calls[ev["call_id"]]
        if kind == "file_write":
            written[ev["path"]] = ev["sha256"]; known[ev["path"]] = ev["sha256"]
            if ev.get("actor") == "human":
                W(s, "human_file_write", ev["path"])
        if kind == "file_read":
            if ev["path"] not in known:
                E(s, "read_of_undeclared_file", ev["path"])
            elif known[ev["path"]] != ev["sha256"]:
                E(s, "read_hash_differs_from_last_write", ev["path"])
        if kind == "final_artifact":
            final = ev
            if written.get(ev["path"]) != ev["sha256"]:
                E(s, "final_hash_not_last_write", ev["path"])
    for cid, s in open_calls.items():
        E(s, "call_without_result", cid)
    if final is None:
        E(None, "no_final_artifact")
    return {"ok": not errs, "errors": errs, "disclosures_required": warns, "n_events": len(events)}


def _h(x: str) -> str:
    return hashlib.sha256(x.encode()).hexdigest()


def synthetic_log(seed: int) -> tuple[list[dict], str, dict]:
    rng = np.random.default_rng(seed)
    prompt_sha = _h("locked prompt text v1")
    inputs = {"data/train_counts.npy": _h(f"train{seed}"), "data/external_ref.npy": _h(f"ext{seed}")}
    ev, t = [], 0.0
    def add(kind, actor="agent", **kw):
        nonlocal t
        t += float(rng.uniform(0.2, 5.0))
        ev.append({"seq": len(ev), "t": round(t, 3), "actor": actor, "kind": kind, **kw})
    add("prompt", "system", sha256=prompt_sha)
    add("plan", text="normalise, fit, predict, write submission")
    for p, hsh in inputs.items():
        add("file_read", path=p, sha256=hsh)
    n_iter = int(rng.integers(2, 5))
    for i in range(n_iter):
        cid = f"c{i}"
        add("tool_call", call_id=cid, tool="python", args=f"fit.py --alpha {0.1 * (i + 1):.1f}")
        h = _h(f"model{seed}-{i}")
        add("file_write", path="work/model.npy", sha256=h)
        add("tool_result", call_id=cid, status="ok")
        add("file_read", path="work/model.npy", sha256=h)
    sub = _h(f"submission{seed}")
    add("tool_call", call_id="cw", tool="python", args="write_submission.py")
    add("file_write", path="out/submission.npz", sha256=sub)
    add("tool_result", call_id="cw", status="ok")
    add("final_artifact", path="out/submission.npz", sha256=sub)
    return ev, prompt_sha, inputs


def mutations(ev: list[dict], seed: int) -> dict:
    rng = np.random.default_rng(seed + 1)
    out = {}
    m = copy.deepcopy(ev)
    i = next(k for k, e in enumerate(m) if e["kind"] == "tool_result")
    del m[i]
    for k, e in enumerate(m): e["seq"] = k
    out["dropped_tool_result"] = m
    m = copy.deepcopy(ev)
    i = next(k for k, e in enumerate(m) if e["kind"] == "file_write" and e["path"].startswith("out/"))
    m.insert(i + 1, {"seq": 0, "t": m[i]["t"], "actor": "human", "kind": "file_write",
                     "path": "out/submission.npz", "sha256": _h("hand edited")})
    m[-1]["sha256"] = _h("hand edited")
    for k, e in enumerate(m): e["seq"] = k
    out["human_edit_then_final"] = m
    m = copy.deepcopy(ev)
    reads = [k for k, e in enumerate(m) if e["kind"] == "file_read" and e["path"].startswith("work/")]
    m[int(rng.choice(reads))]["sha256"] = _h("something else")
    out["read_hash_mismatch"] = m
    m = copy.deepcopy(ev)
    m[5]["t"] = m[4]["t"] - 1.0
    out["clock_backwards"] = m
    m = copy.deepcopy(ev)
    m.insert(3, {"seq": 0, "t": m[2]["t"], "actor": "agent", "kind": "file_read",
                 "path": "data/heldout_stage.npy", "sha256": _h("heldout")})
    for k, e in enumerate(m): e["seq"] = k
    out["undeclared_input_read"] = m
    m = copy.deepcopy(ev)
    m[0]["sha256"] = _h("locked prompt text v2 (edited)")
    out["edited_prompt"] = m
    return out


def demo(seed: int = 7) -> dict:
    ev, psha, inputs = synthetic_log(seed)
    res = {"seed": seed, "n_events": len(ev)}
    for name, m in {"clean": ev, **mutations(ev, seed)}.items():
        v = validate(m, psha, inputs)
        res[name] = {"ok": v["ok"], "errors": sorted({e["code"] for e in v["errors"]}),
                     "disclosures": sorted({w["code"] for w in v["disclosures_required"]})}
    return res


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
