# Toolkit 080 — An anonymised, evidence-graded integrity report from pairwise flags

**Area:** Leaderboard analytics and integrity · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Integrity checks on a leaderboard produce many pairwise p-values from different sources: exact metric ties, near-duplicate rows, submission cadence, model-name templates. Turning them into something an organiser can review means combining the sources without double counting, saying how often a result this extreme would appear by chance among all the pairs searched, and writing it up without names or accusatory wording. This item does that and lints its own text. All entities and p-values are invented.

## Why it matters for the next edition
Reports that list raw account names, add up bits across correlated sources, or say "caught" in a header cause harm even when the underlying numbers were fine. Searching hundreds of accounts also means that some pair will look odd by chance, and a report should say how many. The grades here rest on the expected number of chance pairs, flags are evidence for review and not proof, and public data cannot distinguish a shared recipe from a shared account. The output is a template for organisers, not a judgement about anyone.

## What the tool does
- **Combination.** Sources in the same dependence group (scores, timing, naming) are combined conservatively: `group_p = min(1, min(p) * number of sources)`, a Bonferroni step valid under any dependence. Independent groups are combined with Fisher's method, written in bits (`bits = -log2 p`). For k independent groups with summed bits S, `fisher_bits` gives `S - log2(sum_{i<k} (S ln 2)^i / i!)`, which is at most S, so summing bits overstates the evidence.
- **Grade on chance count.** `E = n_pairs * 2^-bits` is the expected number of pairs this extreme among all pairs searched. Strong is `E <= 0.001`, moderate `E <= 0.05`, weak `E <= 1`. Pairs above `E = 1` are counted, not listed.
- **Pseudonyms.** `pseudonymise(ids, salt)` replaces identifiers with salted SHA-256 prefixes (`entity-xxxxxx`), lengthened until one-to-one. Keep the salt and the mapping with the organisers.
- **Wording.** Each finding is a neutral statement that says the evidence is for review and not proof. `lint(texts, raw_ids)` checks the whole text for banned wording, raw identifiers and a missing "not proof" caveat. The report ends with fixed caveats and a note on chains: members of a linked group need not share direct evidence.
- **Synthetic input.** `make_input(seed)` builds 40 entities, 780 pairs, uniform p-values under the null and five planted pairs (a strong multi-source pair, a moderate one, two naming-only pairs sharing an entity, and a cadence-only pair). `run` also self-checks how many planted pairs were listed.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/leaderboard/080-anonymised-integrity-report/tool.py --seed 7

## Reference output (seed 7)
    {
      "item": "080-anonymised-integrity-report",
      "seed": 7,
      "summary": "Integrity review summary. 40 entities, 780 pairs searched, 4 pairs listed. Grades use the expected number of chance pairs among all pairs searched (strong <= 0.001, moderate <= 0.05, weak <= 1). Flags are evidence, not proof.",
      "n_entities": 40,
      "n_pairs_searched": 780,
      "combination_rule": "within a dependence group: min p x group size; across groups: Fisher",
      "grading_rule": {
        "strong": "expected chance pairs <= 0.001",
        "moderate": "expected chance pairs <= 0.05",
        "weak": "expected chance pairs <= 1"
      },
      "counts_by_grade": {
        "strong": 1,
        "moderate": 1,
        "weak": 2
      },
      "pairs_below_reporting_threshold": 776,
      "chance_listings_if_nothing_is_linked": {
        "weak_or_stronger": 1.0,
        "moderate_or_stronger": 0.05,
        "strong": 0.001
      },
      "findings": [
        {
          "finding": "F01",
          "entities": [
            "entity-2074df",
            "entity-47036c"
          ],
          "grade": "strong",
          "combined_bits": 39.65,
          "naive_bit_sum": 71.9,
          "expected_chance_pairs": 9.05e-10,
          "group_bits": {
            "naming": 0.9,
            "scores": 39.0,
            "timing": 9.0
          },
          "statement": "entity-2074df and entity-47036c: combined evidence 39.6 bits from 3 independent source group(s) (scores 39.0 bits, timing 9.0 bits, naming 0.9 bits). Under the stated null models, about 9.1e-10 pairs at least this extreme would be expected by chance among the 780 pairs searched. Grade: strong. This is evidence for review, not proof; benign explanations are possible."
        },
        {
          "finding": "F02",
          "entities": [
            "entity-02612c",
            "entity-a9df51"
          ],
          "grade": "moderate",
          "combined_bits": 17.86,
          "naive_bit_sum": 26.7,
          "expected_chance_pairs": 0.00329,
          "group_bits": {
            "naming": 3.28,
            "scores": 16.0,
            "timing": 6.0
          },
          "statement": "entity-02612c and entity-a9df51: combined evidence 17.9 bits from 3 independent source group(s) (scores 16.0 bits, timing 6.0 bits, naming 3.3 bits). Under the stated null models, about 0.0033 pairs at least this extreme would be expected by chance among the 780 pairs searched. Grade: moderate. This is evidence for review, not proof; benign explanations are possible."
        },
        {
          "finding": "F03",
          "entities": [
            "entity-882492",
            "entity-99fa24"
          ],
          "grade": "weak",
          "combined_bits": 12.08,
          "naive_bit_sum": 20.64,
          "expected_chance_pairs": 0.181,
          "group_bits": {
            "naming": 14.0,
            "scores": 3.83,
            "timing": 0.86
          },
          "statement": "entity-882492 and entity-99fa24: combined evidence 12.1 bits from 3 independent source group(s) (naming 14.0 bits, scores 3.8 bits, timing 0.9 bits). Under the stated null models, about 0.18 pairs at least this extreme would be expected by chance among the 780 pairs searched. Grade: weak. This is evidence for review, not proof; benign explanations are possible."
        },
        {
          "finding": "F04",
          "entities": [
            "entity-1f6550",
            "entity-99fa24"
          ],
          "grade": "weak",
          "combined_bits": 10.9,
          "naive_bit_sum": 18.32,
          "expected_chance_pairs": 0.408,
          "group_bits": {
            "naming": 14.0,
            "scores": 3.14,
            "timing": 0.17
          },
          "statement": "entity-1f6550 and entity-99fa24: combined evidence 10.9 bits from 3 independent source group(s) (naming 14.0 bits, scores 3.1 bits, timing 0.2 bits). Under the stated null models, about 0.41 pairs at least this extreme would be expected by chance among the 780 pairs searched. Grade: weak. This is evidence for review, not proof; benign explanations are possible."
        }
      ],
      "linked_groups": [
        {
          "members": [
            "entity-1f6550",
            "entity-882492",
            "entity-99fa24"
          ],
          "n_links": 2,
          "weakest_link_grade": "weak",
          "note": "linked by a chain of pairwise findings; members need not share direct evidence"
        }
      ],
      "caveats": [
        "Flags are statistical evidence for review, not proof of any rule violation.",
        "Each p-value is computed under a stated null model; if that model is wrong, the grades are wrong.",
        "Benign explanations exist for every pattern listed: shared public code or baselines, the same open-source pipeline, coursework or tutorial settings, and declared team mergers.",
        "Pseudonyms are salted hashes; the mapping to accounts is held separately by the organisers.",
        "Pairs below the reporting threshold are counted, not listed."
      ],
      "lint": {
        "passed": true,
        "issues": []
      },
      "self_check": {
        "planted_pairs_listed": 4,
        "planted_pairs_total": 5,
        "raw_identifiers_in_output": 0
      }
    }

