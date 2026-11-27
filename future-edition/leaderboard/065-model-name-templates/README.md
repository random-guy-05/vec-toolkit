# Toolkit 065 — Model-name templates and version counters that run across accounts

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

People name models by habit: `unet-v3`, `kestrel_run_12`, `final2`. When one version counter runs across several accounts (v3 on one, v4 on another, v5 on a third) the naming looks like one author using several accounts. When each account counts from 1, the same template says nothing. This item tests for the first pattern and separates it from common generic templates. Teams and names are invented.

## Why it matters for the next edition
Boards with free-text model names carry a trace of working habits. A shared counter is a more specific signal than a shared word, but it is still evidence and not proof. A shared recipe passed between collaborators, a public notebook with a fixed naming scheme, or a team that legitimately runs several entries would all produce it, and public data cannot tell these from a shared account.

## What the tool does
1. `template(name)`: lower-case, separators to `-`, digit runs to `#` (`Kestrel_run_12` becomes `kestrel-run-#`).
2. `cluster_templates(temps, max_dist=0.15)`: single-link clusters of templates by normalised Levenshtein distance, using union-find.
3. For a cluster used by two or more accounts, `counter_interleave(rows)` merges the rows in time order and computes:
   - `step1_frac`: share of consecutive rows whose trailing number rises by exactly 1;
   - `switch_frac`: share of consecutive rows where the account changes;
   - `dup_frac`: share of counter values used by more than one account (a restart-per-account sign).
4. `analyse` calls the cluster `shared_counter` when `step1_frac >= 0.8`, `dup_frac == 0`, accounts switch, and at least 4 numbered rows from 2 or more accounts exist.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/065-model-name-templates/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_rows": 106,
      "n_accounts": 19,
      "n_templates": 19,
      "example_names": [
        "ensemble final",
        "try again",
        "ot-v1",
        "vae-v1",
        "vae-v2",
        "hazel_ot_1"
      ],
      "multi_account_template_groups": [
        {
          "step1_frac": 1.0,
          "switch_frac": 0.545,
          "dup_frac": 0.0,
          "n_counted": 12,
          "n_counted_accounts": 3,
          "templates": [
            "kestrel-run-#"
          ],
          "accounts": [
            "K1",
            "K2",
            "K3"
          ],
          "n_rows": 12,
          "shared_counter": true
        },
        {
          "step1_frac": 0.692,
          "switch_frac": 0.462,
          "dup_frac": 0.75,
          "n_counted": 14,
          "n_counted_accounts": 2,
          "templates": [
            "ot-v#"
          ],
          "accounts": [
            "Aster",
            "Ginkgo"
          ],
          "n_rows": 14,
          "shared_counter": false
        },
        {
          "step1_frac": 0.0,
          "switch_frac": 0.8,
          "dup_frac": 1.0,
          "n_counted": 6,
          "n_counted_accounts": 4,
          "templates": [
            "mix-#-#"
          ],
          "accounts": [
            "Cedar",
            "Fern",
            "Iris",
            "Olive"
          ],
          "n_rows": 6,
          "shared_counter": false
        }
      ],
      "shared_names_without_counter": 6,
      "shared_counter_groups": [
        [
          "K1",
          "K2",
          "K3"
        ]
      ]
    }

## Reading the result
- The synthetic board has 106 rows from 19 accounts and 19 templates. Three clusters are used by more than one account.
- `kestrel-run-#` (accounts `K1`, `K2`, `K3`, 12 rows, planted): `step1_frac` 1.0, `dup_frac` 0.0 and accounts alternate in 54.5% of consecutive rows. One counter runs through all three accounts, so `shared_counter` is true. The separators differ (`-` for two accounts, `_` for `K2`), and the template step removes that difference.
- `ot-v#` (`Aster`, `Ginkgo`, 14 rows): `step1_frac` 0.692 and `dup_frac` 0.75, so most counter values are used by both accounts. Each restarts at 1, so this is a shared generic template, and is not flagged.
- `mix-#-#` (4 accounts, 6 rows): `step1_frac` 0.0 and `dup_frac` 1.0, not flagged.
- `shared_names_without_counter` is 6: templates used by several accounts that carry no number, such as `ensemble final`. These are ignored.

## Use it on your own predictions
    from tool import analyse
    # rows: list of (account, time, model_name); time is any sortable number
    groups, counterless = analyse(rows, max_dist=0.15, min_step1=0.8, min_rows=4)
    flagged = [g for g in groups if g["shared_counter"]]

`rows` comes from a public board, or from your own submission log. Tune `max_dist` for the naming style on the board, and check each flagged group by reading the actual names.

## Limits
- Names are free text and easy to copy. A shared counter can arise from a shared recipe, a teammate following a convention, or coincidence on a small board. Public data cannot tell a shared recipe from a shared account.
- Two accounts that really are two collaborators with a joint naming scheme will be flagged correctly as "one counter" and still be innocent.
- Needs several numbered rows per account; small numbers of rows give no evidence.
- The trailing number is taken as the counter; names with more than one number can mislead it.
- Single-link clustering can merge unrelated names that are close in edit distance.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
