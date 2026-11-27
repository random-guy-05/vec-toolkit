"""Replace the reference-output block in each toolkit README with the real seed-7 output.

A README marks the block with a line containing only `<!-- REFERENCE_OUTPUT -->`, or it already
has a "## Reference output (seed 7)" section whose indented block is regenerated.
Usage: python3 future-edition/fill_outputs.py [item_dir ...]   (default: every item)
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(item):
    out = subprocess.run([sys.executable, str(item / 'tool.py'), '--seed', '7'], capture_output=True, text=True,
                         timeout=300, cwd=ROOT.parent)
    if out.returncode:
        raise RuntimeError(f'{item}: CLI failed\n{out.stderr[-2000:]}')
    return out.stdout.rstrip('\n')


def fill(item):
    readme = item / 'README.md'
    if not readme.exists():
        return 'no-readme'
    text = readme.read_text(encoding='utf-8')
    block = '\n'.join('    ' + line for line in run(item).splitlines())
    if '<!-- REFERENCE_OUTPUT -->' in text:
        new = text.replace('<!-- REFERENCE_OUTPUT -->', block, 1)
    else:
        lines = text.split('\n')
        try:
            h = next(i for i, l in enumerate(lines) if l.strip() == '## Reference output (seed 7)')
        except StopIteration:
            return 'no-section'
        j = h + 1
        while j < len(lines) and (lines[j].startswith('    ') or not lines[j].strip()):
            j += 1
        new = '\n'.join(lines[:h + 1] + block.split('\n') + [''] + lines[j:])
    if new != text:
        readme.write_text(new, encoding='utf-8')
        return 'updated'
    return 'unchanged'


if __name__ == '__main__':
    items = [Path(p).resolve() for p in sys.argv[1:]] or sorted(p.parent for p in ROOT.glob('*/[0-9][0-9][0-9]-*/tool.py'))
    for it in items:
        print(fill(it), it.relative_to(ROOT))
