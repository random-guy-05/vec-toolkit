# Methods Kit 167 — Neutral clonal drift and clone-size distributions

**Area:** Developmental models · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

When equipotent progenitors divide and are lost at balanced rates, labelled clones do not settle at a typical size: most disappear while the survivors keep growing, and their sizes follow a universal shape. This item simulates two toy models of that neutral drift exactly, a critical birth–death process of progenitors and a Moran process of stem cells on a ring (a crypt niche), and checks them against their closed forms.

**Background:** Neutral drift of equipotent progenitors in clonal lineage tracing; Clayton et al., Nature 2007 (epidermis, single-progenitor model); Lopez-Garcia et al., Science 2010 and Snippert et al., Cell 2010 (intestinal crypt stem cells); reviewed by Klein & Simons, Development 2011. The Moran process is from Moran, Proceedings of the Cambridge Philosophical Society, 1958. This is a minimal NumPy implementation of the ideas, not of any published software.

## Where it helps
Interpreting clone-size data from inducible Cre lineage tracing (confetti and similar reporters) in skin, gut, germline or embryonic tissues: falling clone numbers, linearly growing average survivor size and a scaling (exponential-like) size distribution are the signatures of neutral competition, whereas a fixed size or a peaked distribution points to deterministic or hierarchical behaviour. The same simulator gives the null model against which a mutant clone's advantage can be measured, and the Moran ring gives the expected time to monoclonality of a small stem-cell pool.

## How it works
**Critical birth–death.** A progenitor divides into two progenitors at rate r and is lost (by differentiation or death) at rate r. With `x = r t` and one founder:

- `P(extinct) = x / (1 + x)`, `P(n) = x^(n-1) / (1 + x)^(n+1)` for `n >= 1`;
- the mean over all clones stays 1 (neutral), the mean over survivors is `1 + x`, and the coefficient of variation of survivor sizes is `sqrt(x / (1 + x)) -> 1`, the value for an exponential distribution.

The simulation is the exact Gillespie algorithm: a clone of size n waits `Exp(2 r n)` and then gains or loses one cell with probability 1/2. There is no time step, so there is no stability condition; clones are advanced together in NumPy and their sizes are recorded at each observation time.

**Moran ring.** N stem cells sit on a ring with distinct labels. At each event one random cell is replaced by a copy of a random ring neighbour. The number of labels in a crypt can only fall, the expected fraction carrying any label stays constant (a martingale), so each label ends up fixed with probability 1/N.

## Run

