"""Run the NumPy examples and maintain their seed-7 reference outputs."""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
EXAMPLE_ENV = {"OPENBLAS_NUM_THREADS": "1", **os.environ}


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


def update_outputs(root):
    items = [Path(arg).resolve() for arg in sys.argv[1:]] or discover(root)
    path = root / "seed7.json"
    outputs = parse_output(path.read_text(encoding="utf-8")) if sys.argv[1:] and path.exists() else {}
    for item in items:
        if item.parent.parent != root:
            raise ValueError(f"Unexpected example directory: {item}")
        outputs[item.name] = parse_output(run(item))
    path.write_text(json.dumps(outputs, indent=2, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def discover(root, areas=()):
    items = sorted(p.parent for p in root.glob("*/[0-9][0-9][0-9]-*/tool.py"))
    if not items:
        raise ValueError("No tools found")
    unknown = set(areas) - {item.parent.name for item in items}
    if unknown:
        raise ValueError("Unknown areas: " + ", ".join(sorted(unknown)))
    return [item for item in items if not areas or item.parent.name in areas]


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


def run_all(root, item_directories=None, argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("areas", nargs="*")
    parser.add_argument(
        "--check-reference",
        action="store_true",
        help="also compare the saved seed 7 JSON",
    )
    args = parser.parse_args(argv)
    try:
        dirs = item_directories(args.areas) if item_directories else discover(root, args.areas)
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
