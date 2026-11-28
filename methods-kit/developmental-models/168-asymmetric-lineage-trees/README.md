# Methods Kit 168 — Lineage trees with asymmetric divisions and timed fate commitment

**Area:** Developmental models · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

Simulate stem-cell lineage trees with symmetric and asymmetric divisions, then compare population summaries with branching-process calculations. A timed fate model relates between-clone composition variance to a commitment generation.

**Background** Galton–Watson branching process calculations follow Harris, The Theory of Branching Processes (Springer, 1963). Developmental lineage interpretation follows Kretzschmar & Watt, Cell (2012).

## Where it helps

Use the growth and extinction model to interpret clone-size and fate distributions from lineage tracing. It makes clear how a steady population average can coexist with the loss of individual lineages.

## How it works

A stem cell leaves two, one or zero stem descendants with probabilities pₛₛ, pₐₛ and p_dd. The growth factor is 2pₛₛ+pₐₛ. The extinction probability iterates the offspring generating function. If descendants commit independently at generation c, clone fate fractions have variance p(1−p)/2ᶜ.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/168-asymmetric-lineage-trees/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "168-asymmetric-lineage-trees",
      "seed": 7,
      "stem_division_modes_20000_lineages": {
        "expanding_0.4_0.4_0.2": {
          "mean_stem_after_10": 6.245,
          "theory": 6.192,
          "fraction_lineages_without_stem_cells": 0.4748,
          "theory_loss_probability": 0.4764,
          "mean_differentiated_after_10": 20.851,
          "theory_differentiated": 20.767
        },
        "balanced_0.2_0.6_0.2": {
          "mean_stem_after_10": 1.01,
          "theory": 1.0,
          "fraction_lineages_without_stem_cells": 0.6929,
          "theory_loss_probability": 0.6926,
          "mean_differentiated_after_10": 10.066,
          "theory_differentiated": 10.0
        },
        "depleting_0.1_0.6_0.3": {
          "mean_stem_after_10": 0.11,
          "theory": 0.107,
          "fraction_lineages_without_stem_cells": 0.9304,
          "theory_loss_probability": 0.9328,
          "mean_differentiated_after_10": 5.389,
          "theory_differentiated": 5.356
        },
        "pure_asymmetric_0_1_0": {
          "mean_stem_after_10": 1.0,
          "theory": 1.0,
          "fraction_lineages_without_stem_cells": 0.0,
          "theory_loss_probability": 0.0,
          "mean_differentiated_after_10": 10.0,
          "theory_differentiated": 10.0
        }
      },
      "example_balanced_tree_4_generations": {
        "newick": "((((D,D)S,(S,S)S)S,D)S,(((S,S)S,(D,D)S)S,D)S)S;",
        "leaf_counts": {
          "D": 6,
          "S": 4
        },
        "leaf_counts_parsed_from_newick": {
          "D": 6,
          "S": 4
        }
      },
      "timer_k=5": {
        "terminal_cells": 32,
        "theory_2_pow_k": 32,
        "depth": 5
      },
      "stochastic_commitment_4000_trees": {
        "q=0.55": {
          "mean_terminal_cells": 5.494,
          "theory_q_over_2q_minus_1": 5.5,
          "sd_terminal_cells": 16.177,
          "max_terminal_cells": 408
        },
        "q=0.6": {
          "mean_terminal_cells": 2.942,
          "theory_q_over_2q_minus_1": 3.0,
          "sd_terminal_cells": 5.476,
          "max_terminal_cells": 91
        },
        "q=0.75": {
          "mean_terminal_cells": 1.51,
          "theory_q_over_2q_minus_1": 1.5,
          "sd_terminal_cells": 1.241,
          "max_terminal_cells": 14
        },
        "q=0.9": {
          "mean_terminal_cells": 1.127,
          "theory_q_over_2q_minus_1": 1.125,
          "sd_terminal_cells": 0.429,
          "max_terminal_cells": 7
        }
      },
      "timed_fate_choice_p=0.3_clones_of_256": {
        "decided_at_generation_1": {
          "distinct_fractions": 3,
          "all_multiples_of_2^-c": true,
          "variance": 0.10436,
          "theory_p(1-p)/2^c": 0.105,
          "estimated_c": 1.03
        },
        "decided_at_generation_3": {
          "distinct_fractions": 8,
          "all_multiples_of_2^-c": true,
          "variance": 0.0272,
          "theory_p(1-p)/2^c": 0.02625,
          "estimated_c": 2.95
        },
        "decided_at_generation_5": {
          "distinct_fractions": 19,
          "all_multiples_of_2^-c": true,
          "variance": 0.00643,
          "theory_p(1-p)/2^c": 0.00656,
          "estimated_c": 5.03
        },
        "decided_at_generation_8": {
          "distinct_fractions": 48,
          "all_multiples_of_2^-c": true,
          "variance": 0.00081,
          "theory_p(1-p)/2^c": 0.00082,
          "estimated_c": 8.03
        }
      }
    }

## Reading the result

The simulated stem and differentiated counts approach the predicted means. The balanced population can retain its mean while many initial stem lineages disappear, and the timed-fate calculation approximately recovers the planted generation.

## Use it in your own project

Call stem_tree for an explicit clone and newick for its export. Use stem_counts to generate many clones without keeping a tree. Pass clone fate fractions from matched endpoints to estimate_commitment_generation and compare with a simulation that reproduces your sampling design. Biopython's Bio.Phylo can exchange and visualize larger Newick trees.

## Limits

Divisions are synchronous and clonal states are inherited without switching. Independent clones and complete observation are assumptions. Growth heterogeneity, missing cells and unequal mature clone sizes can alter the variance.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
