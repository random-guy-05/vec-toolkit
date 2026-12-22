"""Run the NumPy examples and maintain their seed-7 README outputs."""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
REFERENCE_HEADING = "## Reference output (seed 7)"
REFERENCE_MARKER = "<!-- REFERENCE_OUTPUT -->"
# The toy matrices are small enough that OpenBLAS thread dispatch can dominate their runtime.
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


def reference_end(lines):
    """Find the boundary after the indented seed output."""
    for i, line in enumerate(lines):
        if line.strip() and not line.startswith("    "):
            return i
    return len(lines)


def read_reference(item):
    text = (item / "README.md").read_text(encoding="utf-8")
    _, separator, rest = text.partition(f"{REFERENCE_HEADING}\n")
    if not separator:
        raise ValueError(f"no reference heading in {item / 'README.md'}")
    lines = rest.splitlines()
    return parse_output("\n".join(line[4:] for line in lines[: reference_end(lines)] if line.strip()))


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


def fill(item):
    readme = item / "README.md"
    if not readme.exists():
        return "no-readme"
    text = readme.read_text(encoding="utf-8")
    heading = f"{REFERENCE_HEADING}\n"
    before, separator, rest = text.partition(heading)
    if not separator:
        return "no-section"
    lines = rest.removeprefix(f"{REFERENCE_MARKER}\n").split("\n")
    if lines and not lines[0].strip() and lines[1:2] == [REFERENCE_MARKER]:
        lines = lines[2:]
    output = run(item)
    parse_output(output)
    block = ["    " + line for line in output.splitlines()]
    if rest.startswith("\n"):
        block.insert(0, "")
    new = before + heading + "\n".join(block + [""] + lines[reference_end(lines) :])
    if new != text:
        readme.write_text(new, encoding="utf-8")
        return "updated"
    return "unchanged"


def update_outputs(root):
    items = [Path(arg).resolve() for arg in sys.argv[1:]] or discover(root)
    for item in items:
        print(fill(item), item.relative_to(root))


def discover(root, areas=()):
    items = sorted(p.parent for p in root.glob("*/[0-9][0-9][0-9]-*/tool.py"))
    if not items:
        raise ValueError("No tools found")
    unknown = set(areas) - {item.parent.name for item in items}
    if unknown:
        raise ValueError("Unknown areas: " + ", ".join(sorted(unknown)))
    return [item for item in items if not areas or item.parent.name in areas]


def check(directory, check_reference):
    output = parse_output(run(directory))
    if check_reference and output != read_reference(directory):
        raise ValueError("seed 7 output differs from the README")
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

    failed = 0
    for d in dirs:
        label = d.relative_to(root).as_posix()
        try:
            check(d, args.check_reference)
        except (RuntimeError, TypeError, ValueError, subprocess.TimeoutExpired) as error:
            failed += 1
            print(f"FAIL {label}\n{error}", flush=True)
        else:
            print(f"ok   {label}", flush=True)
    print(f"\n{len(dirs) - failed}/{len(dirs)} items pass")
    return 1 if failed else 0
