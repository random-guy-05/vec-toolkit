"""Run the NumPy examples and maintain their seed-7 reference outputs."""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
EXAMPLE_ENV = {"OPENBLAS_NUM_THREADS": "1", **os.environ}


def build_index(root, areas):
    path = root / "catalog.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    metadata = {row["id"]: row for row in rows}
    if len(metadata) != len(rows):
        raise ValueError("Duplicate catalog ID")

    catalog = []
    for directory in item_directories(root, areas):
        number = directory.name[:3]
        row = metadata.pop(number)
        area = directory.parent.name
        rel = directory.relative_to(REPO).as_posix()
        if row["kind"] not in ("build", "teach") or not all(row[k].strip() for k in ("title", "summary")):
            raise ValueError(f"Invalid catalog entry for {rel}")
        files = sorted(p for p in directory.iterdir() if p.suffix in (".py", ".md", ".json") and p.is_file())
        if area == "baselines":
            files.insert(0, directory.parent / "devsim.py")
        digest = hashlib.sha256()
        for file in files:
            digest.update(file.name.encode() + bytes(1) + file.read_bytes())
        entry = dict(id=number, area=area, title=row["title"], kind=row["kind"], summary=row["summary"], path=rel)
        if root.name == "future-edition":
            entry["url"] = f"https://github.com/random-guy-05/vec-toolkit/tree/main/{rel}"
        entry["run"] = f"python3 {rel}/tool.py --seed 7"
        entry["test"] = f"python3 -m unittest discover -s {rel} -p 'test_*.py'"
        entry["sha256"] = digest.hexdigest()
        catalog.append(entry)
    if metadata:
        raise ValueError(f"Unmatched catalog IDs: {sorted(metadata)}")
    path.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def item_directories(root, areas, selected=()):
    unknown = set(selected) - set(areas)
    if unknown:
        raise ValueError(f"Unknown areas: {sorted(unknown)}")
    for i, area in enumerate(areas):
        if selected and area not in selected:
            continue
        dirs = sorted(p for p in (root / area).glob("[0-9][0-9][0-9]-*") if p.is_dir())
        expected = [f"{n:03d}" for n in range(i * 20 + 1, i * 20 + 21)]
        if [p.name[:3] for p in dirs] != expected:
            raise ValueError(f"{area} needs one folder per ID from {expected[0]} to {expected[-1]}")
        for directory in dirs:
            for name in ("tool.py", "test_tool.py"):
                if not (directory / name).is_file():
                    raise ValueError(f"Missing {directory / name}")
            yield directory


def timeout(item):
    return 300 if item.is_relative_to(REPO / "future-edition") else 60


def parse_output(text):
    def reject_nonfinite(value):
        raise ValueError(f"reference JSON contains {value}")

    result = json.loads(text, parse_constant=reject_nonfinite)
    if not isinstance(result, dict):
        raise TypeError("each example must print one JSON object")
    return result


def run(item):
    out = subprocess.run(
        [sys.executable, str(item / "tool.py"), "--seed", "7"],
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout(item),
        cwd=REPO,
        env=EXAMPLE_ENV,
    )
    if out.returncode:
        raise RuntimeError(f"{item}: CLI failed\n{out.stderr[-2000:]}")
    return out.stdout.rstrip("\n")


def update_outputs(root, areas):
    items = [Path(arg).resolve() for arg in sys.argv[1:]] or item_directories(root, areas)
    path = root / "seed7.json"
    outputs = parse_output(path.read_text(encoding="utf-8")) if sys.argv[1:] and path.exists() else {}
    for item in items:
        if item.parent.parent != root:
            raise ValueError(f"Unexpected example directory: {item}")
        outputs[item.name] = parse_output(run(item))
    path.write_text(json.dumps(outputs, indent=2, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def check(directory, references):
    output = parse_output(run(directory))
    if references is not None and output != references[directory.name]:
        raise ValueError("seed 7 output differs from seed7.json")
    tests = subprocess.run(
        [
            sys.executable,
            "-m",
            "unittest",
            "discover",
            "-s",
            str(directory),
            "-p",
            "test_*.py",
        ],
        check=False,
        capture_output=True,
        text=True,
        timeout=timeout(directory),
        cwd=REPO,
        env=EXAMPLE_ENV,
    )
    if tests.returncode or not re.search(r"^Ran [1-9]\d* tests? in ", tests.stderr, re.MULTILINE):
        raise RuntimeError(f"Tests failed or found no test cases\n{tests.stdout}{tests.stderr}")


def run_all(root, areas, argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("areas", nargs="*")
    parser.add_argument(
        "--check-reference",
        action="store_true",
        help="also compare the saved seed 7 JSON",
    )
    args = parser.parse_args(argv)
    try:
        dirs = list(item_directories(root, areas, args.areas))
    except ValueError as error:
        parser.error(str(error))

    references = parse_output((root / "seed7.json").read_text(encoding="utf-8")) if args.check_reference else None
    failed = 0
    for d in dirs:
        label = d.relative_to(root).as_posix()
        try:
            check(d, references)
        except (KeyError, RuntimeError, TypeError, ValueError, subprocess.TimeoutExpired) as error:
            failed += 1
            print(f"FAIL {label}\n{error}", flush=True)
        else:
            print(f"ok   {label}", flush=True)
    print(f"\n{len(dirs) - failed}/{len(dirs)} items pass")
    return 1 if failed else 0
