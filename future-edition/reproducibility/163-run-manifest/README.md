# Toolkit 163 — Run manifest: hashes of every input and output, parameter hash and a verifier

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

"Which exact files went into this submission, and which came out?" is the first question an audit asks. Without a manifest, the answer is a folder listing that can drift. This item gives a small, portable manifest and a verifier that fails loudly when anything changed.

## Why it matters for the next edition
Agent-track entries need evidence that the submission file was produced from the declared inputs with the declared parameters. A manifest stored next to the submission, with a digest that is the same for identical runs, can be compared byte-for-byte between the original run and an auditor's rebuild. Because paths are relative and no host data is stored, it is safe to publish.

## What the tool does
`build_manifest(root, inputs, outputs, params, command, volatile=None)` creates a body of:
- `command` (argument list) and `params`, plus `params_sha256` over the canonical JSON of `params` (sorted keys, compact separators, NaN rejected);
- `inputs` and `outputs`: sorted entries `{path, bytes, sha256}` with POSIX-style paths relative to `root`.

`manifest_sha256` is the SHA-256 of the canonical body. The `volatile` section (timestamps, host notes) is stored but excluded from that digest, so two identical runs get the same digest.

`verify_manifest(root, m, output_dir=None)` re-hashes every listed file and marks each `ok`, `modified` or `missing`. With `output_dir` it also lists files in that directory that the manifest does not declare. `manifest_digest_ok(m)` detects edits to the manifest itself.

The demo builds a small normalisation pipeline in a temporary directory, writes the manifest, then flips one byte of an input, deletes an output and adds a stray file.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/163-run-manifest/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "manifest_sha256_prefix": "98a02a367ba64b04",
      "params_sha256_prefix": "4393805af658eced",
      "digest_ignores_volatile_section": true,
      "paths_relative": true,
      "clean_verify": {
        "ok": true,
        "files": {
          "input:inputs/counts.npy": "ok",
          "input:inputs/labels.npy": "ok",
          "output:outputs/summary.json": "ok",
          "output:outputs/type_means.npy": "ok"
        }
      },
      "after_tamper": {
        "ok": false,
        "files": {
          "input:inputs/counts.npy": "ok",
          "input:inputs/labels.npy": "modified",
          "output:outputs/summary.json": "missing",
          "output:outputs/type_means.npy": "ok"
        },
        "undeclared_outputs": [
          "outputs/scratch_debug.npy"
        ]
      },
      "edited_params_detected": true
    }

## Reading the result
- The clean verification returns `ok: true` with all four files `ok`.
- `digest_ignores_volatile_section` is `true`: two manifests that differ only in `started_utc` share one digest (prefix `98a02a367ba64b04`).
- After tampering, `ok` is `false`: `inputs/labels.npy` is `modified` (one flipped byte), `outputs/summary.json` is `missing`, and the stray `outputs/scratch_debug.npy` is listed under `undeclared_outputs`. Untouched files stay `ok`.
- `edited_params_detected` is `true`: changing `target_sum` inside the manifest without recomputing the digest is caught by `manifest_digest_ok`.
- `paths_relative` is `true`, so nothing in the manifest names a local directory.

## Use it on your own predictions
    from tool import build_manifest, verify_manifest
    m = build_manifest("run_dir", ["inputs/a.npy"], ["outputs/pred.npz"],
                       params={"alpha": 0.3}, command=["python3", "predict.py", "--seed", "7"],
                       volatile={"started_utc": "..."})
    json.dump(m, open("run_dir/manifest.json", "w"), indent=1, sort_keys=True)
    report = verify_manifest("run_dir", m, output_dir="outputs")   # report["ok"]
Paths must be relative to `root` and exist when the manifest is built.

## Limits
- A manifest proves a file is unchanged since it was written, not that the manifest itself was written honestly. Anyone who can edit files can rewrite the manifest and its digest; pair it with the hash-chained log (item 166) and publish the digest somewhere you cannot edit later.
- Whole files are hashed. Equal arrays stored in different container bytes (see items 174 and 180) have different hashes.
- Only files you list are covered, plus the optional undeclared-output check on one directory.
- `params` must be JSON-serialisable; use the canonical config hash (item 167) when configs contain NumPy values or tuples.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
