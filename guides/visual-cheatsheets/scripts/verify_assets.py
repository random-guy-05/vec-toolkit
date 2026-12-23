from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = 12
files = list((ROOT / "assets/svg").glob("*.svg"))
assert len(files) == EXPECTED, len(files)
page = (ROOT / "index.html").read_text(encoding="utf-8")
for path in files:
    assert path.stat().st_size > 500, path
    assert ElementTree.parse(path).getroot().tag == "{http://www.w3.org/2000/svg}svg", path
    assert f'src="assets/svg/{path.name}"' in page, path

assert (ROOT / "VEC_VISUAL_CHEATSHEET_PACK.pdf").stat().st_size > 10000
for required in ["LICENSE", "docs/SOURCES.md", "docs/ALT_TEXT.md", "index.html"]:
    assert (ROOT / required).is_file(), required
print(f"PASS: {EXPECTED} SVG figures + combined PDF")
