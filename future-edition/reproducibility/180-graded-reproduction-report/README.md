# Toolkit 180 — Graded reproduction report: byte-identical, value-identical, within tolerance or not reproduced

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

"Did the rebuild reproduce the submission?" deserves a graded answer. A rebuilt .npz can differ in bytes but hold identical arrays (container metadata, member order), differ in the last float bits (another BLAS or summation order), or hold different predictions. One yes/no hides these differences.

## Why it matters for the next edition
Rebuilding a heart, embryo or perturbation submission on another machine often gives within-tolerance rather than byte-identical results. A graded report states what was found and how large the differences are, and an explicit tolerance means that the claim made in a disclosure can be checked by anyone with the same files.

## What the tool does
Levels: 3 `byte_identical`, 2 `value_identical`, 1 `within_tolerance`, 0 `not_reproduced`.

`compare_file(ref, new, rtol, atol)`: equal bytes give level 3. Otherwise the files are read as `.npy`/`.npz`; different array names, shape or dtype give 0; equal arrays (NaN equal to NaN) give 2; float arrays that differ are checked with `np.isclose(rtol, atol)` and give 1 if all entries are inside, else 0; integer or other arrays that differ give 0. Evidence per array includes `max_abs_diff`, `max_rel_diff` (null if not finite), `fraction_changed` and `fraction_outside_tolerance`.

`compare_bundles(ref_dir, new_dir, rtol=1e-6, atol=0.0)` compares every file in the reference (missing files are level 0), lists extra files in the rebuild, and gives the worst level as `verdict`. `to_markdown(report, title)` formats a table.

The demo builds a reference and four rebuilds: same code, `.npz` members written in the other order, a float32 embedding accumulated in a different order, and a different seed.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/180-graded-reproduction-report/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "rebuilds": {
        "same_code": {
          "verdict": "byte_identical",
          "files": {
            "genes.txt": "byte_identical",
            "submission.npz": "byte_identical"
          }
        },
        "npz_member_order_changed": {
          "verdict": "value_identical",
          "files": {
            "genes.txt": "byte_identical",
            "submission.npz": "value_identical"
          }
        },
        "float_accumulation_order_changed": {
          "verdict": "within_tolerance",
          "files": {
            "genes.txt": "byte_identical",
            "submission.npz": "within_tolerance"
          },
          "embedding_max_abs_diff": 2.86e-06,
          "embedding_fraction_changed": 0.7867
        },
        "different_seed": {
          "verdict": "not_reproduced",
          "files": {
            "genes.txt": "byte_identical",
            "submission.npz": "not_reproduced"
          }
        }
      },
      "float_change_with_zero_tolerance": "not_reproduced",
      "markdown_preview": [
        "# Reproduction report (synthetic example)",
        "",
        "**Verdict:** `within_tolerance` (tolerance rtol=1e-05, atol=1e-05)",
        "",
        "| File | Level | Evidence |",
        "|---|---|---|",
        "| `genes.txt` | byte_identical | sha256: \"429d597e8f29d298\" |",
        "| `submission.npz` | within_tolerance | embedding: {\"fraction_changed\": 0.7866666666666666, \"fraction_outside_tolerance\": 0.0, \"max_abs_diff\": 2.86102294921875e-06, \"max_rel_diff\": 3.148306211258343e-05} |"
      ]
    }

## Reading the result
- `same_code` is `byte_identical`; reordering the `.npz` members gives `value_identical` (different bytes, equal arrays).
- Changing the float accumulation order gives `within_tolerance` at rtol = atol = 1e-5: the largest absolute difference in the embedding is 2.86e-06 and 78.67% of its entries changed at all. With zero tolerance the same pair is `not_reproduced`; the tolerance choice decides the verdict, so report it.
- A different seed is `not_reproduced`. The text file `genes.txt` is byte-identical in all four rebuilds, so the overall verdict is carried by `submission.npz`.
- The Markdown preview in the output is what you would paste into a disclosure.

## Use it on your own predictions
    from tool import compare_bundles, to_markdown
    report = compare_bundles("reference_bundle", "my_rebuild", rtol=1e-5, atol=1e-5)
    print(to_markdown(report, "Reproduction report"))
    python3 future-edition/reproducibility/180-graded-reproduction-report/tool.py --ref reference_bundle --new my_rebuild --rtol 1e-5 --atol 1e-5 --markdown
Choose the tolerance before looking at the differences, and state it in the disclosure.

## Limits
- Only `.npy` and `.npz` files are compared by value; other files can only be byte-identical or not reproduced.
- The tolerance is a judgement. A loose tolerance can hide a real change, and the report does not know what the challenge's metrics are sensitive to.
- Differences in integer arrays (counts, labels) always fail, even when one cell changed, because tolerances are only defined for floats.
- Sparse matrices or arrays stored in other formats must be converted to .npz first.
- Within-tolerance does not mean the score will match; compare the score separately.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
