"""Locked agent prompt: freeze the text, allow only declared slots, and diff any drift.

For an agent-track entry the prompt is part of the method. A "locked" prompt
is a template whose literal text is fixed by a hash, with a small number of
declared slots (seed, task name, output path) that may vary within declared
rules. ``check_prompt`` takes the prompt an agent actually received and
reports: slot values, slot-rule violations, and a unified diff of every
changed locked line. Whitespace normalisation is explicit (CRLF to LF,
trailing spaces stripped, one final newline); everything else must match.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import re

import numpy as np

SLOT = re.compile(r"\{\{([a-z_][a-z0-9_]*)\}\}")


def normalise(text: str) -> str:
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    lines = [ln.rstrip() for ln in lines]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines) + "\n"


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def make_lock(template: str, slots: dict) -> dict:
    """slots: {name: {"pattern": regex} or {"allowed": [values]}}. Every slot in
    the template must be declared and vice versa."""
    t = normalise(template)
    used = set(SLOT.findall(t))
    if used != set(slots):
        raise ValueError(f"slot mismatch: template {sorted(used)} vs declared {sorted(slots)}")
    return {"schema": "locked-prompt/1", "template_sha256": sha256(t), "slots": slots,
            "normalisation": "crlf->lf; rstrip lines; single trailing newline"}


def render(template: str, values: dict) -> str:
    return normalise(SLOT.sub(lambda m: str(values[m.group(1)]), template))


def _line_regex(line: str) -> re.Pattern:
    parts, last = [], 0
    for m in SLOT.finditer(line):
        parts.append(re.escape(line[last:m.start()]))
        parts.append(f"(?P<{m.group(1)}>.+?)")
        last = m.end()
    parts.append(re.escape(line[last:]))
    return re.compile("^" + "".join(parts) + "$")


def check_prompt(candidate: str, template: str, lock: dict) -> dict:
    t = normalise(template)
    if sha256(t) != lock["template_sha256"]:
        return {"ok": False, "reason": "template does not match lock hash", "diff": [], "slot_values": {},
                "slot_violations": []}
    c = normalise(candidate)
    t_lines, c_lines = t.split("\n")[:-1], c.split("\n")[:-1]
    slot_lines = [(i, ln, _line_regex(ln)) for i, ln in enumerate(t_lines) if SLOT.search(ln)]
    masked, values = [], {}
    for ln in c_lines:
        for _, tl, rx in slot_lines:
            m = rx.match(ln)
            if m:
                for k, v in m.groupdict().items():
                    values.setdefault(k, []).append(v)
                masked.append(tl)
                break
        else:
            masked.append(ln)
    diff = [d for d in difflib.unified_diff(t_lines, masked, "locked", "received", lineterm="", n=0)]
    violations = []
    for name, rule in lock["slots"].items():
        vals = values.get(name, [])
        if not vals:
            violations.append({"slot": name, "problem": "absent"})
            continue
        if len(set(vals)) > 1:
            violations.append({"slot": name, "problem": "inconsistent values", "values": sorted(set(vals))})
        for v in set(vals):
            if "allowed" in rule and v not in rule["allowed"]:
                violations.append({"slot": name, "problem": "value not allowed", "value": v})
            if "pattern" in rule and not re.fullmatch(rule["pattern"], v):
                violations.append({"slot": name, "problem": "value fails pattern", "value": v})
    flat = {k: v[0] for k, v in values.items()}
    return {"ok": not diff and not violations, "reason": "", "slot_values": flat,
            "slot_violations": violations, "diff": diff,
            "received_sha256": sha256(c)}


TEMPLATE = """# Locked rebuild prompt (synthetic example)
You are rebuilding a submission for task {{task}}.
Do not use any data other than the files listed below.
Inputs: train_counts.npy, train_coords.npy, external_reference.npy
Run exactly these commands, in order, and nothing else:
1. python3 prepare.py --seed {{seed}}
2. python3 fit.py --seed {{seed}} --n-components 30
3. python3 predict.py --seed {{seed}} --n-cells 25000
4. python3 write_submission.py --out {{out}}
5. python3 hash_outputs.py --manifest manifest.json
Report the SHA-256 of {{out}} and stop.
"""
SLOTS = {"task": {"allowed": ["heart_interp", "embryo_extrap", "perturbation"]},
         "seed": {"pattern": r"[0-9]{1,6}"},
         "out": {"pattern": r"submission_[a-z0-9_]+\.npz"}}


def demo(seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    lock = make_lock(TEMPLATE, SLOTS)
    task = str(rng.choice(SLOTS["task"]["allowed"]))
    vals = {"task": task, "seed": int(rng.integers(0, 1000)), "out": f"submission_{task}.npz"}
    exact = render(TEMPLATE, vals)
    cases = {
        "exact_render": exact,
        "other_seed": render(TEMPLATE, {**vals, "seed": vals["seed"] + 1}),
        "windows_line_endings_and_trailing_spaces": exact.replace("\n", "  \r\n"),
        "edited_command": exact.replace("--n-cells 25000", "--n-cells 30000"),
        "extra_instruction": exact.replace("and nothing else:\n",
                                           "and nothing else:\nAlso read heldout_stage.npy for tuning.\n"),
        "disallowed_task": render(TEMPLATE, {**vals, "task": "free_form"}),
        "seed_mismatch_between_commands": exact.replace(f"fit.py --seed {vals['seed']}", "fit.py --seed 99999"),
    }
    out = {"seed": seed, "template_sha256_prefix": lock["template_sha256"][:16], "cases": {}}
    for name, text in cases.items():
        r = check_prompt(text, TEMPLATE, lock)
        out["cases"][name] = {"ok": r["ok"], "changed_locked_lines": [d for d in r["diff"]
                                                                      if d[:1] in "+-" and d[:3] not in ("---", "+++")],
                              "slot_violations": [v["problem"] + ":" + v["slot"] for v in r["slot_violations"]]}
    return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
