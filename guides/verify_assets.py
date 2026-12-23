from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent
GUIDES = {
    "failure-gallery": (9, "VEC_FAILURE_MODE_GALLERY.pdf"),
    "metric-cards": (9, "VEC_METRIC_CARDS.pdf"),
    "p3-survival-guide": (4, "VEC_P3_SURVIVAL_GUIDE.pdf"),
    "visual-cheatsheets": (12, "VEC_VISUAL_CHEATSHEET_PACK.pdf"),
}

assert (ROOT / "SOURCES.md").is_file()
for name, (count, pdf) in GUIDES.items():
    guide = ROOT / name
    page = (guide / "index.html").read_text(encoding="utf-8")
    files = list((guide / "assets/svg").glob("*.svg"))
    assert len(files) == count, (name, len(files))
    for path in files:
        assert path.stat().st_size > 500, path
        assert ElementTree.parse(path).getroot().tag == "{http://www.w3.org/2000/svg}svg", path
        assert f'src="assets/svg/{path.name}"' in page, path
    assert (guide / pdf).stat().st_size > 10000 and f'href="{pdf}"' in page, name
    assert (guide / "LICENSE").is_file(), name
    assert (guide / "docs/ALT_TEXT.md").is_file(), name
    print(f"{name}: {count} figures and PDF verified")
