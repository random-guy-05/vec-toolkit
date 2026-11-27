# Toolkit 067 — Full-row copies across accounts, and late jumps onto someone's earlier row

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

Two accounts with an identical row (every metric the same to four decimals) hold the same output file or the same result of a deterministic pipeline. This item groups rows by their full metric tuple, calls the earliest row the origin, and classifies each cross-account repeat from public fields only. Accounts here are synthetic.

## Why it matters for the next edition
A board is easier to trust if repeats can be told apart. The same file uploaded twice within minutes is different from a weak account jumping late in the period onto a row another account posted days earlier, and both are different from a single account resubmitting its own file. The classes give a reviewer something to look at first. They do not say how the file reached the second account.

## What the tool does
`find_copies(acct, times, vals, co_minutes=60, late_frac=0.85, z_jump=3)`:
- Groups rows by the full metric tuple. Within a group, the earliest row is the origin.
- Same-account repeats go to `self_duplicates` (benign).
- Cross-account repeats are `co-submission` if they arrive within `co_minutes` of the origin, `late jump` if they arrive in the last 15% of the period and the copying account's best score rises far beyond its own history (robust z of the jump against its own previous improvements, using the median and MAD), and otherwise `cross-account copy`.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/067-row-copy-late-jump/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_rows": 250,
      "n_accounts": 33,
      "cross_account": [
        {
          "origin": 132,
          "copy": 246,
          "origin_account": "acct-16",
          "copy_account": "Jumper-sim",
          "lag_days": 8.242,
          "kind": "late jump",
          "jump_over_own_best": 16.2095,
          "jump_robust_z": 40.9
        },
        {
          "origin": 247,
          "copy": 248,
          "origin_account": "Twin-a",
          "copy_account": "Twin-b",
          "lag_days": 0.002,
          "kind": "co-submission",
          "jump_over_own_best": 0.0,
          "jump_robust_z": 0.0
        }
      ],
      "self_duplicates": [
        {
          "origin": 83,
          "copy": 249,
          "account": "acct-10",
          "lag_min": 90.0
        }
      ]
    }

## Reading the result
- The board has 250 rows from 33 accounts over 30 days, with three planted situations.
- `Jumper-sim` posts six weak, slowly improving rows, and then at 97% of the period a row identical to an earlier row of `acct-16`, 8.242 days after the origin. The jump over its own best is 16.2095 points and the robust z is 40.9, so the copy is classified `late jump`.
- `Twin-b` posts the same row as `Twin-a` 0.002 days (3 minutes) later: `co-submission`, with no jump (z 0). This pattern is also what a single person submitting the same file from two logins looks like, or two teammates uploading the same file.
- `acct-10` resubmits its own row 90 minutes later: listed under `self_duplicates` and not treated as a flag.
- On a board with no planted copies, nothing is reported (checked in the tests on two seeds).

## Use it on your own predictions
    import numpy as np
    from tool import find_copies
    # acct: list of account labels; times: np.array of minutes since the board opened; vals: rows x metrics (4 dp)
    cross, self_dup = find_copies(acct, times, vals)

`DAY` and `METRICS` at the top of `tool.py` describe the demo board; the algorithm only needs the full value tuple. Use the board's real timestamps, and check the official rules page for what is allowed to be shared between accounts.

## Limits
- Only exact full-row matches are found. A file with one number changed is the subject of the single-metric probe item.
- Public numbers cannot say how a file travelled. A shared recipe with a fixed seed, a shared public notebook and a shared account all produce the same row, so a flag means "same output", not "same person".
- The late-jump rule needs a history for the copying account; a new account has no baseline and is called `cross-account copy`.
- Timestamps may be rounded or missing on a real board, which blunts the co-submission rule.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
