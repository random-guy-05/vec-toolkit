# Toolkit 042 — Overlap metrics on a k/n lattice: ties, a decodable truth-set size, and one-flip probes

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

A gene-overlap metric of the form `|called ∩ truth| / |truth|` only takes values k/n. A public board of such scores reveals n, produces many exact ties, and lets a participant learn one gene's membership per submission. This item demonstrates all three and shows what a continuous replacement does and does not fix.

## Why it matters for the next edition
Perturbation tasks often score a differential-expression overlap, and per-metric skills are shown on a public board. A lattice score has coarse resolution at the top of the board (ties between teams) and leaks structure about the hidden set. This is a general design class; the item does not say anything about the live scorer.

## What the tool does
- `lattice_score(called, truth_set)`: recall of the truth set, a multiple of 1/n.
- `weighted_score(called, truth_set, weights)`: continuous alternative, effect-size-weighted recall.
- `decode_lattice_n(scores, decimals, n_max=1000)`: smallest n such that every reported score is within rounding of some k/n. This is the "board decode".
- `tie_fraction(scores)`: share of team pairs with identical scores.
- `run_demo(seed)`: 30 synthetic teams with a random hit rate of 20–70% plus 150 false calls each, board values rounded to 4 decimals; then a one-flip probe: add a known member or non-member gene to a base call set and read the score change.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/042-lattice-metric-ties-and-reveals/tool.py --seed 7

## Reference output (seed 7)
    {
      "true_truth_set_size": 115,
      "decoded_truth_set_size_from_board": 115,
      "reported_decimals": 4,
      "distinct_values_possible": 116,
      "tied_pair_fraction": {
        "lattice_k_over_n": 0.0184,
        "effect_weighted": 0.0
      },
      "top5_has_tie": true,
      "one_flip_probe": {
        "delta_adding_member": 0.008696,
        "delta_adding_nonmember": 0.0,
        "one_over_n": 0.008696
      },
      "note": "a continuous metric removes ties but a one-flip probe still reveals membership (and now effect size); limit reveals to stop probing"
    }

## Reading the result
- `decoded_truth_set_size_from_board` is 115, equal to the true size, using only the 30 rounded board values.
- The lattice metric has `tied_pair_fraction` 0.0184 (about 1 pair in 54), and the top 5 contain a tie (`top5_has_tie` true). The effect-weighted version has 0.0 ties.
- One flip: adding a true member moves the score by 0.008696 = 1/115; adding a non-member moves it by 0.0. A participant who can resubmit learns one membership bit per upload.
- The weighted metric removes ties but does not stop the probe; the delta now also reveals the gene's weight.

Mitigation for organisers: where tie-breaking matters, prefer a metric with more resolution (weights, ranks, or a smoothed overlap), and limit the number of reveals per account (see item 046) rather than relying on the metric's coarseness. If a lattice metric stays, treat a published n as public information.

## Use it on your own scorer / predictions
    from tool import decode_lattice_n, tie_fraction
    n = decode_lattice_n(board_scores_as_fractions, decimals=4)
    ties = tie_fraction(board_scores_as_fractions)
Pass the public per-metric column (as fractions in [0, 1]). A returned `n` far below `n_max` means the metric lives on a lattice. `None` means no lattice was found up to `n_max`.

## Limits
- Decoding assumes the metric is exactly k/n and reported with a known number of decimals; with weights, composites, or heavy rounding, nothing may decode, or a spurious small n may.
- The smallest n found can be a divisor of the real one when all observed k share a factor; with few scores this ambiguity is real.
- Teams are simulated with independent hits; real boards have correlated calls and more ties.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
