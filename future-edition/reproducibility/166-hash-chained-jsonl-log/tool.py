"""Crash-safe, hash-chained JSONL experiment log with a verifier.

Experiment logs are the evidence behind "we tried 40 variants and picked this
one". This logger appends one JSON object per line, flushes and fsyncs each
line, and chains records: every record carries ``seq``, the SHA-256 of the
previous line (``prev``) and its own hash (``h``). The verifier reports an
edited record (hash mismatch), a deleted or reordered record (seq gap or
prev mismatch) and a torn last line from a crash. On reopen, the logger
moves a torn tail into a sidecar file and continues the chain from the last
good record, logging that it did so.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import pathlib
import tempfile

import numpy as np

GENESIS = "0" * 64


def _canon(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _hash_record(rec: dict) -> str:
    body = {k: v for k, v in rec.items() if k != "h"}
    return hashlib.sha256(_canon(body).encode()).hexdigest()


def _read_lines(path: pathlib.Path) -> tuple[list[bytes], bytes]:
    """Return (complete lines without newline, trailing partial bytes)."""
    data = path.read_bytes() if path.exists() else b""
    parts = data.split(b"\n")
    return parts[:-1], parts[-1]


class ChainedLog:
    def __init__(self, path):
        self.path = pathlib.Path(path)
        self.seq, self.prev = 0, GENESIS
        lines, tail = _read_lines(self.path)
        good = 0
        for ln in lines:
            try:
                rec = json.loads(ln)
            except json.JSONDecodeError:
                break
            if rec.get("h") != _hash_record(rec):
                break
            self.seq, self.prev = rec["seq"] + 1, rec["h"]
            good += 1
        torn = b"\n".join(lines[good:]) + (b"\n" if lines[good:] and tail else b"") + tail
        if torn:
            # quarantine everything after the last verifiable record
            keep = b"".join(ln + b"\n" for ln in lines[:good])
            with open(self.path.with_suffix(self.path.suffix + ".torn"), "ab") as f:
                f.write(torn + b"\n")
            tmp = self.path.with_suffix(".tmp")
            tmp.write_bytes(keep)
            os.replace(tmp, self.path)
            self.append({"event": "recovered", "quarantined_bytes": len(torn)})

    def append(self, record: dict) -> dict:
        rec = dict(record)
        if {"seq", "prev", "h"} & set(rec):
            raise ValueError("seq/prev/h are reserved")
        rec.update(seq=self.seq, prev=self.prev)
        rec["h"] = _hash_record(rec)
        line = (_canon(rec) + "\n").encode()
        with open(self.path, "ab") as f:
            f.write(line)
            f.flush()
            os.fsync(f.fileno())
        self.seq, self.prev = self.seq + 1, rec["h"]
        return rec


def verify(path) -> dict:
    lines, tail = _read_lines(pathlib.Path(path))
    errors, prev, expect = [], GENESIS, 0
    for i, ln in enumerate(lines, start=1):
        try:
            rec = json.loads(ln)
        except json.JSONDecodeError:
            errors.append({"line": i, "error": "bad_json"})
            continue
        if rec.get("h") != _hash_record(rec):
            errors.append({"line": i, "error": "hash_mismatch(edited)"})
        if rec.get("seq") != expect:
            errors.append({"line": i, "error": f"seq_gap(expected {expect}, got {rec.get('seq')})"})
        if rec.get("prev") != prev:
            errors.append({"line": i, "error": "prev_mismatch(deleted_or_reordered)"})
        prev, expect = rec.get("h"), (rec.get("seq", expect) + 1)
    if tail:
        errors.append({"line": len(lines) + 1, "error": "torn_tail(no newline)"})
    return {"ok": not errors, "records": len(lines), "head": prev, "errors": errors}


def demo(seed: int = 7) -> dict:
    rng = np.random.default_rng(seed)
    out = {"seed": seed}
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp) / "experiments.jsonl"
        log = ChainedLog(p)
        n = 12
        for i in range(n):
            log.append({"event": "variant", "variant": f"v{i:02d}", "alpha": round(float(rng.uniform(0, 1)), 4),
                        "proxy_score": round(float(rng.normal(70, 2)), 3)})
        v = verify(p)
        out["clean"] = {"ok": v["ok"], "records": v["records"], "head_prefix": v["head"][:16]}

        # crash mid-write: half a line at the end
        with open(p, "ab") as f:
            f.write(b'{"event":"variant","variant":"v12","al')
        out["after_crash"] = {"ok": verify(p)["ok"], "errors": [e["error"] for e in verify(p)["errors"]]}
        log2 = ChainedLog(p)  # reopen: quarantine + recovery record
        log2.append({"event": "variant", "variant": "v12", "alpha": 0.5, "proxy_score": 70.0})
        v2 = verify(p)
        out["after_reopen"] = {"ok": v2["ok"], "records": v2["records"],
                               "last_events": [json.loads(l)["event"] for l in p.read_bytes().split(b"\n")[-3:-1]],
                               "sidecar_exists": p.with_suffix(".jsonl.torn").exists()}

        lines = p.read_bytes().split(b"\n")[:-1]
        k = int(rng.integers(2, n - 2))
        # edit a score in place
        rec = json.loads(lines[k]); rec["proxy_score"] = 99.0
        edited = lines[:k] + [_canon(rec).encode()] + lines[k + 1:]
        pe = pathlib.Path(tmp) / "edited.jsonl"; pe.write_bytes(b"\n".join(edited) + b"\n")
        # delete a record
        pd = pathlib.Path(tmp) / "deleted.jsonl"; pd.write_bytes(b"\n".join(lines[:k] + lines[k + 1:]) + b"\n")
        # edit AND recompute that record's own hash (naive forger)
        rec["h"] = _hash_record(rec)
        pf = pathlib.Path(tmp) / "forged.jsonl"
        pf.write_bytes(b"\n".join(lines[:k] + [_canon(rec).encode()] + lines[k + 1:]) + b"\n")
        for name, path in (("edited_record", pe), ("deleted_record", pd), ("edited_and_rehashed", pf)):
            vv = verify(path)
            out[name] = {"tampered_line": k + 1, "ok": vv["ok"],
                         "errors": [f'{e["line"]}:{e["error"]}' for e in vv["errors"]]}
    return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args(argv)
    print(json.dumps(demo(args.seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
