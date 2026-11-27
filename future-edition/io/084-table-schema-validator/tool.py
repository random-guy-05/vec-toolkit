"""Validate obs/var-style metadata tables against a small declarative schema.

A table is a dict {column_name: 1D NumPy array}. A schema is a dict
{column_name: {"kind": "str"|"int"|"float"|"bool", "required": bool, "nullable": bool,
"unique": bool, "allowed": [...], "min": x, "max": x}}. NumPy + stdlib only.
"""
import argparse
import json
import math

import numpy as np

NULL_STRINGS = {"", "nan", "NaN", "None", "none", "NA", "N/A", "null", "NULL"}


def _null_mask(a):
    if a.dtype.kind == "f":
        return np.isnan(a)
    if a.dtype.kind in "OUS":
        return np.array([v is None or (isinstance(v, float) and math.isnan(v))
                         or (isinstance(v, (str, bytes)) and (v.decode() if isinstance(v, bytes) else v).strip() in NULL_STRINGS)
                         for v in a.tolist()], dtype=bool)
    return np.zeros(a.shape, dtype=bool)


def _kind_ok(a, kind):
    k = a.dtype.kind
    if kind == "str":
        return k in "US" or (k == "O" and all(isinstance(v, str) or v is None for v in a.tolist()))
    if kind == "int":
        return k in "iu"
    if kind == "float":
        return k in "iuf"
    if kind == "bool":
        return k == "b"
    raise ValueError(f"unknown kind {kind!r}")


def _coercible(a, kind):
    """Fraction of non-null string values that parse as the wanted numeric kind."""
    vals = [v for v, nul in zip(a.tolist(), _null_mask(a)) if not nul]
    if not vals:
        return 0.0
    ok = 0
    for v in vals:
        try:
            x = float(v)
            ok += (kind == "float") or (x.is_integer())
        except (TypeError, ValueError):
            pass
    return ok / len(vals)


def validate_table(table, schema, *, name="table", allow_extra=True):
    issues = []

    def add(code, sev, col, count, detail):
        issues.append({"table": name, "column": col, "code": code, "severity": sev,
                       "count": int(count), "detail": detail})

    lengths = {c: len(np.asarray(v)) for c, v in table.items()}
    if len(set(lengths.values())) > 1:
        add("ragged_columns", "error", None, len(set(lengths.values())), f"column lengths {lengths}")
    for col, spec in schema.items():
        if col not in table:
            if spec.get("required", True):
                add("missing_column", "error", col, 1, "required column absent")
            continue
        a = np.asarray(table[col])
        kind = spec.get("kind", "str")
        if not _kind_ok(a, kind):
            if a.dtype.kind in "OUS" and kind in ("int", "float") and _coercible(a, kind) == 1.0:
                add("numeric_stored_as_string", "error", col, len(a), f"all values parse as {kind}; store them as {kind}")
            else:
                add("wrong_kind", "error", col, len(a), f"dtype {a.dtype}, expected {kind}")
            continue
        nul = _null_mask(a)
        if nul.any() and not spec.get("nullable", False):
            add("nulls", "error", col, int(nul.sum()), "null-like values in a non-nullable column")
        vals = a[~nul]
        if spec.get("unique"):
            _, cnt = np.unique(vals.astype(str) if vals.dtype.kind == "O" else vals, return_counts=True)
            if (cnt > 1).any():
                add("not_unique", "error", col, int(cnt[cnt > 1].sum()), "duplicated values")
        if "allowed" in spec:
            allowed = set(spec["allowed"])
            bad = sorted({str(v) for v in vals.tolist() if v not in allowed})
            if bad:
                add("not_allowed", "error", col, sum(v not in allowed for v in vals.tolist()), f"unexpected values {bad[:5]}")
        if kind in ("int", "float") and vals.size:
            if "min" in spec and (vals < spec["min"]).any():
                add("below_min", "error", col, int((vals < spec["min"]).sum()), f"min {float(vals.min()):.4g} < {spec['min']}")
            if "max" in spec and (vals > spec["max"]).any():
                add("above_max", "error", col, int((vals > spec["max"]).sum()), f"max {float(vals.max()):.4g} > {spec['max']}")
        if kind == "str" and spec.get("warn_rare_below"):
            u, cnt = np.unique(vals.astype(str), return_counts=True)
            rare = u[cnt < spec["warn_rare_below"]]
            if rare.size:
                add("rare_categories", "warn", col, rare.size, f"categories with < {spec['warn_rare_below']} rows: {rare[:5].tolist()}")
    if not allow_extra:
        extra = [c for c in table if c not in schema]
        if extra:
            add("unexpected_column", "warn", None, len(extra), f"{extra}")
    return {"ok": not any(i["severity"] == "error" for i in issues), "issues": issues}


