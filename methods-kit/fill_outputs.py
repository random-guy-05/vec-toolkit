"""Replace the reference-output block in each toolkit README with the real seed-7 output.

A README marks the block with a line containing only `<!-- REFERENCE_OUTPUT -->`, or it already
has a "## Reference output (seed 7)" section whose indented block is regenerated.
Usage: python3 methods-kit/fill_outputs.py [item_dir ...]   (default: every item)
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REFERENCE_HEADING = '## Reference output (seed 7)'
REFERENCE_MARKER = '<!-- REFERENCE_OUTPUT -->'
# The toy matrices are small enough that OpenBLAS thread dispatch can dominate their runtime.
EXAMPLE_ENV = {'OPENBLAS_NUM_THREADS': '1', **os.environ}


def parse_output(text):
    def reject_nonfinite(value):
        raise ValueError(f'reference JSON contains {value}')

    result = json.loads(text, parse_constant=reject_nonfinite)
    if not isinstance(result, dict):
        raise ValueError('each example must print one JSON object')
    return result


def reference_end(lines):
    """Find the boundary after the indented seed output."""
    for i, line in enumerate(lines):
        if line.strip() and not line.startswith('    '):
            return i
    return len(lines)


def read_reference(item):
    text = (item / 'README.md').read_text(encoding='utf-8')
    _, separator, rest = text.partition(f'{REFERENCE_HEADING}\n')
    if not separator:
        raise ValueError(f'no reference heading in {item / "README.md"}')
    lines = rest.splitlines()
    return parse_output('\n'.join(line[4:] for line in lines[:reference_end(lines)] if line.strip()))


def run(item):
    out = subprocess.run([sys.executable, str(item / 'tool.py'), '--seed', '7'], capture_output=True, text=True,
                         timeout=60, cwd=ROOT.parent, env=EXAMPLE_ENV)
    if out.returncode:
        raise RuntimeError(f'{item}: CLI failed\n{out.stderr[-2000:]}')
    return out.stdout.rstrip('\n')


def fill(item):
    readme = item / 'README.md'
    if not readme.exists():
        return 'no-readme'
    text = readme.read_text(encoding='utf-8')
    heading = f'{REFERENCE_HEADING}\n'
    before, separator, rest = text.partition(heading)
    if not separator:
        return 'no-section'
    lines = rest.removeprefix(f'{REFERENCE_MARKER}\n').split('\n')
    if lines and not lines[0].strip() and lines[1:2] == [REFERENCE_MARKER]:
        lines = lines[2:]
    output = run(item)
    parse_output(output)
    block = ['    ' + line for line in output.splitlines()]
    new = before + heading + '\n'.join([''] + block + [''] + lines[reference_end(lines):])
    if new != text:
        readme.write_text(new, encoding='utf-8')
        return 'updated'
    return 'unchanged'


if __name__ == '__main__':
    items = [Path(p).resolve() for p in sys.argv[1:]] or sorted(p.parent for p in ROOT.glob('*/[0-9][0-9][0-9]-*/tool.py'))
    for it in items:
        print(fill(it), it.relative_to(ROOT))
