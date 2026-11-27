"""Map messy gene identifiers onto a target panel with an auditable rule per name.

Rules, tried in order: exact, Ensembl version suffix (ENSMUSG00000000001.7), user alias table,
spreadsheet date corruption (e.g. "1-Mar", "7-Sep"), case-insensitive match. Ambiguous
and colliding mappings are reported, never silently resolved. NumPy + stdlib only.
Whitespace / Unicode look-alike problems are a separate item (string hygiene).
"""
import argparse
import json
import math
import re
from collections import Counter

import numpy as np

ENSEMBL_RE = re.compile(r"^(ENS[A-Z]*[GTP]\d{11})\.\d+$")
DATE_RES = (re.compile(r"^0?(\d{1,2})-([A-Za-z]{3})$"), re.compile(r"^([A-Za-z]{3})-0?(\d{1,2})$"))
# spreadsheet month token -> gene-name stems that it can come from (examples of the known
# date-conversion class; check a current nomenclature source for which names are current)
MONTH_STEMS = {"mar": ["March", "Marchf", "Marc", "Mtarc"], "sep": ["Sept", "Septin"],
               "dec": ["Dec"], "oct": ["Oct"], "apr": ["Apr"], "nov": ["Nov"]}


def _date_candidates(name):
    for k, rx in enumerate(DATE_RES):
        m = rx.match(name)
        if m:
            num, mon = (m.group(1), m.group(2)) if k == 0 else (m.group(2), m.group(1))
            return [stem + str(int(num)) for stem in MONTH_STEMS.get(mon.lower(), [])]
    return None


def normalise_names(names, panel, aliases=None):
    """Return (mapped, report). mapped[i] is a panel name or None.

    report["per_name"][i] = {"input", "mapped", "rule"}; rule in
    exact | ensembl_version | alias | excel_date | case | ambiguous | unmatched | collision.
    """
    panel = [str(p) for p in panel]
    pset = set(panel)
    fold = {}
    for p in panel:
        fold.setdefault(p.casefold(), []).append(p)
    aliases = {str(k): str(v) for k, v in (aliases or {}).items()}
    per = []
    for raw in names:
        s = str(raw)
        rule, out, cands = "unmatched", None, None
        if s in pset:
            rule, out = "exact", s
        elif ENSEMBL_RE.match(s) and ENSEMBL_RE.match(s).group(1) in pset:
            rule, out = "ensembl_version", ENSEMBL_RE.match(s).group(1)
        elif s in aliases and aliases[s] in pset:
            rule, out = "alias", aliases[s]
        elif _date_candidates(s) is not None:
            cands = sorted({p for c in _date_candidates(s) for p in fold.get(c.casefold(), [])})
            if len(cands) == 1:
                rule, out = "excel_date", cands[0]
            elif cands:
                rule = "ambiguous"
        elif s.casefold() in fold:
            hits = fold[s.casefold()]
            if len(hits) == 1:
                rule, out = "case", hits[0]
            else:
                rule, cands = "ambiguous", hits
        rec = {"input": s, "mapped": out, "rule": rule}
        if cands and rule == "ambiguous":
            rec["candidates"] = cands
        per.append(rec)
    # collisions: two inputs landing on the same panel gene. An exact match keeps it.
    counts = Counter(r["mapped"] for r in per if r["mapped"] is not None)
    for target, c in counts.items():
        if c < 2:
            continue
        group = [r for r in per if r["mapped"] == target]
        exact = [r for r in group if r["rule"] == "exact"]
        for r in group:
            if not (len(exact) == 1 and r is exact[0]):
                r["collides_with"] = target
                r["rule"], r["mapped"] = "collision", None
    mapped = [r["mapped"] for r in per]
    rules = Counter(r["rule"] for r in per)
    hit = {m for m in mapped if m is not None}
    report = {"rule_counts": dict(sorted(rules.items())),
              "n_unresolved": sum(m is None for m in mapped),
              "panel_not_covered": [p for p in panel if p not in hit],
              "per_name": per}
    return mapped, report


def synthetic_panel(rng, g=60):
    syl = ["Ab", "Ce", "Di", "Fo", "Gu", "Ha", "Je", "Ki", "Lu", "Mo", "Ni", "Pe", "Ro", "Sa", "Ti", "Vu"]
    out, seen = [], set()
    while len(out) < g:
        s = rng.choice(syl) + rng.choice(syl).lower() + str(int(rng.integers(1, 20)))
        if s not in seen:
            seen.add(s); out.append(s)
    # date-susceptible style names (string examples only)
    return out + ["Septin7", "Marchf5", "Dec1", "March1", "Marc1"]


def corrupt(rng, panel, frac=0.4):
    """Return (names, truth, aliases). truth[i] is the panel gene each input stands for."""
    names, truth, aliases = [], [], {}
    for p in panel:
        r = rng.random()
        m = re.match(r"^(Septin|Marchf|March|Marc|Dec)(\d+)$", p)
        if m:
            mon = {"Septin": "Sep", "Marchf": "Mar", "March": "Mar", "Marc": "Mar", "Dec": "Dec"}[m.group(1)]
            names.append(f"{int(m.group(2))}-{mon}")
        elif r < frac / 2:
            names.append(p.upper())
        elif r < frac:
            old = "Old" + p[::-1].lower()
            aliases[old] = p
            names.append(old)
        else:
            names.append(p)
        truth.append(p)
    return names, truth, aliases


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
    panel = synthetic_panel(rng)
    names, truth, aliases = corrupt(rng, panel)
    mapped, rep = normalise_names(names, panel, aliases)
    correct = sum(m == t for m, t in zip(mapped, truth))
    wrong = sum(m is not None and m != t for m, t in zip(mapped, truth))
    ens_panel = [f"ENSMUSG{int(x):011d}" for x in rng.choice(10**6, 5, replace=False)]
    ens_in = [f"{e}.{int(rng.integers(1, 12))}" for e in ens_panel]
    emapped, erep = normalise_names(ens_in, ens_panel)
    cm, crep = normalise_names(["Abce3", "ABCE3"], ["Abce3"])
    return _j({
        "seed": seed, "n_panel": len(panel),
        "rule_counts": rep["rule_counts"],
        "correct": correct, "wrong": wrong, "unresolved": rep["n_unresolved"],
        "ambiguous": [r for r in rep["per_name"] if r["rule"] == "ambiguous"],
        "ensembl_rule_counts": erep["rule_counts"],
        "collision_example": crep["per_name"],
    })


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
