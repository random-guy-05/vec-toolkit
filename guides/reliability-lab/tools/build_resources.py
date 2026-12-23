"""Build the English guide from the shared exercises."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://github.com/random-guy-05/vec-toolkit/blob/main/guides/reliability-lab/"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def build():
    source = read(ROOT / "lessons/source.json")
    results = read(ROOT / "examples/expected_seed7.json")
    directory = ROOT / "resources"
    directory.mkdir(exist_ok=True)
    path = directory / "en.md"
    sections = ["# Reliability Lab", "[Source code](../tools/experiments.py) · [Sources](../SOURCES.md)"]
    catalog = []
    for topic in source:
        number = topic["id"]
        title = topic["title"]
        cmd = f"python3 tools/experiments.py --lesson {number:02d} --seed 7"
        output = json.dumps(results[f"{number:02d}"], ensure_ascii=False, indent=2)
        anchor = f"lesson-{number:02d}"
        sections.extend([
            f'<a id="{anchor}"></a>\n\n## {number:02d} · {title}', topic["concept"],
            f"```sh\n{cmd}\n```", topic["question"], f"```json\n{output}\n```",
            topic["answer"], "### Try another case", topic["variation"], "### Limits", topic["limit"],
        ])
        catalog.append(dict(id=f"{number:02d}-en", topic=number, title=title, command=cmd,
                            language="en", path="resources/en.md", url=BASE + "resources/en.md#" + anchor))
    data = ("\n\n".join(sections) + "\n").encode()
    path.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    for entry in catalog:
        entry["sha256"] = digest
    (ROOT / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
