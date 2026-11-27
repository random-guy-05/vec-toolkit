# Toolkit 066 — Finding rows that copy another row and change exactly one metric

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

When per-metric scores are visible on a board, a later row that equals an earlier row on all metrics but one, to four decimals, is a signature of an edit that changed a single component. This item finds those pairs, scores how unlikely the matching metrics are by chance, and separates edits by the same account (normal iteration) from edits across accounts. Accounts here are synthetic.

## Why it matters for the next edition
Organisers who show per-metric scores should know that the board reveals how one component responds to a change in the file. Rows that differ in exactly one metric across accounts are the board-level trace of that. The detector gives organisers and reviewers a measurable way to see how common it is. It does not show intent or identity: a team can also reuse a public file and change one thing, or two members of a team can use two accounts.

## What the tool does
For each metric `m`, `find_probes` hashes the tuple of the other six values. Rows that share the key but differ in `m` are `(source, probe)` candidates, with the earlier row as the source. Each candidate gets tie-evidence bits from the shared continuous metrics (`dir`, `mmd`, `vario`, `dice`, `nbhd`) as the sum of `log2(N / multiplicity)`. Lattice (`de`, a k/46 value) and capped (`d2`) columns must match but add no bits. Candidates under `min_bits` (15) are dropped, full copies are not reported, and `series` groups cross-account probes by (source, metric).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/066-single-metric-probe/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_rows": 245,
      "cross_account_probes": [
        {
          "source": 35,
          "probe": 240,
          "metric": "de",
          "delta": 2.1739,
          "same_account": false,
          "bits": 28.4,
          "source_account": "acct-05",
          "probe_account": "Probe-sim",
          "lag": 5.0
        },
        {
          "source": 35,
          "probe": 241,
          "metric": "de",
          "delta": 4.3478,
          "same_account": false,
          "bits": 28.4,
          "source_account": "acct-05",
          "probe_account": "Probe-sim",
          "lag": 8.0
        },
        {
          "source": 35,
          "probe": 242,
          "metric": "de",
          "delta": 6.5217,
          "same_account": false,
          "bits": 28.4,
          "source_account": "acct-05",
          "probe_account": "Probe-sim",
          "lag": 11.0
        },
        {
          "source": 35,
          "probe": 243,
          "metric": "mmd",
          "delta": 1.48,
          "same_account": false,
          "bits": 22.46,
          "source_account": "acct-05",
          "probe_account": "Probe-sim",
          "lag": 14.0
        }
      ],
      "same_account_single_metric_edits": [
        {
          "source": 73,
          "probe": 244,
          "metric": "nbhd",
          "delta": 1.234,
          "same_account": true,
          "bits": 27.75,
          "source_account": "acct-12",
          "probe_account": "acct-12",
          "lag": 1.0
        }
      ],
      "series": [
        {
          "source": 35,
          "metric": "de",
          "n_probes": 3,
          "deltas": [
            2.1739,
            4.3478,
            6.5217
          ]
        },
        {
          "source": 35,
          "metric": "mmd",
          "n_probes": 1,
          "deltas": [
            1.48
          ]
        }
      ],
      "planted": [
        {
          "source": 35,
          "probe": 240,
          "metric": "de"
        },
        {
          "source": 35,
          "probe": 241,
          "metric": "de"
        },
        {
          "source": 35,
          "probe": 242,
          "metric": "de"
        },
        {
          "source": 35,
          "probe": 243,
          "metric": "mmd"
        }
      ]
    }

## Reading the result
- The board has 245 rows from 40 accounts plus one planted account (`Probe-sim`), which copies an early strong row of `acct-05` four times, changing one metric each time.
- The detector reports exactly the four planted probes: three change `de` by 2.1739, 4.3478 and 6.5217 (multiples of 100/46, the lattice step), one changes `mmd` by 1.48. Their evidence is 28.4 bits and 22.46 bits, and the lags after the source are 5, 8, 11 and 14 time units.
- `series` shows the pattern as `de` x 3 and `mmd` x 1 from one source. One edit is a small signal; the series structure is the stronger one.
- The same-account edit (`acct-12`, `nbhd` changed by 1.234, 27.75 bits) is listed separately as `same_account_single_metric_edits`. Someone editing their own file one metric at a time is ordinary iteration, so it is not counted among the cross-account probes.
- On boards without a planted probe the detector finds none (checked by the tests on three seeds with `min_bits=0`).

## Use it on your own predictions
    import numpy as np
    from tool import find_probes, series
    # acct: list of account labels; times: np.array of submission times; vals: rows x 7 metrics (4 dp)
    probes = find_probes(acct, times, vals, min_bits=15.0)
    cross = [p for p in probes if not p["same_account"]]

The metric order in `METRICS` and the continuous set in `CONTINUOUS` must match your board columns.

## Limits
- It works from rounded public values: two files with the same metric values to four decimals are indistinguishable. The method needs all other metrics to match, so a probe that changes two or more metrics is invisible.
- A row that matches and differs in one metric is evidence of an edit, not of who made it or why. Public data cannot separate a shared recipe from a shared account, and a legitimate reuse of a public file looks the same.
- The earliest row in a key group is taken as the source; an actual source that was never submitted is not seen.
- Boards that print fewer decimals or fewer metrics produce more chance matches.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
