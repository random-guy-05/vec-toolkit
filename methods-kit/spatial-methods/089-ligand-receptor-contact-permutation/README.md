# Methods Kit 089 — Ligand–receptor co-expression scores with a label-permutation null

**Area:** spatial-methods · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Cell–cell communication analyses score a ligand in one cell type against its receptor in another and ask whether the score is higher than chance. This item scores ligand x receptor only over cells that are in contact, tests it with the classic cell-type label permutation, and shows the failure mode of that null in tissue where types occupy separate regions, together with an expression-permutation null that keeps the contact structure fixed. All ligand and receptor names are invented.

**Background:** Ligand–receptor scoring with a cell-type label permutation, CellPhoneDB (Vento-Tormo et al., Nature 2018; Efremova et al., Nature Protocols 2020), also available in squidpy (Palla et al., Nature Methods 2022); restricting scores to spatial neighbours as in Giotto (Dries et al., Genome Biology 2021). A minimal NumPy implementation of these ideas, without a curated interaction database.

## Where it helps
Spatial data with cell-type labels where you want candidate signalling between neighbouring types: a signalling centre and its responding tissue, a niche and its stem cells, mesoderm and endoderm in an embryo. Restricting to contacts removes pairs of types that express ligand and receptor but never meet. In a model of development, contact scores are a way to check that a simulated tissue places signal-sending and signal-receiving cells next to each other.

## How it works
Build a contact graph (here all ordered cell pairs within radius r). For ligand L, receptor R, sender type a and receiver type b,

    score(a, b) = mean over edges (i -> j) with type(i) = a, type(j) = b of L_i * R_j

and the expression-only score for comparison is mean(L in a) x mean(R in b), with no geometry.

Two nulls, each giving p = (1 + #{null >= observed}) / (n_perm + 1):
- **Label permutation** (CellPhoneDB style): shuffle type labels over cells; expression and graph fixed. It assumes labels are exchangeable over the graph. When types occupy separate regions, shuffled labels create many more a-b contacts than exist, so the null mean is averaged over more edges, its spread is too narrow and the test rejects too often.
- **Expression permutation:** shuffle each cell's (L, R) profile over cells; types and graph fixed, so every permutation has exactly the observed number of a-b contacts. It asks whether these contacts carry unusually high L x R given the tissue layout.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/spatial-methods/089-ligand-receptor-contact-permutation/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "089-ligand-receptor-contact-permutation",
      "seed": 7,
      "n_cells": 1500,
      "radius": 0.05,
      "n_edges_directed": 17084,
      "n_permutations": 199,
      "L1->R1_type0_to_type1": {
        "edges_a_to_b": 152,
        "contact_score": 18.115,
        "contact_p_expression_null": 0.005,
        "contact_p_label_null": 0.005,
        "expression_only_p": 0.005
      },
      "L2->R2_type0_to_type3": {
        "edges_a_to_b": 0,
        "contact_score": 0.0,
        "contact_p_expression_null": 1.0,
        "contact_p_label_null": 1.0,
        "expression_only_p": 0.005
      },
      "L3->R3_type1_to_type2": {
        "edges_a_to_b": 162,
        "contact_score": 14.184,
        "contact_p_expression_null": 0.06,
        "contact_p_label_null": 0.005,
        "expression_only_p": 0.575
      },
      "L4->R4_type0_to_type1": {
        "edges_a_to_b": 152,
        "contact_score": 20.23,
        "contact_p_expression_null": 0.005,
        "contact_p_label_null": 0.005,
        "expression_only_p": 0.005
      },
      "null_pairs_types_in_strips": {
        "n_tests": 120,
        "fraction_p_below_0.05_expression_null": 0.05,
        "fraction_p_below_0.05_label_null": 0.167,
        "smallest_possible_p": 0.005
      }
    }

## Reading the result
The tissue has four types in vertical strips (type 0 leftmost, type 3 rightmost), 1,500 cells and 17,084 directed contacts.
- **L1->R1, type 0 to type 1 (adjacent strips, both up-regulated):** 152 contacts, p = 0.005 (the minimum with 199 permutations) under every test.
- **L2->R2, type 0 to type 3 (both up-regulated, never in contact):** the expression-only score calls it (p = 0.005); the contact score correctly does not, since there are 0 contacts (p = 1.0).
- **L3->R3 (raised in every type):** expression-only p = 0.575 and expression-null contact p = 0.06, so no type specificity; the label null gives p = 0.005, a false call from the inflation described above.
- **L4->R4 (raised in a region, x < 0.35, that covers type 0 and part of type 1):** called by every test (p = 0.005). None of these scores can tell a regional effect from a type-pair effect; check expression maps.
- **12 null pairs over 120 type-pair tests:** the expression null rejects 0.05 at level 0.05, the label null 0.167.

## Use it in your own project
- `radius_edges(coords, r)` builds the directed contact list (any neighbour graph works: kNN, Delaunay, segmentation contacts).
- `contact_scores(L, R, types, src, dst, n_types, stat="mean"|"sum")`: `L`, `R` `(n_cells, n_pairs)` ligand and receptor expression (one column per pair, normalised), `types` integer labels. Returns `(n_types, n_types, n_pairs)` scores and contact counts.
- `permutation_pvalues(..., n_perm, rng, null="expression"|"labels", contact=True)` returns observed scores and one-sided p-values.

For heteromeric receptors use the minimum (or geometric mean) of the subunits as R. Correct p-values across pairs and type pairs (Benjamini–Hochberg), and require a minimum number of contacts. For production use CellPhoneDB, squidpy `ligrec`, COMMOT or Giotto with a curated database.

## Limits
Co-expression is not communication: it ignores protein levels, secretion range, and whether the pathway is active. Spatially structured expression unrelated to type (as in L4) is not separated from type-pair effects. The contact radius is a choice; item 090 replaces it with distance weights.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
