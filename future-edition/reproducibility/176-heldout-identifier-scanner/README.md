# Toolkit 176 — Held-out identifier scanner: find stages, specimens and barcodes in code, logs and arrays

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Before a bundle is shared, check that nothing in it mentions an identifier the run was not allowed to see: a held-out stage label, a validation specimen id, cell barcodes from a held-out sample. `grep E8.25` misses `e8_25` and `E8p25` and also matches the unrelated `E8.250`.

## Why it matters for the next edition
Prompts, logs, scripts, file names and cell-name arrays all carry strings, and an agent will happily write the name of a file or stage it should not have used into any of them. A scanner that understands spelling variants and boundaries lets a team clean a bundle (or an organiser check one) without false alarms on neighbouring stages.

## What the tool does
`variant_regex(identifier)` splits an identifier into alphabetic and numeric tokens and joins them with an optional separator (`.`, `_`, `-` or whitespace). Between two numbers a `p` is also allowed (`E8p25`). Matching is case-insensitive and requires non-alphanumeric boundaries, so `E8.250`, `E18.25` and `XE8.25` do not match.

`scan_tree(root, identifiers)` takes `{category: [ids]}` and scans every path:
- the file or directory name (`name:` locations);
- text-like files line by line;
- member names inside `.npz` and `.zip` archives;
- string arrays inside `.npy` and `.npz` (loaded with `allow_pickle=False`; object arrays are reported as `unscannable`);
- the decoded raw bytes of all other files (`bytes:`).

Each finding gives location, line or array index, category, identifier and the matched text. `summarise` counts them by category and location.

The demo plants five leaks in a synthetic project (a variable in code, a log line, a file name, a barcode in a cell-name array, a specimen id in a binary blob) next to text that must not match.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/176-heldout-identifier-scanner/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "planted_leaks": 5,
      "planted_found": [
        "bytes:blob.bin",
        "code/fit.py",
        "logs/agent.jsonl",
        "name:logs/probe_E8p25.json",
        "submission.npz:obs_names"
      ],
      "unexpected_locations": [],
      "summary": {
        "n_findings": 5,
        "by_category": {
          "barcode": 1,
          "specimen": 2,
          "stage": 2
        },
        "by_location": {
          "bytes:blob.bin": 1,
          "code/fit.py": 1,
          "logs/agent.jsonl": 1,
          "name:logs/probe_E8p25.json": 1,
          "submission.npz:obs_names": 1
        }
      },
      "matched_spellings": [
        "E8p25",
        "e8_25"
      ],
      "false_friend_controls_matched": []
    }

## Reading the result
- All five planted leaks are found (`planted_found` lists five locations) and nothing else is flagged (`unexpected_locations: []`).
- Findings by category: 2 stage, 2 specimen (log line and binary blob) and 1 barcode. The stage hits use the spellings `e8_25` and `E8p25`; the text elsewhere (`E18.25`, `E8.250`, the training stages) is correctly left alone.
- `false_friend_controls_matched` is empty for `E8.5`, `E18.25`, `E8.250`, `E8.2` and `SPC-12345`.
- The identifiers here are synthetic. The scanner's own report contains the matched strings, so do not publish it for real held-out identifiers.

## Use it on your own predictions
    from tool import scan_tree, summarise
    findings = scan_tree("my_bundle", {"stage": ["E8.25"], "specimen": ["SPC-0042"], "barcode": barcode_list})
    summarise(findings)
Load identifier lists from files you keep out of the bundle. Review `unscannable` findings by hand.

## Limits
- It finds spellings it expects. An identifier split across lines, encoded (hex, base64, compressed), stored as numbers, or written in words is not found.
- `E8 25` with a space is accepted as a variant, which can produce false matches in prose (for example "E8 25 cells"); review findings.
- Float arrays and other numeric data are not scanned; only string arrays and names.
- Files inside a `.zip` are matched by member name only, not by content, and `.h5ad`/HDF5 files fall under the raw-byte fallback.
- Whole files are read into memory.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