## Reading the result
- **Search size is part of the grade.** 780 pairs were searched and 4 are listed; 776 are counted below the reporting threshold. Under the null, a weak-or-stronger listing is expected about once per board (`chance_listings_if_nothing_is_linked`), so weak findings are the ones most likely to be chance.
- **Bits do not add.** The strongest pair (`F01`) has 71.9 naive bits but 39.65 combined bits: scores contribute 39.0 (two score sources combined as min p times 2), timing 9.0 and naming 0.9. Its expected chance count is 9.05e-10, graded strong. `F02` has 17.86 bits (naive 26.7), `E` = 0.00329, moderate.
- **Weak findings.** `F03` (12.08 bits, `E` 0.181) and `F04` (10.9 bits, `E` 0.408) are naming-only patterns (14.0 bits in the naming group, the other groups are ordinary values), both graded weak.
- **Chains.** `F03` and `F04` share one entity, so `linked_groups` reports a group of three with weakest link `weak` and a note that the two outer members need not share direct evidence.
- **Not every planted pair is listed.** `planted_pairs_listed` is 4 of 5. The missing pair has a single 11-bit cadence signal and two uninformative groups; combined it is 6.22 bits, `E` about 10 chance pairs at this board size, so it is not reported. A single weak source is not enough once the number of pairs searched is taken into account.
- **The text passes its own lint.** `lint.passed` is true, there are no issues, and `raw_identifiers_in_output` is 0.

## Use it on your own predictions
    from tool import build_report, pseudonymise, lint, combine
    # ids: list of entity ids; ev: {(a, b): {source: p_value}} for every pair you searched
    report, alias = build_report(ids, ev, salt)       # alias maps ids to pseudonyms: keep it private
    print(json.dumps(report, indent=2))
`ev` must contain every pair you searched, including the unremarkable ones, because `n_pairs` sets the chance count. Use the source names in `SOURCES` (or change `SOURCES` and the dependence groups) and give p-values computed under a stated null, for example from a permutation test. Run `lint` on any text you add before sharing it.

## Limits
- The grades are only as good as the null models behind each p-value. If a null is wrong (for example, public baseline code makes ties common) the grades are wrong.
- Fisher's method assumes the groups are independent; the within-group Bonferroni step is conservative but the groups themselves are assumed separate.
- A pattern does not say why it exists: shared public code, a tutorial setting, a declared team merger or a shared account can all produce it. A shared recipe and a shared account look the same in public data.
- The banned-word lint is a simple substring check, not a review of tone. A human must still read the report.
- Pseudonyms from a salted hash are not secure against an attacker who knows the salt and the list of accounts. Treat them as a courtesy, not a privacy guarantee.
- Pairs with `E` above 1 are counted and not listed, so a real but weak pattern, like the cadence-only pair above, can be missed.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
