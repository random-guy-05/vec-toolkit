# Toolkit 086 — Subsampling cells by hashing their ids so the choice survives reordering

**Area:** Submission tooling and data hygiene · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

`rng.choice(n, k)` picks row positions, so the chosen cells change when rows are sorted, filtered or appended to. This item picks cells by a hash of their ids, so the same cell gets the same random number in every run and every row order.

## Why it matters for the next edition
Participants routinely cut a large prediction down to a cap, rerun a pipeline after reordering rows by cell type, or grow the file with new cells. With position-based sampling, each of these silently changes which cells are in the file, and two "identical" runs differ. With a hash, a smaller cap is a subset of a larger one and old selections barely change when cells are added. This helps when comparing versions of a file and when reproducing a submission.

## What the tool does
`hash_uniform(ids, salt)` gives `u(id) = blake2b(salt + id) / 2^64`, one pseudo-uniform number per id.

- `hash_top_k(ids, k, salt)` keeps the k cells with the smallest `u` (exact count, ties by id string) and returns sorted indices.
- `hash_keep_fraction(ids, f, salt)` keeps every cell with `u < f` (count is binomial).
- A different `salt` gives an independent sample.

The CLI compares it with a position-based draw using the same seed on two row orders.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/io/086-hash-stable-subsample/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n": 5000,
      "k": 1000,
      "reorder_overlap_rng_positions": 0.207,
      "reorder_overlap_hash": 1.0,
      "nested_half_cap_subset": true,
      "add_10pct_cells_old_kept": 0.906,
      "add_10pct_cells_expected_old_kept": 0.909091,
      "different_salt_overlap": 0.193,
      "fraction_mode_kept": 0.1998,
      "fraction_mode_sd": 0.00565685,
      "fraction_mode_by_label": [
        0.206755,
        0.195201,
        0.19305,
        0.181818
      ]
    }

## Reading the result
- After re-sorting the rows by cell type, the position-based draw keeps 0.207 of its original cells (the overlap of two random draws is about k/n = 0.2). The hash draw keeps 1.0.
- `nested_half_cap_subset` is true: the 500-cell sample is inside the 1000-cell sample.
- Adding 10% new cells keeps 0.906 of the old selection, against 0.909091 expected if the new cells draw their ranks at random (n / (n + n/10)).
- A different salt overlaps by 0.193, close to independent (0.2).
- In fraction mode the kept fraction is 0.1998 for a target of 0.2 (binomial sd 0.00566), and per-label fractions run from 0.1818 to 0.2068. The smallest label has only a few hundred cells, so its fraction is noisy. The hash does not stratify.

## Use it on your own predictions
    import anndata as ad
    from tool import hash_top_k
    a = ad.read_h5ad("prediction.h5ad")
    idx = hash_top_k(list(a.obs_names), CAP, salt="my-project-v1")
    a_small = a[idx].copy()

Take `CAP` from the official rules page. Keep the salt in your notes. For a composition-balanced cut, hash within each cell type (loop over types, pass `ids[type_mask]`), or use the stratified cap item.

## Limits
- Requires unique, stable cell ids. If ids are positional (`0..n-1`) and rows get reordered, it is no more stable than `rng.choice`.
- Hash sampling is simple random sampling: it does not preserve composition or density.
- It is a reproducibility tool, not cryptography. blake2b is only used for uniform, stable bits.
- Pure-Python hashing loops over ids; about a second per million ids on a laptop is a rough guess, not measured here.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
