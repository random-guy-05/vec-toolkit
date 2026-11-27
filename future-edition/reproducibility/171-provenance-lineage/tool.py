"""Provenance lineage: link pipeline steps by file hashes and prove what a submission depends on.

Each step records the SHA-256 of the files it read and wrote. Linking steps
by hash (not by file name, which can be reused) gives a directed acyclic
graph from raw inputs to the submission. The tool answers three audit
questions: (1) what is the full lineage of the submission file? (2) does
that lineage contain any forbidden artefact (for example a held-out
validation file used for tuning)? and, if so, through which chain of steps?
(3) if a raw input changes, which steps and outputs must be rebuilt? It also
flags cycles, orphan inputs (not produced by any step and not declared raw)
and artefacts written by two different steps.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import tempfile
from collections import defaultdict, deque

import numpy as np


def sha(path) -> str:
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def build_graph(steps: list[dict]) -> dict:
    """steps: [{"name", "inputs": [sha...], "outputs": [sha...]}]."""
    producer, problems = {}, []
    for s in steps:
        for o in s["outputs"]:
            if o in producer and producer[o] != s["name"]:
                problems.append({"problem": "multiple_producers", "artefact": o[:12],
                                 "steps": sorted([producer[o], s["name"]])})
            producer.setdefault(o, s["name"])
    parents = defaultdict(set)   # step -> upstream steps
    for s in steps:
        for i in s["inputs"]:
            if i in producer:
                parents[s["name"]].add(producer[i])
    return {"producer": producer, "parents": dict(parents), "problems": problems,
            "steps": {s["name"]: s for s in steps}}


def topo_order(g: dict) -> tuple[list[str], list[str]]:
    """Kahn's algorithm. Returns (order, steps that cannot be ordered: on a cycle
    or downstream of one)."""
    names = sorted(g["steps"])
    indeg = {n: len(g["parents"].get(n, ())) for n in names}
    children = defaultdict(set)
    for c, ps in g["parents"].items():
        for p in ps:
            children[p].add(c)
    q = deque(sorted(n for n in names if indeg[n] == 0))
    order = []
    while q:
        n = q.popleft(); order.append(n)
        for c in sorted(children[n]):
            indeg[c] -= 1
            if indeg[c] == 0:
                q.append(c)
    return order, sorted(n for n in names if n not in order)


def steps_on_cycles(g: dict) -> list[str]:
    """Steps that can reach themselves through the graph."""
    children = defaultdict(set)
    for c, ps in g["parents"].items():
        for p in ps:
            children[p].add(c)
    out = []
    for n in sorted(g["steps"]):
        seen, stack = set(), list(children[n])
        while stack:
            m = stack.pop()
            if m == n:
                out.append(n); break
            if m not in seen:
                seen.add(m); stack.extend(children[m])
    return out


def lineage(g: dict, artefact: str) -> dict:
    """All steps and artefacts upstream of an artefact (inclusive)."""
    steps, arts = set(), {artefact}
    stack = [artefact]
    while stack:
        a = stack.pop()
        s = g["producer"].get(a)
        if s and s not in steps:
            steps.add(s)
            for i in g["steps"][s]["inputs"]:
                if i not in arts:
                    arts.add(i); stack.append(i)
    return {"steps": steps, "artefacts": arts}


def dependency_path(g: dict, target: str, source: str) -> list[str] | None:
    """Artefact chain [source, ..., target] (shortest), or None. The step that
    turns chain[i] into chain[i+1] is g["producer"][chain[i+1]]."""
    prev, q, seen = {}, deque([target]), {target}
    while q:
        a = q.popleft()
        if a == source:
            path, cur = [], a
            while cur != target:
                path.append(cur); cur = prev[cur]
            return path + [target]
        s = g["producer"].get(a)
        if not s:
            continue
        for i in g["steps"][s]["inputs"]:
            if i not in seen:
                seen.add(i); prev[i] = a; q.append(i)
    return None


def describe_path(g: dict, chain: list[str], name_of: dict) -> list[str]:
    """Human-readable 'a -[step]-> b' hops."""
    return [f"{name_of.get(a, a[:12])} -[{g['producer'][b]}]-> {name_of.get(b, b[:12])}"
            for a, b in zip(chain, chain[1:])]


def impacted(g: dict, artefact: str) -> dict:
    """Steps and outputs downstream of a changed artefact."""
    steps, arts, frontier = set(), set(), [artefact]
    while frontier:
        a = frontier.pop()
        for name, s in g["steps"].items():
            if a in s["inputs"] and name not in steps:
                steps.add(name)
                for o in s["outputs"]:
                    arts.add(o); frontier.append(o)
    return {"steps": steps, "artefacts": arts}


def audit(g: dict, raw: set, forbidden: dict, final: str) -> dict:
    order, cyc = topo_order(g)
    produced = set(g["producer"])
    orphans = sorted({i for s in g["steps"].values() for i in s["inputs"]} - produced - set(raw))
    lin = lineage(g, final)
    hits = {name: dependency_path(g, final, h) for name, h in forbidden.items() if h in lin["artefacts"]}
    return {"topological_order": order, "unorderable_steps": cyc, "steps_on_cycles": steps_on_cycles(g),
            "orphan_inputs": orphans,
            "problems": g["problems"], "lineage_steps": sorted(lin["steps"]),
            "forbidden_in_lineage": sorted(hits), "forbidden_paths": hits}


def demo(seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp)
        files = {}
        def save(name, arr):
            np.save(d / name, arr); files[name] = sha(d / f"{name}.npy"); return files[name]
        save("train_counts", rng.poisson(2, (200, 15)))
        save("external_ref", rng.poisson(3, (100, 15)))
        save("heldout_probe", rng.poisson(2, (50, 15)))
        save("norm", np.zeros(3) + 1)
        save("model", np.zeros(3) + 2)
        save("tuned_alpha", np.array([0.37]))
        save("pred", np.zeros(3) + 3)
        save("submission", np.zeros(3) + 4)
        save("qc_plot_data", np.zeros(3) + 5)
        save("feedback", np.zeros(3) + 6)
    S = files
    def step(name, ins, outs):
        return {"name": name, "inputs": [S[i] for i in ins], "outputs": [S[o] for o in outs]}
    steps = [
        step("normalise", ["train_counts", "external_ref"], ["norm"]),
        step("fit", ["norm"], ["model"]),
        step("tune_alpha", ["model", "heldout_probe"], ["tuned_alpha"]),   # the leak
        step("predict", ["model", "tuned_alpha"], ["pred"]),
        step("write_submission", ["pred"], ["submission"]),
        step("qc", ["pred", "heldout_probe"], ["qc_plot_data"]),          # allowed: not upstream of submission
    ]
    raw = {S["train_counts"], S["external_ref"], S["heldout_probe"]}
    name_of = {v: k for k, v in S.items()}
    g = build_graph(steps)
    a = audit(g, raw, {"heldout_probe": S["heldout_probe"]}, S["submission"])
    a["forbidden_paths"] = {k: describe_path(g, v, name_of) for k, v in a["forbidden_paths"].items()}

    clean_steps = [s if s["name"] != "predict" else step("predict", ["model"], ["pred"]) for s in steps
                   if s["name"] != "tune_alpha"]
    a_clean = audit(build_graph(clean_steps), raw, {"heldout_probe": S["heldout_probe"]}, S["submission"])
    imp = impacted(g, S["external_ref"])
    cyc_steps = [step("normalise", ["train_counts", "external_ref", "feedback"], ["norm"])] + steps[1:] + \
        [step("bad_feedback", ["submission"], ["feedback"])]
    a_cyc = audit(build_graph(cyc_steps), raw, {}, S["submission"])
    a_orph = audit(g, raw - {S["heldout_probe"]}, {}, S["submission"])
    a_dup = audit(build_graph(steps + [step("fit_v2", ["norm"], ["model"])]), raw, {}, S["submission"])
    return {
        "seed": seed,
        "leaky_pipeline": {k: a[k] for k in ("topological_order", "lineage_steps", "forbidden_in_lineage", "forbidden_paths")},
        "clean_pipeline": {"forbidden_in_lineage": a_clean["forbidden_in_lineage"], "lineage_steps": a_clean["lineage_steps"]},
        "rebuild_if_external_ref_changes": sorted(imp["steps"]),
        "with_feedback_loop": {"steps_on_cycles": a_cyc["steps_on_cycles"],
                               "unorderable_steps": a_cyc["unorderable_steps"]},
        "heldout_not_declared_raw": {"orphan_inputs": [name_of[o] for o in a_orph["orphan_inputs"]]},
        "two_steps_write_model": {"problems": [(p["problem"], p["steps"]) for p in a_dup["problems"]]},
    }


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
