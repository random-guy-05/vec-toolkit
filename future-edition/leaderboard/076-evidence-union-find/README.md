# Toolkit 076 — Cluster accounts by pooled evidence with an explicit bit threshold

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~2 s · **Dependencies:** NumPy

Evidence that two accounts are linked comes from several sources: exact ties on continuous metrics, submission cadence, name templates. This item sums the evidence in bits for each account pair, links accounts with union-find when a pair reaches a threshold, and reports how strong each cluster really is, including when a cluster is a chain. Accounts here are invented.

## Why it matters for the next edition
A decision to review a group of accounts should rest on stated evidence, with a threshold chosen in advance and a record of how clusters change as it moves. Single-link clustering chains: A is linked to B, B to C, and A to C by nothing at all. Reporting the weakest link and the share of directly supported pairs keeps a chain from looking like a clique. Public data cannot distinguish a shared recipe from a shared account, and a cluster is a pattern to review, not a finding.

## What the tool does
- `account_evidence(acct, vals, external)`: for every pair of rows from different accounts that share a value in a continuous metric, add `log2(N / multiplicity)` bits to that account pair. External edges (such as bits from cadence or name templates) are added as given.
- `cluster(accounts, ev, T)`: union-find over pairs with `bits >= T`.
- `describe(group, ev, T)`: the weakest link of the maximum spanning tree (`weakest_link_bits`), the share of member pairs with direct evidence of at least `T` (`direct_pair_share`), and `chained` when that share is below 1.
- A sweep over `T` shows that clusters refine as the threshold rises.
The synthetic board has 47 accounts and 282 rows: a copy chain `A1`-`A2`-`A3`, a partial pair `B1`-`B2`, and an external cadence edge `C1`-`C2` of 12 bits.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/076-evidence-union-find/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_rows": 282,
      "n_accounts": 47,
      "threshold_bits": 20.0,
      "single_chance_tie_bits": 7.14,
      "top_account_pairs": [
        {
          "pair": [
            "A1",
            "A2"
          ],
          "bits": 35.7
        },
        {
          "pair": [
            "A2",
            "A3"
          ],
          "bits": 28.56
        },
        {
          "pair": [
            "B1",
            "B2"
          ],
          "bits": 21.42
        },
        {
          "pair": [
            "C1",
            "C2"
          ],
          "bits": 12.0
        }
      ],
      "clusters": [
        {
          "members": [
            "A1",
            "A2",
            "A3"
          ],
          "weakest_link_bits": 28.56,
          "direct_pair_share": 0.667,
          "chained": true
        },
        {
          "members": [
            "B1",
            "B2"
          ],
          "weakest_link_bits": 21.42,
          "direct_pair_share": 1.0,
          "chained": false
        }
      ],
      "sweep": [
        {
          "T": 5,
          "clusters": [
            [
              "A1",
              "A2",
              "A3"
            ],
            [
              "B1",
              "B2"
            ],
            [
              "C1",
              "C2"
            ]
          ]
        },
        {
          "T": 10,
          "clusters": [
            [
              "A1",
              "A2",
              "A3"
            ],
            [
              "B1",
              "B2"
            ],
            [
              "C1",
              "C2"
            ]
          ]
        },
        {
          "T": 15,
          "clusters": [
            [
              "A1",
              "A2",
              "A3"
            ],
            [
              "B1",
              "B2"
            ]
          ]
        },
        {
          "T": 20,
          "clusters": [
            [
              "A1",
              "A2",
              "A3"
            ],
            [
              "B1",
              "B2"
            ]
          ]
        },
        {
          "T": 30,
          "clusters": [
            [
              "A1",
              "A2"
            ]
          ]
        },
        {
          "T": 45,
          "clusters": []
        },
        {
          "T": 60,
          "clusters": []
        }
      ]
    }

## Reading the result
- One chance tie in a continuous column is worth `log2(282/2)` = 7.14 bits here.
- Top pairs: `A1`-`A2` 35.7 bits, `A2`-`A3` 28.56, `B1`-`B2` 21.42, `C1`-`C2` 12.0 (external edge only).
- At the threshold of 20 bits there are two clusters. `A1`, `A2`, `A3` has a weakest link of 28.56 bits, but only 0.667 of its pairs have direct evidence of 20 bits or more: `A1` and `A3` are linked only through `A2`, so `chained` is true. `B1`, `B2` has `direct_pair_share` 1.0.
- `C1`-`C2` has 12 bits, below the threshold, so it does not cluster at 20 (and does at 5 and 10, in the sweep).
- The sweep shows nesting: at 30 bits only `A1`, `A2` survive, and at 45 or more nothing does. At 5 and 10 bits (below one chance tie plus a margin) this seed happened to show no extra chance clusters; on a larger board, a threshold below about 7 bits would link unrelated accounts by one coincidental tie.

## Use it on your own predictions
    from tool import account_evidence, cluster, describe
    # acct: list of account labels, one per row; vals: rows x metrics array (4 dp)
    ev = account_evidence(acct, vals, external={("X1", "X2"): 9.0})
    groups = cluster(sorted(set(acct)), ev, T=20.0)
    report = [describe(g, ev, 20.0) for g in groups]

Choose `T` before looking at the clusters, and state it. `external` takes bits from other items, such as the cadence or name-template tests, if you have defensible numbers for them.

## Limits
- Bits add only if the sources are independent. Related files give correlated metrics, so the total can overstate; and an account that submits a public baseline will tie with others legitimately.
- A shared recipe and a shared account give the same numbers.
- Single linkage is permissive. The `chained` flag and the weakest-link figure exist to show that.
- The threshold is a policy choice, not a statistical constant: the false-link rate depends on board size and on how many columns are eligible.
- A cluster is a pattern to review, not a finding.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
