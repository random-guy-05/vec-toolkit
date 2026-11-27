#!/usr/bin/env python3
"""Toolkit 080: an anonymised, evidence-graded integrity report from pairwise flags.

Input: for every pair of entities (accounts) that was searched, p-values from several
evidence sources (exact metric ties, near-duplicate rows, submission cadence, model-name
templates), each tagged with a dependence group. The report:

1. combines sources inside a dependence group conservatively (smallest p times the
   number of sources in the group, a Bonferroni step valid under any dependence) and
   across independent groups with Fisher's method, written in bits
   (bits = -log2 p; summing bits overstates the evidence, Fisher corrects it);
2. converts the combined p into the expected number of pairs this extreme by chance
   among all pairs searched, E = n_pairs * p, and grades on E;
3. replaces identifiers with salted-hash pseudonyms and writes neutral statements that
   say flags are evidence for review, not proof;
4. lints its own text for accusatory wording and raw identifiers.

All entities and p-values are synthetic. The output is a template for organisers, not a
judgement about anyone.
"""
import argparse
import hashlib
import itertools
import json
import math
from collections import defaultdict

import numpy as np

SOURCES = (("exact_metric_ties", "scores"), ("near_duplicate_rows", "scores"),
           ("submission_cadence", "timing"), ("model_name_template", "naming"))
GRADES = (("strong", 1e-3), ("moderate", 5e-2), ("weak", 1.0))
BANNED = ("cheat", "fraud", "guilty", "collu", "dishonest", "caught", "proves", "proof that",
          "confirmed violation", "sockpuppet", "sock puppet", "smurf", "abuse", "culprit", "illegal")
CAVEATS = (
    "Flags are statistical evidence for review, not proof of any rule violation.",
    "Each p-value is computed under a stated null model; if that model is wrong, the grades are wrong.",
    "Benign explanations exist for every pattern listed: shared public code or baselines, the same "
    "open-source pipeline, coursework or tutorial settings, and declared team mergers.",
    "Pseudonyms are salted hashes; the mapping to accounts is held separately by the organisers.",
    "Pairs below the reporting threshold are counted, not listed.",
)


# ---------- evidence combination ----------
def bits(p):
    return -math.log2(p)


def group_p(ps):
    """Dependent sources: min p times the number of sources (Bonferroni), capped at 1."""
    return min(1.0, min(ps) * len(ps))


def fisher_bits(group_bits):
    """Fisher's method for k independent p-values given in bits.

    -2 sum ln p ~ chi2(2k); P(chi2_2k > x) = exp(-x/2) sum_{i<k} (x/2)^i / i!, x/2 = S ln 2,
    so combined bits = S - log2(sum_{i<k} (S ln 2)^i / i!) <= S, with equality for k = 1."""
    S = float(sum(group_bits)); k = len(group_bits)
    if k == 0:
        return 0.0
    y = S * math.log(2)
    tail = sum(y ** i / math.factorial(i) for i in range(k))
    return max(0.0, S - math.log2(tail))


def combine(pvals):
    """pvals: {source: p}. Returns (combined bits, naive bit sum, {group: bits})."""
    by_group = defaultdict(list)
    for src, grp in SOURCES:
        if src in pvals:
            by_group[grp].append(pvals[src])
    gb = {g: bits(group_p(ps)) for g, ps in by_group.items()}
    return fisher_bits(list(gb.values())), sum(bits(p) for p in pvals.values()), gb


def grade(expected_chance):
    for name, bound in GRADES:
        if expected_chance <= bound:
            return name
    return None


# ---------- pseudonyms ----------
def pseudonymise(ids, salt, length=6):
    """Salted SHA-256 pseudonyms, lengthened until one-to-one."""
    while True:
        out = {i: "entity-" + hashlib.sha256((salt + "|" + i).encode()).hexdigest()[:length] for i in ids}
        if len(set(out.values())) == len(out):
            return out
        length += 2


# ---------- wording ----------
def statement(p1, p2, comb, gb, efp, n_pairs, g):
    srcs = ", ".join("%s %.1f bits" % (k, v) for k, v in sorted(gb.items(), key=lambda kv: -kv[1]))
    return ("%s and %s: combined evidence %.1f bits from %d independent source group(s) (%s). "
            "Under the stated null models, about %.2g pairs at least this extreme would be expected "
            "by chance among the %d pairs searched. Grade: %s. This is evidence for review, not proof; "
            "benign explanations are possible." % (p1, p2, comb, len(gb), srcs, efp, n_pairs, g))


def lint(texts, raw_ids=()):
    """Return a list of problems: banned wording, missing caveat, raw identifiers."""
    issues = []
    for i, t in enumerate(texts):
        low = t.lower()
        for w in BANNED:
            if w in low:
                issues.append("text %d: banned wording '%s'" % (i, w))
        for r in raw_ids:
            if r.lower() in low:
                issues.append("text %d: raw identifier '%s'" % (i, r))
    if not any("not proof" in t.lower() for t in texts):
        issues.append("no 'not proof' caveat")
    return issues


