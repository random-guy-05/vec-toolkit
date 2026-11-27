# Toolkit 071 — Diff two saved leaderboard snapshots

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A leaderboard is a moving target. If you save the public board as JSON now and then, a diff shows what changed between saves: new rows, rows that disappeared, rows rescored in place, rows renamed, new teams, and how best ranks moved. This item implements that diff on synthetic snapshots (invented teams).

## Why it matters for the next edition
Rescoring, removals and renames are normal events on a live board (a scoring fix, a disqualification review, a team editing a label), but they change the history that later analyses assume. A snapshot diff lets participants and organisers keep an audit trail of such changes without any access beyond the public page, and lets analyses state which snapshot they used.

## What the tool does
Rows are dictionaries with `team`, `track`, `model`, `scored_at` and a `metrics` dictionary. `diff(a, b)`:
- keys rows by `(team, track, model, scored_at)`; keys only in B are `added`, only in A are `removed`;
- matches an unmatched removed row to an unmatched added row on `(team, track, scored_at, metric tuple)`, and reports it as `renamed`;
- reports `rescored` rows (same key, changed metric values, with the deltas);
- reports `new_teams`, `gone_teams` and `rank_moves_up_positive` (change of every team's best-row rank, by the mean over metrics).
The CLI also accepts two JSON files: `tool.py --a a.json --b b.json`.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/071-snapshot-diff/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "rows_a": 36,
      "rows_b": 41,
      "diff": {
        "removed": [
          [
            "Juniper",
            "open",
            "juniper-m50",
            "2030-01-03T02:52:00Z"
          ]
        ],
        "renamed": [
          {
            "from": [
              "Elm",
              "open",
              "elm-m60",
              "2030-01-03T12:51:00Z"
            ],
            "to": [
              "Elm",
              "open",
              "elm-m60-renamed",
              "2030-01-03T12:51:00Z"
            ]
          }
        ],
        "rescored": [
          {
            "key": [
              "Larch",
              "open",
              "larch-m10",
              "2030-01-01T10:43:00Z"
            ],
            "changes": {
              "mmd": -1.5
            }
          }
        ],
        "new_teams": [
          "Maple"
        ],
        "gone_teams": [],
        "rank_moves_up_positive": {
          "Fern": 10,
          "Dahlia": 5,
          "Iris": 4,
          "Larch": -1,
          "Kelp": -1,
          "Birch": -3,
          "Juniper": -3,
          "Ginkgo": -4,
          "Cedar": -5,
          "Aster": -5
        },
        "n_added": 6
      },
      "planted": {
        "added": 6,
        "removed": [
          "Juniper",
          "open",
          "juniper-m50",
          "2030-01-03T02:52:00Z"
        ],
        "rescored": [
          "Larch",
          "open",
          "larch-m10",
          "2030-01-01T10:43:00Z"
        ],
        "renamed_from": [
          "Elm",
          "open",
          "elm-m60",
          "2030-01-03T12:51:00Z"
        ],
        "new_team": "Maple"
      }
    }

## Reading the result
- Snapshot A has 36 rows. Snapshot B has 41: six rows added (`n_added: 6`), one removed, one rescored, one renamed.
- The removed row (`Juniper`, `juniper-m50`), the rescored row (`Larch`, `mmd` changed by -1.5), the renamed row (`Elm`, `elm-m60` to `elm-m60-renamed`) and the new team (`Maple`) all match the planted changes listed under `planted`.
- The rename is found by its metric tuple and score time, so it is not reported as one removal plus one addition.
- Rank moves: `Fern` rises by 10 places, `Dahlia` by 5 and `Iris` by 4, while `Cedar` and `Aster` fall by 5. Most of this comes from the six new rows (one new team and five new rows from existing teams, which were built to be strong), and shows that one added row can reshuffle the middle of a board.

## Use it on your own predictions
    import json
    from tool import diff
    a, b = json.load(open("board_2030_01_10.json")), json.load(open("board_2030_01_17.json"))
    print(diff(a, b))

Save a snapshot as a list of row dictionaries with the field names above (rename fields from the board's format if they differ). Check the board's terms of use before scraping or saving a public page.

## Limits
- The rename rule requires identical metrics, team, track and time. A rename together with a rescore appears as one removed and one added row.
- Ranks use the mean over the listed metrics, which may not be the board's rule.
- If a board shows no timestamps or no model names, the key must change.
- A diff shows that something changed, not why.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
