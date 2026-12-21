"""Generate the lesson pages, index and checksums."""

import hashlib
import json
from pathlib import Path

from experiments import experiment

ROOT = Path(__file__).resolve().parents[1]


def build():
    source = json.loads((ROOT / "lessons/source.json").read_text())
    translations = {
        p.stem: json.loads(p.read_text())
        for p in (ROOT / "translations").glob("*.json")
    }
    for tr in translations.values():
        if tr.get("compact_topics"):
            tr["topics"] = [
                dict(
                    id=i + 1,
                    title=v[0],
                    concept=v[1],
                    question=v[2],
                    answer=v[3],
                    limit=tr["scope"],
                    variation=v[4],
                )
                for i, v in enumerate(tr.pop("compact_topics"))
            ]
    translations["en"] = {
        "name": "English",
        "heading": "Worked reliability exercise",
        "intro": "This is a small, synthetic experiment for participants who build single-cell or spatial predictions. It explains a modeling or evaluation failure without reading challenge data. It is an independent teaching resource, not an official scorer or a prediction of a leaderboard score.",
        "run": "Run the exercise",
        "workflow": "Use a fresh environment. Clone the repository, install the stated dependency, and run this lesson from `guides/reliability-lab/`. Read the output before changing anything. The JSON keys are literal code identifiers shared across language editions.",
        "exercise": "Your exercise",
        "answer": "Interpret the result",
        "limit": "Limits",
        "variation": "Try another case",
        "result": "Reference output: seed 7",
        "translation": "English is the canonical factual source. Other language editions share this executable experiment. They are machine-assisted and have not been certified by native speakers. Corrections are welcome.",
        "topics": source,
    }
    results = {
        lesson["id"]: json.dumps(
            experiment(lesson["id"], 7), ensure_ascii=False, indent=2
        )
        for lesson in source
    }
    records = []
    for lang, tr in sorted(translations.items()):
        assert len(tr["topics"]) == 20, lang
        topics = {x["id"]: x for x in tr["topics"]}
        for canonical in source:
            topic = topics[canonical["id"]]
            assert all(
                topic.get(k)
                for k in [
                    "title",
                    "concept",
                    "question",
                    "answer",
                    "limit",
                    "variation",
                ]
            ), (lang, canonical["id"])
            directory = ROOT / "resources" / lang
            directory.mkdir(exist_ok=True, parents=True)
            path = directory / (f"{canonical['id']:02d}-" + canonical["slug"] + ".md")
            result = results[canonical["id"]]
            cmd = (
                f"python3 tools/experiments.py --lesson {canonical['id']:02d} --seed 7"
            )
            text = f"""# {topic["title"]}

**{tr["name"]} · Reliability Lab {canonical["id"]:02d} · {tr["heading"]}**

{topic["concept"]}

## {tr["run"]}

[Setup and editions](../../README.md)

```sh
{cmd}
```

## {tr["exercise"]}

{topic["question"]}

## {tr["result"]}

```json
{result}
```

## {tr["answer"]}

{topic["answer"]}

## {tr["variation"]}

{topic["variation"]}

## {tr["limit"]}

{topic["limit"]}

{tr["translation"]}

[Source code](../../tools/experiments.py) · [Canonical English](../en/{canonical["id"]:02d}-{canonical["slug"]}.md) · [Sources and scope](../../SOURCES.md)
"""
            path.write_text(text, encoding="utf-8")
            relative = str(path.relative_to(ROOT))
            url = (
                "https://github.com/random-guy-05/vec-toolkit/blob/main/guides/reliability-lab/"
                + relative
            )
            records.append(
                dict(
                    id=f"{canonical['id']:02d}-{lang}",
                    topic=canonical["id"],
                    language=lang,
                    language_name=tr["name"],
                    title=topic["title"],
                    path=relative,
                    url=url,
                    command=cmd,
                    sha256=hashlib.sha256(text.encode()).hexdigest(),
                    status="local-tested",
                    kind="teach" if lang == "en" else "expand",
                    shared_code=True,
                    native_speaker_review=False if lang != "en" else None,
                    application_title=f"Reliability Lab {canonical['id']:02d} — {canonical['title']} ({tr['name']})",
                    application_description=f"{canonical['concept']} Synthetic data. All editions use the same code. Translations are machine-assisted and have not had native-speaker review.",
                    application_run=f"From guides/reliability-lab with Python 3.10+ and requirements.txt installed, run {cmd}. Compare the output with the lesson JSON.",
                )
            )
    (ROOT / "catalog.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2) + "\n"
    )
    lines = [
        "# VEC Reliability Lab",
        "",
        f"20 experiments in {len(translations)} languages. Each lesson uses synthetic data and shows the expected output for seed 7. All editions share the same code.",
        "",
        "Independent community project. No official affiliation or endorsement.",
        "",
        "## Setup",
        "",
        "Use Python 3.10 or later. Run these commands once, then run each lesson from `guides/reliability-lab`.",
        "",
        "```sh",
        "git clone https://github.com/random-guy-05/vec-toolkit.git",
        "cd vec-toolkit/guides/reliability-lab",
        "python3 -m venv .venv",
        r"# Windows: .venv\Scripts\activate",
        ". .venv/bin/activate",
        "python3 -m pip install -r requirements.txt",
        "python3 tools/experiments.py --lesson 01 --seed 7",
        "```",
        "",
        "## Editions",
        "",
    ]
    for lang, tr in sorted(translations.items()):
        lines += ["### " + tr["name"], "", tr["intro"], "", tr["workflow"], ""]
        lines += [
            f"- [{r['topic']:02d}. {r['title']}]({r['path']})"
            for r in records
            if r["language"] == lang
        ]
        lines += [""]
    lines += [
        "## Translation status",
        "",
        "Translations are machine-assisted first editions. Their scientific examples are tested, but that does not establish linguistic correctness. No native-speaker review is claimed. Corrections are welcome through issues or pull requests. English is the canonical factual source; literal commands, JSON identifiers and mathematical values stay unchanged.",
        "",
        "## Reproduce and inspect",
        "",
        "```sh",
        "python3 tools/experiments.py --all --out examples/your_results.json",
        "python3 -m unittest discover -s tests -v",
        "```",
        "",
        "The catalog records the topic, edition, shared-code relationship and content digest for every resource. Seed 7 outputs are saved in `examples/expected_seed7.json`. Numeric random results may differ across NumPy releases; mathematical assertions are the primary checks. See `SOURCES.md` for related work, scope, and primary documentation. MIT licensed.",
        "",
    ]
    (ROOT / "README.md").write_text("\n".join(lines))
    print(f"Built {len(records)} resources across {len(translations)} languages.")


if __name__ == "__main__":
    build()
