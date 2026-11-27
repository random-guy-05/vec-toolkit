"""Deterministic .npz, .gz and .tar writers: same arrays, same bytes, on any day.

Container formats embed metadata that can change between builds even when
the data do not. With current Python and NumPy, ``numpy.savez`` is not
time-dependent (zip entries get the 1980-01-01 default), but its bytes
depend on keyword order and on the operating system that wrote the file
(the zip "made by" field differs on Windows). ``gzip.compress`` writes the
current time into its header, and ``tarfile`` records each file's mtime,
owner ids and the user and group *names* of the person who built it. Each of
these breaks a byte-identical rebuild check across machines or days, and the
tar case also leaks a user name. This item measures each effect (simulated
clock and simulated Windows, no real waiting) and provides writers that fix
all metadata (sorted members, fixed timestamp, fixed system and permission
fields, empty owner names) and still load with the standard readers.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import os
import pathlib
import sys
import tarfile
import tempfile
import zipfile
from unittest import mock

import numpy as np

FIXED_ZIP_TIME = (1980, 1, 1, 0, 0, 0)


def deterministic_npz(path, arrays: dict, compress: bool = False) -> None:
    """Like np.savez / np.savez_compressed, with fixed member order and metadata."""
    method = zipfile.ZIP_DEFLATED if compress else zipfile.ZIP_STORED
    with zipfile.ZipFile(path, "w", compression=method) as zf:
        for name in sorted(arrays):
            info = zipfile.ZipInfo(f"{name}.npy", date_time=FIXED_ZIP_TIME)
            info.compress_type = method
            info.create_system = 3                  # constant across operating systems
            info.external_attr = 0o644 << 16
            with zf.open(info, "w", force_zip64=True) as f:
                np.lib.format.write_array(f, np.asanyarray(arrays[name]), allow_pickle=False)


def deterministic_gzip(data: bytes, level: int = 9) -> bytes:
    """gzip with mtime=0 and no file name in the header."""
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, compresslevel=level, mtime=0) as g:
        g.write(data)
    return buf.getvalue()


def deterministic_tar(path, files: dict) -> None:
    """files: {archive name: bytes}. Sorted members, zeroed owner/time metadata."""
    with tarfile.open(path, "w", format=tarfile.USTAR_FORMAT) as tf:
        for name in sorted(files):
            data = files[name]
            ti = tarfile.TarInfo(name)
            ti.size, ti.mtime, ti.mode = len(data), 0, 0o644
            ti.uid = ti.gid = 0
            ti.uname = ti.gname = ""
            tf.addfile(ti, io.BytesIO(data))


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def tar_member_metadata(b: bytes) -> list[dict]:
    with tarfile.open(fileobj=io.BytesIO(b)) as tf:
        return [{"name": m.name, "mtime": m.mtime, "uid": m.uid, "uname_empty": m.uname == ""} for m in tf]


def demo(seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    arrays = {"X": rng.poisson(2, (50, 8)).astype(np.int32),
              "coords": rng.normal(size=(50, 3)).astype(np.float32),
              "genes": np.array([f"Gene{i}" for i in range(8)])}
    reordered = {k: arrays[k] for k in reversed(list(arrays))}
    t1 = 1.7e9 + float(rng.integers(0, 10**6))
    t2 = t1 + 3600.0                                   # "rebuilt one hour later"
    res = {"seed": seed}
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp)

        def savez_at(t, arrs, name, platform=None):
            with mock.patch("time.time", return_value=t), \
                    mock.patch.object(sys, "platform", platform or sys.platform):
                np.savez(d / name, **arrs)
            return (d / name).read_bytes()
        n1, n2, n3 = savez_at(t1, arrays, "a.npz"), savez_at(t2, arrays, "b.npz"), savez_at(t1, reordered, "c.npz")
        nl, nw = savez_at(t1, arrays, "l.npz", "linux"), savez_at(t1, arrays, "w.npz", "win32")
        deterministic_npz(d / "d1.npz", arrays)
        deterministic_npz(d / "d2.npz", reordered)
        with mock.patch.object(sys, "platform", "win32"):
            deterministic_npz(d / "d3.npz", arrays)
        dz1, dz2, dz3 = (d / "d1.npz").read_bytes(), (d / "d2.npz").read_bytes(), (d / "d3.npz").read_bytes()
        with np.load(d / "d1.npz", allow_pickle=False) as z:
            roundtrip = all(np.array_equal(z[k], arrays[k]) for k in arrays)
        res["npz"] = {"np.savez_same_bytes_one_hour_later": n1 == n2,
                      "np.savez_same_bytes_key_order_changed": n1 == n3,
                      "np.savez_same_bytes_linux_vs_windows": nl == nw,
                      "np.savez_bytes_differing_linux_vs_windows": sum(a != b for a, b in zip(nl, nw)),
                      "deterministic_same_bytes_key_order_changed": dz1 == dz2,
                      "deterministic_same_bytes_linux_vs_windows": dz1 == dz3,
                      "deterministic_loads_with_np.load": roundtrip,
                      "deterministic_sha256_prefix": sha(dz1)[:16]}

        payload = arrays["X"].tobytes()
        with mock.patch("time.time", return_value=t1):
            g1 = gzip.compress(payload)
        with mock.patch("time.time", return_value=t2):
            g2 = gzip.compress(payload)
        res["gzip"] = {"gzip.compress_same_bytes_one_hour_later": g1 == g2,
                       "deterministic_same_bytes": deterministic_gzip(payload) == deterministic_gzip(payload),
                       "deterministic_decompresses": gzip.decompress(deterministic_gzip(payload)) == payload}

        src = d / "src"; src.mkdir()
        for name, a in arrays.items():
            (src / f"{name}.bin").write_bytes(a.tobytes())

        def naive_tar(t, out):
            for p in src.iterdir():
                os.utime(p, (t, t))
            with tarfile.open(d / out, "w") as tf:
                for p in sorted(src.iterdir()):
                    tf.add(p, arcname=p.name)
            return (d / out).read_bytes()
        tb1, tb2 = naive_tar(t1, "n1.tar"), naive_tar(t2, "n2.tar")
        meta = tar_member_metadata(tb1)
        files = {p.name: p.read_bytes() for p in src.iterdir()}
        deterministic_tar(d / "t1.tar", files)
        deterministic_tar(d / "t2.tar", dict(reversed(list(files.items()))))
        dmeta = tar_member_metadata((d / "t1.tar").read_bytes())
        res["tar"] = {"naive_same_bytes_after_touch": tb1 == tb2,
                      "naive_records_builder_user_name": not all(m["uname_empty"] for m in meta),
                      "naive_records_nonzero_mtime": any(m["mtime"] != 0 for m in meta),
                      "deterministic_same_bytes": (d / "t1.tar").read_bytes() == (d / "t2.tar").read_bytes(),
                      "deterministic_metadata_zeroed": all(m["mtime"] == 0 and m["uid"] == 0 and m["uname_empty"]
                                                           for m in dmeta)}
    return res


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