From the repository root, install NumPy and run the example.

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/167-neutral-clonal-drift/tool.py --seed 7
```

## Reference output (seed 7)

    {
      "item": "167-neutral-clonal-drift",
      "seed": 7,
      "clones": 20000,
      "division_rate_r": 1.0,
      "loss_rate": 1.0,
      "critical_birth_death": {
        "rt=1": {
          "surviving_fraction": 0.4993,
          "surviving_fraction_theory": 0.5,
          "mean_surviving_size": 1.9988,
          "mean_surviving_size_theory": 2.0,
          "mean_size_all_clones": 0.998,
          "max_abs_pmf_error": 0.0022,
          "cv_surviving_sizes": 0.7172,
          "cv_surviving_sizes_theory": 0.7071
        },
        "rt=2": {
          "surviving_fraction": 0.3316,
          "surviving_fraction_theory": 0.3333,
          "mean_surviving_size": 2.9938,
          "mean_surviving_size_theory": 3.0,
          "mean_size_all_clones": 0.9926,
          "max_abs_pmf_error": 0.0018,
          "cv_surviving_sizes": 0.8206,
          "cv_surviving_sizes_theory": 0.8165
        },
        "rt=5": {
          "surviving_fraction": 0.1635,
          "surviving_fraction_theory": 0.1667,
          "mean_surviving_size": 6.0171,
          "mean_surviving_size_theory": 6.0,
          "mean_size_all_clones": 0.9838,
          "max_abs_pmf_error": 0.0032,
          "cv_surviving_sizes": 0.9164,
          "cv_surviving_sizes_theory": 0.9129
        },
        "rt=10": {
          "surviving_fraction": 0.0906,
          "surviving_fraction_theory": 0.0909,
          "mean_surviving_size": 11.1065,
          "mean_surviving_size_theory": 11.0,
          "mean_size_all_clones": 1.0068,
          "max_abs_pmf_error": 0.0007,
          "cv_surviving_sizes": 0.9726,
          "cv_surviving_sizes_theory": 0.9535
        },
        "rt=20": {
          "surviving_fraction": 0.0479,
          "surviving_fraction_theory": 0.0476,
          "mean_surviving_size": 21.882,
          "mean_surviving_size_theory": 21.0,
          "mean_size_all_clones": 1.0481,
          "max_abs_pmf_error": 0.0006,
          "cv_surviving_sizes": 1.0314,
          "cv_surviving_sizes_theory": 0.9759
        }
      },
      "moran_ring_crypts": {
        "crypts": 4000,
        "stem_cells_per_crypt": 8,
        "trace_by_replacements_per_stem_cell": {
          "0": {
            "mean_clones": 8.0,
            "fraction_monoclonal": 0.0,
            "mean_fraction_label0": 0.125
          },
          "5": {
            "mean_clones": 1.986,
            "fraction_monoclonal": 0.186,
            "mean_fraction_label0": 0.1202
          },
          "10": {
            "mean_clones": 1.413,
            "fraction_monoclonal": 0.597,
            "mean_fraction_label0": 0.1196
          },
          "20": {
            "mean_clones": 1.08,
            "fraction_monoclonal": 0.92,
            "mean_fraction_label0": 0.1171
          },
          "40": {
            "mean_clones": 1.004,
            "fraction_monoclonal": 0.996,
            "mean_fraction_label0": 0.117
          }
        },
        "all_monoclonal_after_replacements_per_stem_cell": 80.0,
        "winning_label_counts": [
          468,
          498,
          523,
          507,
          537,
          475,
          515,
          477
        ],
        "fixation_probability_label0": 0.117,
        "binomial_se": 0.0051,
        "theory_1_over_N": 0.125
      }
    }

## Reading the result
With 20,000 single-cell clones and r = 1, the surviving fraction follows 1/(1 + rt): 0.4993 at rt = 1 (theory 0.5), 0.0906 at rt = 10 (0.0909) and 0.0479 at rt = 20 (0.0476). The survivors grow linearly, with mean size 1.9988, 6.0171, 11.1065 and 21.882 against 2, 6, 11 and 21, while the mean over all clones stays near 1 (0.998 to 1.0481; at late times this average rests on the few large survivors, so it is noisier). The simulated size distribution differs from the closed form by at most 0.0032 in any size class. The coefficient of variation of survivor sizes rises from 0.7172 (theory 0.7071) towards 1, reaching 1.0314 at rt = 20 (theory 0.9759): the scaled sizes approach an exponential distribution. In 4,000 ring crypts of 8 stem cells the mean number of clones falls from 8 to 1.986 after 5 replacements per stem cell, 1.413 after 10 and 1.08 after 20; 59.7% of crypts are monoclonal after 10 and all are after 80. The winning labels are spread evenly (468 to 537 of 4,000 crypts each); label 0 wins in 0.117 of crypts (binomial SE 0.0051) against the neutral value 1/8 = 0.125, a gap of 1.6 standard errors. Its mean share moves from 0.125 to 0.1202, 0.1196 and 0.1171 at 5, 10 and 20 replacements, ending at the fixation fraction: the expected share is constant (a martingale) and these deviations are sampling noise of the same size.

## Use it in your own project
- `simulate_clones(rng, n_clones, r, obs_times, n0=1)` returns an `(len(obs_times), n_clones)` array of clone sizes. To fit real data, compare the observed surviving fraction and mean survivor size over time to `1/(1 + r t)` and `1 + r t` (scaled by your labelling density), or fit `r` by maximising the likelihood under `clone_size_pmf(n, x)`.
- Add a differentiated compartment (cells that are counted but do not divide) or an asymmetric division channel to move toward the full single-progenitor model; the generating-function results in the Klein & Simons review give the matching closed forms.
- `moran_ring(rng, n_crypts, n_stem, max_events, record_every)` returns the final labels and a trace of clone number, monoclonal fraction and label-0 fraction. Replace the neighbour rule to compare a well-mixed niche with a ring.
- For large or spatial tissues, a dedicated agent-based simulator (for example a cellular Potts or vertex framework) is more appropriate than this array code.

## Limits
Toy models: no differentiated cells in the clone count, no fitness differences, no spatial packing beyond the ring, no labelling inefficiency or clone merging. Real clone data include merged clones and a detection threshold, and a neutral-looking distribution does not rule out other mechanisms that produce the same scaling.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