# ---------- synthetic input ----------
def make_input(seed, n_entities=40, plant=True):
    """{(a, b): {source: p}} for every pair; null pairs have uniform p-values."""
    rng = np.random.default_rng(seed)
    ids = ["acct-%02d" % i for i in range(n_entities)]
    ev = {}
    for a, b in itertools.combinations(ids, 2):
        ev[(a, b)] = {src: float(rng.uniform(1e-12, 1)) for src, _ in SOURCES}
    planted = []
    if plant:
        pick = [ids[i] for i in rng.choice(n_entities, 9, replace=False)]
        plans = [((pick[0], pick[1]), {"exact_metric_ties": 2.0 ** -40, "near_duplicate_rows": 2.0 ** -22,
                                       "submission_cadence": 2.0 ** -9}),
                 ((pick[2], pick[3]), {"exact_metric_ties": 2.0 ** -17, "submission_cadence": 2.0 ** -6}),
                 ((pick[4], pick[5]), {"model_name_template": 2.0 ** -14}),
                 ((pick[5], pick[6]), {"model_name_template": 2.0 ** -14}),
                 ((pick[7], pick[8]), {"submission_cadence": 2.0 ** -11})]
        for pair, ps in plans:
            key = tuple(sorted(pair))
            ev[key].update(ps)
            planted.append(key)
    return ids, ev, planted


# ---------- report ----------
def components(edges):
    adj = defaultdict(set)
    for a, b in edges:
        adj[a].add(b); adj[b].add(a)
    seen, out = set(), []
    for n in sorted(adj):
        if n in seen:
            continue
        stack, comp = [n], []
        seen.add(n)
        while stack:
            x = stack.pop(); comp.append(x)
            for y in adj[x] - seen:
                seen.add(y); stack.append(y)
        out.append(sorted(comp))
    return out


def build_report(ids, ev, salt):
    n_pairs = len(ev)
    alias = pseudonymise(ids, salt)
    rows = []
    for (a, b), ps in ev.items():
        comb, naive, gb = combine(ps)
        efp = n_pairs * 2.0 ** -comb
        g = grade(efp)
        if g:
            rows.append((comb, a, b, naive, gb, efp, g))
    rows.sort(key=lambda r: (-r[0], alias[r[1]], alias[r[2]]))
    findings, texts = [], []
    for i, (comb, a, b, naive, gb, efp, g) in enumerate(rows, 1):
        p1, p2 = sorted((alias[a], alias[b]))
        txt = statement(p1, p2, comb, gb, efp, n_pairs, g)
        texts.append(txt)
        findings.append({"finding": "F%02d" % i, "entities": [p1, p2], "grade": g,
                         "combined_bits": round(comb, 2), "naive_bit_sum": round(naive, 2),
                         "expected_chance_pairs": float("%.3g" % efp),
                         "group_bits": {k: round(v, 2) for k, v in sorted(gb.items())},
                         "statement": txt})
    counts = {name: sum(f["grade"] == name for f in findings) for name, _ in GRADES}
    order = [name for name, _ in GRADES]
    groups = []
    for c in components([tuple(f["entities"]) for f in findings]):
        if len(c) > 2:
            links = [f["grade"] for f in findings if set(f["entities"]) <= set(c)]
            groups.append({"members": c, "n_links": len(links),
                           "weakest_link_grade": max(links, key=order.index),
                           "note": "linked by a chain of pairwise findings; members need not share direct evidence"})
    header = ("Integrity review summary. %d entities, %d pairs searched, %d pairs listed. "
              "Grades use the expected number of chance pairs among all pairs searched "
              "(strong <= 0.001, moderate <= 0.05, weak <= 1). Flags are evidence, not proof." %
              (len(ids), n_pairs, len(findings)))
    all_text = [header] + texts + list(CAVEATS)
    issues = lint(all_text, raw_ids=ids)
    return {"summary": header,
            "n_entities": len(ids), "n_pairs_searched": n_pairs,
            "combination_rule": "within a dependence group: min p x group size; across groups: Fisher",
            "grading_rule": {name: "expected chance pairs <= %g" % b for name, b in GRADES},
            "counts_by_grade": counts,
            "pairs_below_reporting_threshold": n_pairs - len(findings),
            "chance_listings_if_nothing_is_linked": {"weak_or_stronger": 1.0, "moderate_or_stronger": 0.05,
                                                     "strong": 0.001},
            "findings": findings,
            "linked_groups": groups,
            "caveats": list(CAVEATS),
            "lint": {"passed": not issues, "issues": issues}}, alias


def run(seed=7, salt=None):
    salt = salt if salt is not None else "demo-salt-%d" % seed
    ids, ev, planted = make_input(seed)
    report, alias = build_report(ids, ev, salt)
    planted_alias = {tuple(sorted((alias[a], alias[b]))) for a, b in planted}
    report["self_check"] = {
        "planted_pairs_listed": sum(tuple(f["entities"]) in planted_alias for f in report["findings"]),
        "planted_pairs_total": len(planted),
        "raw_identifiers_in_output": sum(json.dumps(report).count(i) for i in ids)}
    return {"item": "080-anonymised-integrity-report", "seed": seed, **report}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--salt", default=None, help="pseudonym salt (keep it private in real use)")
    a = ap.parse_args()
    print(json.dumps(run(a.seed, a.salt), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