OBS_SCHEMA = {
    "cell_id": {"kind": "str", "unique": True},
    "cell_type": {"kind": "str", "allowed": ["cardiomyocyte", "endocardium", "epicardium", "mesenchyme", "blood"],
                  "warn_rare_below": 3},
    "stage_day": {"kind": "float", "min": 6.0, "max": 19.0},
    "n_counts": {"kind": "int", "min": 0},
    "batch": {"kind": "str", "required": False, "nullable": True},
}
VAR_SCHEMA = {"gene": {"kind": "str", "unique": True}, "highly_variable": {"kind": "bool", "required": False}}


def make_tables(rng, n=300, g=50):
    types = np.array(OBS_SCHEMA["cell_type"]["allowed"])
    obs = {"cell_id": np.array([f"c{i:05d}" for i in range(n)]),
           "cell_type": types[rng.choice(len(types), n, p=[.5, .2, .1, .15, .05])],
           "stage_day": np.full(n, 8.25 + 0.25 * int(rng.integers(0, 8))),
           "n_counts": rng.integers(200, 5000, n),
           "batch": np.array(["b1", "b2"])[rng.integers(0, 2, n)]}
    var = {"gene": np.array([f"G{j:03d}" for j in range(g)]), "highly_variable": rng.random(g) < 0.3}
    return obs, var


def defects(rng, obs, var):
    n = len(obs["cell_id"])
    out = []
    o = dict(obs); o["cell_id"] = obs["cell_id"].copy(); o["cell_id"][int(rng.integers(1, n))] = obs["cell_id"][0]
    out.append(("duplicate_cell_id", o, var, "not_unique"))
    o = dict(obs); o["stage_day"] = np.array([f"{v:.2f}" for v in obs["stage_day"]])
    out.append(("stage_as_string", o, var, "numeric_stored_as_string"))
    o = dict(obs); ct = obs["cell_type"].astype(object); ct[int(rng.integers(n))] = "Cardiomyocyte"; o["cell_type"] = ct
    out.append(("label_typo", o, var, "not_allowed"))
    o = dict(obs); o["n_counts"] = obs["n_counts"].astype(float); o["n_counts"][0] = np.nan
    out.append(("float_counts_with_nan", o, var, "wrong_kind"))
    o = dict(obs); o["cell_type"] = obs["cell_type"].astype(object); o["cell_type"][:2] = "nan"
    out.append(("string_nan_label", o, var, "nulls"))
    o = dict(obs); o.pop("n_counts")
    out.append(("missing_column", o, var, "missing_column"))
    o = dict(obs); o["stage_day"] = obs["stage_day"] * 24
    out.append(("stage_in_hours", o, var, "above_max"))
    o = dict(obs); o["batch"] = obs["batch"][:-1]
    out.append(("ragged", o, var, "ragged_columns"))
    return out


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
    obs, var = make_tables(rng)
    clean = [validate_table(obs, OBS_SCHEMA, name="obs"), validate_table(var, VAR_SCHEMA, name="var")]
    rows = []
    for label, o, v, code in defects(rng, obs, var):
        rep = validate_table(o, OBS_SCHEMA, name="obs")
        rows.append({"defect": label, "expected": code,
                     "raised": ",".join(sorted({i["code"] for i in rep["issues"]})), "ok": rep["ok"]})
    return _j({"seed": seed, "clean_ok": all(c["ok"] for c in clean),
               "clean_issue_codes": [i["code"] for c in clean for i in c["issues"]],
               "defects": rows,
               "all_detected": all(r["expected"] in r["raised"].split(",") for r in rows)})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=7)
    print(json.dumps(run(p.parse_args().seed), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
