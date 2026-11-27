# Toolkit 092 — Parsing embryonic-stage labels written in many styles

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Stage labels appear as `E8.25`, `e8_25`, `E8p25`, `E 8,25`, `8.25dpc`, `E10.5_heart` and ranges like `E8.5-E9.0`. This item turns each into a number, a range and one canonical label, and rejects labels it cannot read safely (`E825`, `P0`, `adult`). It also shows why stage labels must never be sorted as strings.

## Why it matters for the next edition
Temporal tasks are keyed by stage, and extrapolation tasks ask for stages outside the training range. A label written differently in two files makes joins miss, and string-sorting `E10.5` before `E9.5` silently reverses the time order, so "the latest stage" becomes the wrong one. A parser that rejects ambiguous labels is safer than one that guesses.

## What the tool does
`parse_stage(label, *, day_range=(0.0, 21.0), grid=0.25)` returns `{"day", "lo", "hi", "kind", "label", "warnings"}` or raises `StageError`.
- Accepts an optional `E`, a decimal separator of `.`, `,`, `p` or `_` between digits, an optional `dpc`, and a trailing tag after `_` or a space (`_heart`, ` embryo`).
- Ranges (`E8.5-E9.0`, `e8.5 to 9`) return the lower bound, upper bound and midpoint as `day`.
- Rejects: three or more digits with no separator (`E825`), postnatal and adult labels, decreasing ranges, ranges wider than 3 days, days outside `day_range`, and anything unparseable.
- Warns when a value is off the 0.25-day grid.
- `canonical(day)` writes `E8.0`, `E8.25`, `E8.5`.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/092-stage-label-parse/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "days": [
        10.5,
        10.75,
        11.25,
        12.5,
        13.0,
        14.0
      ],
      "n_spellings": 42,
      "parsed_correctly": 42,
      "example_spellings": [
        "E 10,5",
        "E10p5",
        "E10.5 embryo",
        "10.5dpc",
        "e10_5",
        "E10.5_heart",
        "E10.5"
      ],
      "range_example": {
        "day": 8.75,
        "lo": 8.5,
        "hi": 9.0,
        "kind": "range",
        "label": "E8.5-E9.0",
        "warnings": []
      },
      "off_grid_example": [
        "8.3 is off the 0.25-day grid"
      ],
      "rejected": {
        "E825": "'E825' is ambiguous (missing decimal separator?)",
        "P0": "'P0' is not an embryonic-day label",
        "adult": "'adult' is not an embryonic-day label",
        "E9.5-E8.5": "'E9.5-E8.5': range must increase",
        "E8-25": "'E8-25': implausibly wide range (an id or date?)",
        "stage 3": "cannot parse 'stage 3'",
        "E30": "'E30': outside plausible embryonic days (0.0, 21.0)"
      },
      "string_sorted": [
        "E10.5",
        "E10.5",
        "E10.75",
        "E11.25",
        "E12.5",
        "E13.0",
        "E14.0",
        "E9.5"
      ],
      "numeric_sorted": [
        "E9.5",
        "E10.5",
        "E10.5",
        "E10.75",
        "E11.25",
        "E12.5",
        "E13.0",
        "E14.0"
      ]
    }

## Reading the result
- Six stages from 10.5 to 14.0 are written in seven spellings each, which gives 42 labels; `parsed_correctly` is 42.
- `E8.5-E9.0` parses as a range with midpoint 8.75.
- `E8.3` parses but warns that 8.3 is off the 0.25-day grid.
- Seven bad inputs are rejected with a reason each: `E825` (ambiguous), `P0` and `adult` (not embryonic), `E9.5-E8.5` (range must increase), `E8-25` (read as a 17-day range), `stage 3` (cannot parse) and `E30` (outside the day range).
- Sorting as strings places `E9.5` last, after `E14.0`; the numeric sort puts it first.

## Use it on your own predictions
    import anndata as ad
    from tool import parse_stage, StageError
    a = ad.read_h5ad("prediction.h5ad")
    days = [parse_stage(s)["day"] for s in a.obs["stage"].astype(str)]

Wrap in `try/except StageError` to collect the bad labels. Check the official rules page and the task description for the exact label format and stage grid the files should use; set `day_range` and `grid` to match.

## Limits
- Day-based labels only; Theiler stages, somite counts and "E8.5+4h" style offsets are not handled.
- The underscore is read as a decimal separator when it sits between digits (`e8_25`), and the tool warns about this. A label that uses `_` as a field separator can be misread.
- `E8-25` is rejected because it looks like a range; a real label of that style would need handling by hand.
- The 21-day cap and 3-day range limit are defaults, not biology.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
