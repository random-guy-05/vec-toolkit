"""Run every toolkit item's CLI (seed 7) and its unit tests. Exit code 1 if any fails.

Usage: python3 future-edition/run_all.py [area ...]
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main(areas):
    dirs = sorted(p.parent for p in ROOT.glob('*/[0-9][0-9][0-9]-*/tool.py')
                  if not areas or p.parent.parent.name in areas)
    failed = []
    for d in dirs:
        cli = subprocess.run([sys.executable, str(d / 'tool.py'), '--seed', '7'], capture_output=True, text=True)
        tst = subprocess.run([sys.executable, '-m', 'unittest', 'discover', '-s', str(d), '-p', 'test_*.py'],
                             capture_output=True, text=True)
        ok = cli.returncode == 0 and tst.returncode == 0
        print(('ok   ' if ok else 'FAIL ') + d.relative_to(ROOT).as_posix(), flush=True)
        if not ok:
            failed.append(d.relative_to(ROOT).as_posix())
    print(f'\n{len(dirs) - len(failed)}/{len(dirs)} items pass')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
