# Toolkit 164 — Byte-identical rebuild checker that tells you where the first difference is

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

"Rebuild it and compare" only helps if a mismatch tells you where to look. A bare hash comparison says only that something differs. This item points to the file, the byte and a readable window around it, which is usually enough to recognise a timestamp, a shuffled order or a forgotten seed.

## Why it matters for the next edition
Agent-track entries are expected to rebuild the submission from a locked prompt. The first rebuild of most pipelines is not identical, and the cause is usually mundane: a build time in a report, genes written in set order, a seed missing in one step. A checker that localises the first difference cuts the time to find these from hours to minutes.

## What the tool does
`rebuild_check(builder, n_runs=2)` calls `builder(out_dir, run_index)` once per run, each time in a fresh empty directory, and compares every later run to the first with `compare_trees`. `compare_trees(a, b)` hashes every regular file (relative POSIX paths), lists `missing_in_rebuild`, `extra_in_rebuild` and `matching_files`, and for each differing file calls `first_difference(a_bytes, b_bytes, window=8)`, which returns the first differing offset, the number of differing bytes inside the common prefix, both sizes, and hex and ASCII windows.

The run index is passed to the builder only so the demo can simulate run-to-run drift; a real builder ignores it. The demo has three builders: `clean`, `timestamp_and_order` (a build time in a JSON report and gene names written in a different order each run) and `forgotten_seed` (the prediction array uses a different seed per run).

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/164-byte-identical-rebuild/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "builders": {
        "clean": {
          "identical": true,
          "matching_files": [
            "genes.txt",
            "pred.npy",
            "report.json"
          ],
          "differing_files": {}
        },
        "timestamp_and_order": {
          "identical": false,
          "matching_files": [
            "pred.npy"
          ],
          "differing_files": {
            "genes.txt": {
              "first_offset": 6,
              "differing_bytes_in_common_prefix": 49,
              "ascii_a": "Gene028.Gene01",
              "ascii_b": "Gene026.Gene02"
            },
            "report.json": {
              "first_offset": 32,
              "differing_bytes_in_common_prefix": 1,
              "ascii_a": "T00:00:10Z\", \"n_",
              "ascii_b": "T00:00:17Z\", \"n_"
            }
          }
        },
        "forgotten_seed": {
          "identical": false,
          "matching_files": [
            "genes.txt",
            "report.json"
          ],
          "differing_files": {
            "pred.npy": {
              "first_offset": 128,
              "differing_bytes_in_common_prefix": 5022,
              "ascii_a": "       .........",
              "ascii_b": "       ........."
            }
          }
        }
      }
    }

## Reading the result
- `clean`: `identical` is `true` and all three files match.
- `timestamp_and_order`: `pred.npy` still matches, but `genes.txt` differs from byte 6 (`Gene028.Gene01` against `Gene026.Gene02`, 49 differing bytes) and `report.json` differs at byte 32, in a single byte of the timestamp (`T00:00:10Z` against `T00:00:17Z`). The ASCII window shows the cause directly.
- `forgotten_seed`: only `pred.npy` differs, at offset 128, which is the end of the 128-byte `.npy` header; 5,022 bytes differ, so the data are different, not just the header.
- Offset 128 for a `.npy` file means the header is identical and the arrays differ. An offset below 128 would point to a dtype, shape or format-version change.

## Use it on your own predictions
    from tool import rebuild_check, compare_trees
    def builder(out_dir, run_index):
        build_submission(out_dir)            # your pipeline, writing only into out_dir
    r = rebuild_check(builder, n_runs=3)     # r["identical"], r["comparisons"][0]["differing"]
    # or compare two directories you already have:
    compare_trees("reference_build", "my_rebuild")
Builders must write only into `out_dir`; absolute paths or the current directory inside outputs will show up as differences.

## Limits
- It localises byte differences but does not interpret them. A difference at an offset inside compressed data or a zip central directory needs the archive-level view in item 174.
- Only the first difference and a count are reported, not a full diff.
- Two runs in one process on one machine cannot reveal differences that come from the environment (BLAS, CPU, library version). For those, run the check on a second machine and use item 180 for graded comparison.
- Files are read into memory.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
