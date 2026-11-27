"""Parse embryonic-stage labels written in many styles into numbers, ranges and one canonical label.

Handles "E8.25", "e8_25", "E8p25", "E 8,25", "8.25dpc", "E10.5_heart", ranges like
"E8.5-E9.0" or "E8.5 to 9", and rejects ambiguous or non-embryonic labels ("E825", "P0",
"adult"). Also shows why stage labels must never be sorted as strings. NumPy + stdlib only.
"""
import argparse
import json
import math
import re

import numpy as np

_NUM = r"(\d{1,2})(?:(?:[.,p]|_(?=\d))(\d{1,2}))?"
_POINT = re.compile(r"^\s*[Ee]?\s*" + _NUM + r"\s*(?:d\.?p\.?c\.?)?\s*(?:[_\s-][A-Za-z].*)?$")
_RANGE = re.compile(r"^\s*[Ee]?\s*" + _NUM + r"\s*(?:-|to|–)\s*[Ee]?\s*" + _NUM + r"\s*(?:d\.?p\.?c\.?)?\s*$")


class StageError(ValueError):
    pass


def _num(a, b):
    return float(f"{int(a)}.{b}") if b is not None else float(int(a))


def canonical(day):
    s = f"{day:.2f}".rstrip("0")
    return "E" + (s + "0" if s.endswith(".") else s)


def parse_stage(label, *, day_range=(0.0, 21.0), grid=0.25):
    """Return {"day", "lo", "hi", "kind", "label", "warnings"}; raise StageError if unusable."""
    s = str(label)
    if re.match(r"^\s*[Pp]\d", s) or s.strip().lower() in {"adult", "postnatal"}:
        raise StageError(f"{s!r} is not an embryonic-day label")
    if re.match(r"^\s*[Ee]?\d{3,}\s*$", s):
        raise StageError(f"{s!r} is ambiguous (missing decimal separator?)")
    warns = []
    m = _RANGE.match(s)
    if m:
        lo, hi = _num(m.group(1), m.group(2)), _num(m.group(3), m.group(4))
        if not lo < hi:
            raise StageError(f"{s!r}: range must increase")
        if hi - lo > 3:
            raise StageError(f"{s!r}: implausibly wide range (an id or date?)")
        day, kind = (lo + hi) / 2, "range"
    else:
        m = _POINT.match(s)
        if not m:
            raise StageError(f"cannot parse {s!r}")
        lo = hi = day = _num(m.group(1), m.group(2))
        kind = "point"
        if "_" in s and m.group(2) is not None and re.search(r"\d_\d", s):
            warns.append("underscore read as decimal separator")
    if not day_range[0] <= lo <= hi <= day_range[1]:
        raise StageError(f"{s!r}: outside plausible embryonic days {day_range}")
    for v in {lo, hi}:
        if grid and abs(v / grid - round(v / grid)) > 1e-9:
            warns.append(f"{v} is off the {grid}-day grid")
    return {"day": day, "lo": lo, "hi": hi, "kind": kind,
            "label": canonical(day) if kind == "point" else f"{canonical(lo)}-{canonical(hi)}",
            "warnings": warns}


def spellings(day, rng):
    """Equivalent ways people write the same point stage."""
    whole, frac = int(day), round((day - int(day)) * 100)
    f2 = f"{frac:02d}".rstrip("0") or "0"
    styles = [f"E{day:g}" if frac else f"E{whole}.0", f"e{whole}_{f2}", f"E{whole}p{f2}", f"E {whole},{f2}",
              f"{whole}.{f2}dpc", f"E{whole}.{f2}_heart", f"E{whole}.{f2} embryo"]
    return [styles[i] for i in rng.permutation(len(styles))]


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
    days = sorted({float(d) for d in rng.choice(np.arange(6.5, 14.01, 0.25), 6, replace=False)})
    ok, parsed = 0, []
    for d in days:
        for sp in spellings(d, rng):
            r = parse_stage(sp)
            ok += r["day"] == d
            parsed.append(sp)
    bad_inputs = ["E825", "P0", "adult", "E9.5-E8.5", "E8-25", "stage 3", "E30"]
    rejected = {}
    for b in bad_inputs:
        try:
            parse_stage(b)
            rejected[b] = None
        except StageError as e:
            rejected[b] = str(e)
    labels = [canonical(d) for d in days] + ["E10.5", "E9.5"]
    rng.shuffle(labels)
    return _j({"seed": seed, "days": days, "n_spellings": len(parsed), "parsed_correctly": ok,
               "example_spellings": parsed[:7],
               "range_example": parse_stage("E8.5-E9.0"),
               "off_grid_example": parse_stage("E8.3")["warnings"],
               "rejected": rejected,
               "string_sorted": sorted(labels),
               "numeric_sorted": sorted(labels, key=lambda s: parse_stage(s)["day"])})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
