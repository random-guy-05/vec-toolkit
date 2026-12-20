"""Run package test suites independently, reporting every failure."""
import argparse
from pathlib import Path
import subprocess
import sys


def main():
    tools = Path(__file__).resolve().parent
    packages = sorted(p.parent.name for p in tools.glob("*/pyproject.toml"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packages", nargs="*", help="Tool directories (default: all)")
    selected = parser.parse_args().packages or packages
    unknown = set(selected).difference(packages)
    if unknown or not selected:
        parser.error("Choose from " + ", ".join(packages))
    failed = []
    for name in selected:
        print(f"\nTesting {name}", flush=True)
        result = subprocess.run([sys.executable, "-m", "pytest", "tests"], cwd=tools / name)
        if result.returncode:
            failed.append(name)
    print(f"{len(selected) - len(failed)}/{len(selected)} packages passed")
    if failed:
        print("Failed packages: " + ", ".join(failed))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
