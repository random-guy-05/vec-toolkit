"""Run every toolkit item's CLI (seed 7) and its unit tests.

Usage: python3 methods-kit/run_all.py [area ...] [--check-reference]
"""
import argparse
import re
import subprocess
import sys

from build_index import ROOT, item_directories
from fill_outputs import EXAMPLE_ENV, parse_output, read_reference, run


def check(directory, check_reference):
    output = parse_output(run(directory))
    if check_reference and output != read_reference(directory):
        raise ValueError('seed 7 output differs from the README')
    tests = subprocess.run(
        [sys.executable, '-m', 'unittest', 'discover', '-s', str(directory), '-p', 'test_*.py'],
        capture_output=True, text=True, timeout=60, cwd=ROOT.parent, env=EXAMPLE_ENV,
    )
    if tests.returncode or not re.search(r'^Ran [1-9]\d* tests? in ', tests.stderr, re.MULTILINE):
        raise RuntimeError(f'Tests failed or found no test cases\n{tests.stdout}{tests.stderr}')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('areas', nargs='*')
    parser.add_argument('--check-reference', action='store_true', help='also compare the saved seed 7 JSON')
    args = parser.parse_args(argv)
    try:
        dirs = item_directories(args.areas)
    except ValueError as error:
        parser.error(str(error))

    failed = []
    for d in dirs:
        label = d.relative_to(ROOT).as_posix()
        try:
            check(d, args.check_reference)
        except (RuntimeError, ValueError, subprocess.TimeoutExpired) as error:
            failed.append(label)
            print(f'FAIL {label}\n{error}', flush=True)
        else:
            print(f'ok   {label}', flush=True)
    print(f'\n{len(dirs) - len(failed)}/{len(dirs)} items pass')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
