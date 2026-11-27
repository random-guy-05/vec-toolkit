# Toolkit 099 — Catching string problems that make identical-looking names unequal

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Two names can print the same and compare unequal: a trailing space, a non-breaking space, a zero-width character, an NFD-composed accent, a Unicode hyphen, or `str(b"Gata4")` giving `"b'Gata4'"`. NumPy fixed-width string arrays also silently truncate. This item audits a list or array of names, cleans conservatively, and assigns safely.

## Why it matters for the next edition
Gene names, cell ids and cell-type labels are the join keys between a prediction and the reference. A name that has been damaged in this way fails to match, and the gene or label is then dropped or treated as missing, with no message. Truncation is worse: `Nkx2-5` written into a `<U5` array becomes `Nkx2-`, which may collide with another name.

## What the tool does
- `audit_strings(values)` returns `{issue: [indices]}` for `bytes`, `str_of_bytes`, `outer_whitespace`, `odd_space`, `invisible`, `not_nfc`, `odd_dash`, `other_non_ascii`, and, for NumPy `<U` arrays, `at_width_limit` (the value is exactly as long as the dtype allows, so it may have been truncated). It adds `mixed_length_numeric_ids` when numeric ids have different lengths and some start with 0 (lost leading zeros).
- `clean_string(s)` decodes bytes, undoes `str(bytes)`, NFC-normalises, drops invisible characters, maps odd spaces to a space and odd dashes to `-`, then strips and collapses spaces.
- `safe_set(arr, i, value)` widens a `<U` array before assigning, instead of truncating.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/099-string-column-hygiene/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_names": 42,
      "injected_at": {
        "odd_dash": 4,
        "not_nfc": 40,
        "outer_whitespace": 5,
        "odd_space": 24,
        "invisible": 9,
        "bytes": 12,
        "str_of_bytes": 18
      },
      "audit": {
        "bytes": [
          12
        ],
        "str_of_bytes": [
          18
        ],
        "outer_whitespace": [
          5,
          24
        ],
        "odd_space": [
          24
        ],
        "invisible": [
          9
        ],
        "not_nfc": [
          40
        ],
        "odd_dash": [
          4
        ],
        "other_non_ascii": [
          40,
          41
        ]
      },
      "exact_matches_before_clean": 36,
      "exact_matches_after_clean": 42,
      "truncation": {
        "dtype": "<U5",
        "naive_assign": "Nkx2-",
        "safe_assign": "Nkx2-5",
        "audit_flags_width_limit": [
          0,
          1,
          2
        ]
      },
      "str_of_bytes_bug": "b'Gata4'",
      "numeric_ids_audit": {
        "mixed_length_numeric_ids": [
          3,
          6
        ]
      }
    }

## Reading the result
- Seven defects were injected into 42 synthetic names (a trailing space, a leading no-break space, a leading BOM, an NFD accent, a Unicode hyphen, a `bytes` value and a `str(bytes)` value). The audit finds each at its injected index.
- Index 24 (a leading no-break space) shows up under both `odd_space` and `outer_whitespace`, since Python's `strip()` also removes it.
- `other_non_ascii` lists indices 40 and 41, the two legitimate accented labels. This is a hint to look at them, not an error.
- Exact matching against the clean list gives 36 of 42 before cleaning and 42 of 42 after.
- Truncation: assigning `Nkx2-5` into a `<U5` array stores `Nkx2-`; `safe_set` keeps `Nkx2-5`. The audit's `at_width_limit` flags indices 0, 1 and 2, which are all the elements here, because every value in the array reaches the 5-character width. It cannot say which one was cut.
- `str(b"Gata4")` is `"b'Gata4'"`. Mixed-length numeric ids `["000123", "123", "004567"]` are flagged with lengths 3 and 6.

## Use it on your own predictions
    import anndata as ad, numpy as np
    from tool import audit_strings, clean_string
    a = ad.read_h5ad("prediction.h5ad")
    print(audit_strings(np.asarray(a.var_names)))
    print(audit_strings(np.asarray(a.obs["cell_type"].astype(str))))
    genes = [clean_string(s) for s in a.var_names]

Look at the audit before cleaning, and fix the source where you can. Cleaning changes names, so check the result against the task's panel (see the panel alignment item).

## Limits
- The cleaner is conservative: it fixes the listed classes and does not touch case, punctuation or look-alike letters (Cyrillic `а` is flagged as `other_non_ascii` and is left as it is).
- `at_width_limit` is a hint, since the longest legitimate value also hits the width. Confirm against the source.
- The audit sees only the strings it is given; truncation that happened earlier, before the array reached you, leaves no trace.
- Byte decoding assumes UTF-8.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
