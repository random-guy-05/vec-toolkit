"""Held-out identifier scanner: find mentions of held-out stages, specimens and barcodes in code, logs and arrays.

Before an agent-track bundle is shared, check that no prompt, log, script,
file name or array of strings mentions an identifier the run was not
allowed to see: a held-out stage label, a validation specimen id, cell
barcodes from a held-out sample. Plain ``grep`` misses spelling variants
("E8.25", "e8_25", "E8-25", "E8p25") and matches false friends ("E8.250",
"E18.25"). This scanner expands each identifier into a boundary-aware
regular expression with separator and case variants, then scans text files
line by line, file and directory names, the member names of .npz/.zip
archives, string arrays inside .npy/.npz files (loaded with
allow_pickle=False) and, as a fallback, the raw bytes of other files.
"""
from __future__ import annotations

import argparse
import io
import json
import pathlib
import re
import tempfile
import zipfile

import numpy as np

TEXT_EXT = {".py", ".txt", ".md", ".json", ".jsonl", ".csv", ".tsv", ".sh", ".yaml", ".yml", ".log", ".toml"}
SEP = r"[._\-\s]?"


def variant_regex(identifier: str) -> re.Pattern:
    """E8.25 -> E8[._- ]?(?:p|[._- ])?25 style pattern, case-insensitive, with
    alphanumeric boundaries so E8.250 and E18.25 do not match."""
    tokens = re.findall(r"[A-Za-z]+|[0-9]+", identifier)
    parts = []
    for a, b in zip(tokens, tokens[1:]):
        parts.append(re.escape(a))
        # decimal point may be written as 'p' (E8p25) when it sits between two numbers
        parts.append(r"(?:[._\-\s]|p)?" if (a.isdigit() and b.isdigit()) else SEP)
    parts.append(re.escape(tokens[-1]))
    return re.compile(r"(?<![A-Za-z0-9])" + "".join(parts) + r"(?![A-Za-z0-9])", re.I)


def compile_rules(identifiers: dict) -> list[tuple[str, str, re.Pattern]]:
    """identifiers: {category: [ids]} -> list of (category, id, regex)."""
    return [(cat, i, variant_regex(i)) for cat, ids in identifiers.items() for i in ids]


def _scan_text(text: str, where: str, rules, findings):
    for ln_no, line in enumerate(text.splitlines(), start=1):
        for cat, ident, rx in rules:
            for m in rx.finditer(line):
                findings.append({"where": where, "line": ln_no, "category": cat, "identifier": ident,
                                 "matched": m.group(0)})


def _scan_array(a: np.ndarray, where: str, rules, findings):
    if a.dtype.kind in "US":
        flat = a.astype(str).ravel()
        for idx, s in enumerate(flat):
            for cat, ident, rx in rules:
                if rx.search(s):
                    findings.append({"where": where, "line": None, "index": idx, "category": cat,
                                     "identifier": ident, "matched": s})


def scan_tree(root, identifiers: dict) -> list[dict]:
    root = pathlib.Path(root)
    rules = compile_rules(identifiers)
    findings: list[dict] = []
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        _scan_text(p.name, f"name:{rel}", rules, findings)
        if not p.is_file():
            continue
        data = p.read_bytes()
        suf = p.suffix.lower()
        if suf in TEXT_EXT:
            _scan_text(data.decode("utf-8", errors="replace"), rel, rules, findings)
        elif suf == ".npy":
            try:
                _scan_array(np.load(io.BytesIO(data), allow_pickle=False), rel, rules, findings)
            except ValueError:
                findings.append({"where": rel, "line": None, "category": "unscannable",
                                 "identifier": "object array (pickle) not loaded", "matched": ""})
        elif suf in (".npz", ".zip"):
            with zipfile.ZipFile(io.BytesIO(data)) as zf:
                for member in zf.namelist():
                    _scan_text(member, f"member:{rel}/{member}", rules, findings)
            if suf == ".npz":
                try:
                    with np.load(io.BytesIO(data), allow_pickle=False) as z:
                        for k in z.files:
                            _scan_array(z[k], f"{rel}:{k}", rules, findings)
                except ValueError:
                    findings.append({"where": rel, "line": None, "category": "unscannable",
                                     "identifier": "object array (pickle) not loaded", "matched": ""})
        else:
            _scan_text(data.decode("latin-1"), f"bytes:{rel}", rules, findings)
    return findings


def summarise(findings: list[dict]) -> dict:
    by_cat, by_where = {}, {}
    for f in findings:
        by_cat[f["category"]] = by_cat.get(f["category"], 0) + 1
        by_where[f["where"]] = by_where.get(f["where"], 0) + 1
    return {"n_findings": len(findings), "by_category": dict(sorted(by_cat.items())),
            "by_location": dict(sorted(by_where.items()))}


def make_project(root: pathlib.Path, seed: int, ids: dict) -> list[str]:
    rng = np.random.default_rng(seed)
    stage, spec = ids["stage"][0], ids["specimen"][0]
    bc = ids["barcode"][int(rng.integers(len(ids["barcode"])))]
    (root / "code").mkdir(parents=True)
    (root / "logs").mkdir()
    (root / "code/fit.py").write_text("STAGES = ['E7.5', 'E8.0', 'E8.5']\nTARGET = 'e8_25'  # leak: held-out label\n")
    (root / "code/notes.md").write_text("Training stages: E7.5, E8.0, E8.5. Also E18.25 and E8.250 are fine.\n")
    (root / "logs/agent.jsonl").write_text(json.dumps({"msg": f"loaded slices from {spec.lower()}"}) + "\n" +
                                           json.dumps({"msg": "fit done"}) + "\n")
    (root / "logs/probe_E8p25.json").write_text("{}\n")
    names = np.array([f"CELL{i:05d}" for i in range(50)], dtype="<U32")
    names[int(rng.integers(50))] = bc
    np.savez(root / "submission.npz", X=rng.poisson(1, (50, 4)), obs_names=names)
    (root / "blob.bin").write_bytes(rng.integers(0, 256, 64, dtype=np.uint8).tobytes() + spec.encode() + b"\x00")
    return ["code/fit.py", "logs/agent.jsonl", "name:logs/probe_E8p25.json", "submission.npz:obs_names", "bytes:blob.bin"]


def demo(seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    barcodes = ["".join(rng.choice(list("ACGT"), 16)) + "-1" for _ in range(5)]
    ids = {"stage": ["E8.25"], "specimen": [f"SPC-{int(rng.integers(1000, 9999))}"], "barcode": barcodes}
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp) / "bundle"
        planted = make_project(root, seed, ids)
        f = scan_tree(root, ids)
    found_locations = sorted({x["where"] for x in f})
    controls = ["E8.5", "E18.25", "E8.250", "E8.2", "SPC-12345"]
    rules = compile_rules({"stage": ["E8.25"], "specimen": ids["specimen"]})
    return {
        "seed": seed,
        "planted_leaks": len(planted),
        "planted_found": sorted(set(planted) & set(found_locations)),
        "unexpected_locations": sorted(set(found_locations) - set(planted)),
        "summary": summarise(f),
        "matched_spellings": sorted({x["matched"] for x in f if x["category"] == "stage"}),
        "false_friend_controls_matched": [c for c in controls if any(rx.search(c) for _, _, rx in rules)],
    }


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
