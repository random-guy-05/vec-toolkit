# Toolkit 174 — Deterministic .npz, .gz and .tar writers: same arrays, same bytes

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Two builds can hold identical arrays and still produce different file hashes, because the container writes metadata around the data. A byte-identical rebuild check then fails for reasons unrelated to the science, and a tar file can also carry the builder's user name.

## Why it matters for the next edition
Submissions are .npz or .h5ad files, and bundles are often tar or gzip archives. A rebuild check by file hash (items 163 and 164) only works if the containers are deterministic. Fixing the container removes a whole class of false mismatches, and zeroing owner names removes an unintended disclosure of the builder's account.

## What the tool does
Effects measured with a simulated clock (`time.time` patched, no waiting) and a simulated Windows (`sys.platform` patched):
- `np.savez`: bytes follow keyword order and depend on the writing operating system (zip 'made by' field), but not on the clock in current Python and NumPy.
- The example explicitly gives `gzip.compress` a different header timestamp for each build. Tar members carry mtime, numeric owner, and user and group names.

Writers:
- `deterministic_npz(path, arrays, compress=False)`: sorted members, fixed 1980-01-01 timestamp, `create_system=3`, fixed permissions, `.npy` payload written with `np.lib.format.write_array`.
- `deterministic_gzip(data, level=9)`: `mtime=0`, no file name in the header.
- `deterministic_tar(path, files)`: sorted members, mtime 0, uid and gid 0, empty names, USTAR format.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/174-deterministic-archives/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "npz": {
        "np.savez_same_bytes_one_hour_later": true,
        "np.savez_same_bytes_key_order_changed": false,
        "np.savez_same_bytes_linux_vs_windows": false,
        "np.savez_bytes_differing_linux_vs_windows": 3,
        "deterministic_same_bytes_key_order_changed": true,
        "deterministic_same_bytes_linux_vs_windows": true,
        "deterministic_loads_with_np.load": true,
        "deterministic_sha256_prefix": "d190df500765c340"
      },
      "gzip": {
        "gzip.compress_same_bytes_one_hour_later": false,
        "deterministic_same_bytes": true,
        "deterministic_decompresses": true
      },
      "tar": {
        "naive_same_bytes_after_touch": false,
        "naive_records_builder_user_name": true,
        "naive_records_nonzero_mtime": true,
        "deterministic_same_bytes": true,
        "deterministic_metadata_zeroed": true
      }
    }

## Reading the result
- `np.savez` is unchanged one hour later (`true`) but not when keyword order changes (`false`) and not between simulated Linux and Windows (`false`; 3 bytes differ).
- `deterministic_npz` gives the same bytes under both changes and loads back with `np.load` (`true` for all three flags). Its SHA-256 prefix is `d190df500765c340`; this depends on the NumPy `.npy` format version, so yours can differ.
- Timestamped `gzip.compress` output differs one hour later (`false`); the deterministic writer repeats and decompresses to the original payload.
- A naive tar differs after the file times are touched, records nonzero mtimes, and records the builder's user name; the deterministic tar is identical regardless of input order or times, with mtime 0, uid 0 and empty owner names. The user-name flag reflects the account that ran the demo, so it can be `false` on a machine with no user entry.

## Use it on your own predictions
    from tool import deterministic_npz, deterministic_gzip, deterministic_tar
    deterministic_npz("submission.npz", {"X": X, "obs_names": names}, compress=False)
    open("x.gz", "wb").write(deterministic_gzip(payload_bytes))
    deterministic_tar("bundle.tar", {"prompt/locked_prompt.txt": prompt_bytes, "manifest.json": manifest_bytes})
Arrays must not need pickling (`allow_pickle=False`); use fixed-width string arrays instead of object arrays.

## Limits
- Compressed output also depends on the zlib version, so `compress=True` may differ across systems with different zlib builds; the stored (uncompressed) default is the safe choice for byte equality.
- Byte equality of .h5ad/HDF5 files is a separate, harder problem (HDF5 stores creation times unless disabled) and is not covered.
- The ZIP64 flag is always set on members, which some very old readers do not accept.
- Behaviour reported for `np.savez` is for the Python and NumPy versions you run; the checks are real, but conclusions about other versions are not.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
