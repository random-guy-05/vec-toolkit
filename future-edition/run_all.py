"""Run each selected tool with seed 7 and its unit tests."""
import argparse
from pathlib import Path
import re
import subprocess
import sys

from fill_outputs import ROOT, run


def check(item: Path):
    run(item)
    tests = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(item), "-p", "test_*.py"],
        cwd=ROOT.parent, capture_output=True, text=True, timeout=300,
    )
    if tests.returncode or not re.search(r"^Ran [1-9]\d* tests? in ", tests.stderr, re.M):
        raise RuntimeError(f"Tests failed or no tests ran\n{tests.stdout}{tests.stderr}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("areas", nargs="*")
    areas = set(parser.parse_args(argv).areas)
    items = sorted(p.parent for p in ROOT.glob("*/[0-9][0-9][0-9]-*/tool.py"))
    if not items:
        parser.error("No tools found")
    unknown = areas - {item.parent.name for item in items}
    if unknown:
        parser.error("Unknown areas: " + ", ".join(sorted(unknown)))
    selected = [item for item in items if not areas or item.parent.name in areas]
    failures = 0
    for item in selected:
        label = item.relative_to(ROOT)
        try:
            check(item)
        except (RuntimeError, subprocess.TimeoutExpired) as error:
            failures += 1
            print(f"FAIL {label}\n{error}", flush=True)
        else:
            print(f"ok   {label}", flush=True)
    print(f"\n{len(selected) - failures}/{len(selected)} items pass")
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
