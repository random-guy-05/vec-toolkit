"""Catch string problems that make identical-looking names unequal, or silently cut them short.

Covers: NumPy fixed-width truncation on assignment, bytes-vs-str (and the "b'Gata4'" bug
from str(bytes)), leading/trailing/non-breaking spaces, zero-width characters and BOMs,
Unicode NFC vs NFD forms, look-alike dashes and minus signs, and numeric ids that lost
leading zeros. Provides an audit, a conservative cleaner and a truncation-safe assignment.
NumPy + stdlib only.
"""

import argparse
import json
import math
import unicodedata

import numpy as np

INVISIBLE = {
    "\u200b": "ZERO WIDTH SPACE",
    "\u200c": "ZWNJ",
    "\u200d": "ZWJ",
    "\u2060": "WORD JOINER",
    "\ufeff": "BOM / ZERO WIDTH NO-BREAK SPACE",
}
SPACES = {"\u00a0": "NO-BREAK SPACE", "\u2009": "THIN SPACE", "\u3000": "IDEOGRAPHIC SPACE"}
DASHES = {
    "‐": "HYPHEN",
    "‑": "NON-BREAKING HYPHEN",
    "‒": "FIGURE DASH",
    "–": "EN DASH",
    "—": "EM DASH",
    "−": "MINUS SIGN",
}


def clean_string(s):
    """Decode bytes, NFC-normalise, drop invisibles, map odd spaces/dashes, strip, collapse spaces."""
    if isinstance(s, (bytes, np.bytes_)):
        s = bytes(s).decode("utf-8")
    s = str(s)
    if s.startswith("b'") and s.endswith("'"):
        s = s[2:-1]  # undo str(b"...")
    s = unicodedata.normalize("NFC", s)
    for c in INVISIBLE:
        s = s.replace(c, "")
    for c in SPACES:
        s = s.replace(c, " ")
    for c in DASHES:
        s = s.replace(c, "-")
    return " ".join(s.split())


def audit_strings(values):
    """Return {issue: [indices]} for a sequence or NumPy array of names.

    at_width_limit is only checked for NumPy fixed-width ('<U') arrays passed in directly:
    values exactly as long as the dtype allows *may* have been truncated (the longest
    legitimate value also hits the limit, so confirm against the source).
    """
    arr = values if isinstance(values, np.ndarray) else None
    issues = {
        k: []
        for k in (
            "bytes",
            "str_of_bytes",
            "outer_whitespace",
            "odd_space",
            "invisible",
            "not_nfc",
            "odd_dash",
            "other_non_ascii",
            "at_width_limit",
        )
    }
    width = arr.dtype.itemsize // 4 if arr is not None and arr.dtype.kind == "U" else None
    digit_lengths = set()
    leading_zero = False
    known = set(INVISIBLE) | set(SPACES) | set(DASHES)
    for i, v in enumerate(values):
        if isinstance(v, (bytes, np.bytes_)):
            issues["bytes"].append(i)
            v = bytes(v).decode("utf-8", "replace")
        else:
            v = str(v)
            if v.isdigit():
                digit_lengths.add(len(v))
                leading_zero |= v.startswith("0")
        if v.startswith("b'") and v.endswith("'"):
            issues["str_of_bytes"].append(i)
        if v != v.strip():
            issues["outer_whitespace"].append(i)
        if any(c in v for c in SPACES):
            issues["odd_space"].append(i)
        if any(c in v for c in INVISIBLE):
            issues["invisible"].append(i)
        normalized = unicodedata.normalize("NFC", v)
        if normalized != v:
            issues["not_nfc"].append(i)
        if any(c in v for c in DASHES):
            issues["odd_dash"].append(i)
        if any(
            ord(c) > 127 and c not in known and unicodedata.combining(c) == 0
            for c in normalized
        ):
            issues["other_non_ascii"].append(i)
        if width is not None and len(v) == width:
            issues["at_width_limit"].append(i)
    if leading_zero and len(digit_lengths) > 1:
        issues["mixed_length_numeric_ids"] = sorted(digit_lengths)
    return {key: indices for key, indices in issues.items() if indices}


def safe_set(arr, i, value):
    """Assign into a fixed-width string array, widening instead of truncating. Returns the array."""
    if arr.dtype.kind == "U" and len(value) > arr.dtype.itemsize // 4:
        arr = arr.astype(f"<U{len(value)}")
    arr[i] = value
    return arr


def make_names(rng, n=40):
    syl = ["Ta", "Ke", "Ni", "Ro", "Su", "Ma", "Lo", "Be"]
    base = []
    while len(base) < n:
        s = rng.choice(syl) + rng.choice(syl).lower() + str(int(rng.integers(1, 9)))
        if rng.random() < 0.3:
            s += "-" + str(int(rng.integers(1, 6)))
        if s not in base:
            base.append(s)
    return base + ["Mésoderme", "Crête neurale"]  # accented labels (e.g. cell-type names)


def corrupt(rng, names):
    out = list(names)
    kinds = [
        "outer_whitespace",
        "odd_space",
        "invisible",
        "not_nfc",
        "odd_dash",
        "bytes",
        "str_of_bytes",
    ]
    hyph = [i for i, s in enumerate(names) if "-" in s]
    acc = [i for i, s in enumerate(names) if not s.isascii()]
    plain = [i for i in range(len(names)) if i not in hyph and i not in acc]
    picks = {"odd_dash": hyph[0], "not_nfc": acc[0]}
    free = list(rng.permutation(plain))
    for k in kinds:
        i = picks.get(k)
        if i is None:
            i = int(free.pop())
        s = names[i]
        if k == "outer_whitespace":
            s = s + " "
        elif k == "odd_space":
            s = "\u00a0" + s
        elif k == "invisible":
            s = "\ufeff" + s
        elif k == "not_nfc":
            s = unicodedata.normalize("NFD", s)
        elif k == "odd_dash":
            s = s.replace("-", "‐")
        elif k == "bytes":
            s = s.encode()
        elif k == "str_of_bytes":
            s = str(s.encode())
        out[i] = s
        picks[k] = i
    return out, picks


def _j(o):
    if isinstance(o, dict):
        return {str(k): _j(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_j(v) for v in o]
    if isinstance(o, np.generic):
        o = o.item()
    if isinstance(o, float):
        return float(f"{o:.6g}") if math.isfinite(o) else None
    return o


def run(seed=7):
    rng = np.random.default_rng(seed)
    names = make_names(rng)
    bad, where = corrupt(rng, names)
    ref = set(names)
    before = sum((b.decode() if isinstance(b, bytes) else b) in ref for b in bad)
    after = sum(clean_string(b) in ref for b in bad)
    # fixed-width truncation
    a = np.array(["Gata4", "Tbx5", "Hand1"])
    a_naive = a.copy()
    a_naive[1] = "Nkx2-5"
    a_safe = safe_set(a.copy(), 1, "Nkx2-5")
    ids = ["000123", "123", "004567"]
    return _j(
        {
            "seed": seed,
            "n_names": len(names),
            "injected_at": where,
            "audit": audit_strings(bad),
            "exact_matches_before_clean": before,
            "exact_matches_after_clean": after,
            "truncation": {
                "dtype": str(a.dtype),
                "naive_assign": str(a_naive[1]),
                "safe_assign": str(a_safe[1]),
                "audit_flags_width_limit": audit_strings(a_naive).get("at_width_limit", []),
            },
            "str_of_bytes_bug": str(b"Gata4"),
            "numeric_ids_audit": audit_strings(ids),
        }
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
