# Toolkit 200 — A newcomer FAQ where every answer is a runnable check

**Area:** onboarding · **Kind:** teach · **Runtime:** <1 s · **Dependencies:** NumPy

First-week questions tend to be the same every year: does cell order matter, does gene order matter, what about depth, why is a perfect model not at distance zero. Answers in a forum thread are easy to misremember. Here each answer comes with a small synthetic experiment whose numbers support it, and an `answer_holds` flag that tests the property the answer claims.

## Why it matters for the next edition
These questions come up on every task type: count matrices for temporal and perturbation tasks, coordinate tables for 3D tasks, and local scoring for all of them. A runnable answer can be checked, rerun with another seed, and adapted to your own arrays. Questions about rules, deadlines, file formats, cell limits and quotas are deliberately not answered here. The organisers set those and can change them, so read the official site (virtualembryo.ai/challenge).

## What the tool does
Eight entries, each with a question, a short answer, evidence and a property check:

| ID | Question | What the check shows |
|---|---|---|
| Q1 | Does the order of cells matter? | a population distance is unchanged when rows are permuted together; shuffling coordinates alone destroys a spatial gene pattern |
| Q2 | Must gene columns be in the same order? | unnoticed column shuffling inflates the distance; `align_genes` by name restores it and raises on a missing gene |
| Q3 | Does extra depth matter? | an exact ×2 scaling leaves log-CPM unchanged; real ×2 depth (new Poisson draws) shifts raw and normalised profiles and fills in zeros |
| Q4 | Why is a perfect model not at distance zero? | `E[d²] = σ² (1/n_pred + 1/n_truth)` for a mean-based distance, against simulation |
| Q5 | How many cells to see a rare type reliably? | exact binomial tail: smallest n with P(at least m cells) ≥ 0.95, against Monte Carlo |
| Q6 | Do rotations and shifts matter? | pairwise-distance quantiles are unchanged; voxel overlap in a fixed frame collapses |
| Q7 | Why does my local score change every run? | same seed gives the same score; 20 seeds give a spread |
| Q8 | Is mean of log the same as log of mean? | Jensen's inequality: mean of `log1p(x)` ≤ `log1p(mean x)` for every gene |

The distances are toy distances, not the challenge's metrics (see veckit for those). `--question Q5` runs a single entry.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/onboarding/200-faq-runnable-answers/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "n_questions": 8,
      "all_answers_hold": true,
      "faq": [
        {
          "id": "Q1",
          "question": "Does the order of cells (rows) in my prediction matter?",
          "answer": "Not for comparisons of whole populations, which ignore row order. It matters a lot that each row's expression and coordinates stay together: shuffle one without the other and the spatial pattern is gone.",
          "evidence": {
            "toy_distance_original": 0.30556778,
            "toy_distance_rows_permuted_together": 0.30556778,
            "gene0_vs_x_correlation_paired": 0.8306,
            "gene0_vs_x_correlation_after_shuffling_xyz_only": 0.0534
          },
          "answer_holds": true,
          "see_also": []
        },
        {
          "id": "Q2",
          "question": "Do my gene columns have to be in the same order as the reference?",
          "answer": "Yes, unless the scorer matches by name. Never rely on position: align columns by gene name and fail loudly if a gene is missing.",
          "evidence": {
            "distance_same_order": 0.1031,
            "distance_columns_shuffled_unnoticed": 3.2083,
            "distance_after_align_by_name": 0.1031,
            "missing_gene_raises": true
          },
          "answer_holds": true,
          "see_also": [
            "io area (gene-panel harmonisation)"
          ]
        },
        {
          "id": "Q3",
          "question": "My cells have more counts per cell than the real data. Does that matter?",
          "answer": "Usually. Comparisons on raw counts move a lot. Per-cell normalisation removes an exact rescaling, but real extra depth also fills in zeros, so even normalised profiles shift. Match depth to the target when you can.",
          "evidence": {
            "exact_x2_scaling_changes_log_cpm": 0.0,
            "raw_log1p_distance": {
              "same_depth": 0.0194,
              "double_depth": 0.5076
            },
            "log_cpm_distance": {
              "same_depth": 0.0669,
              "double_depth": 0.311
            },
            "fraction_zero": {
              "truth": 0.3327,
              "double_depth": 0.2545
            }
          },
          "answer_holds": true,
          "see_also": []
        },
        {
          "id": "Q4",
          "question": "Why is a perfect model not at distance zero from the truth?",
          "answer": "Both the prediction and the truth are finite samples. For a mean-based distance the expected squared value is sigma^2 (1/n_pred + 1/n_truth); a bigger prediction cannot remove the truth's own share.",
          "evidence": {
            "200_vs_200": {
              "simulated_mean_sq": 0.009963,
              "closed_form": 0.01
            },
            "2000_vs_200": {
              "simulated_mean_sq": 0.005451,
              "closed_form": 0.0055
            },
            "2000_vs_2000": {
              "simulated_mean_sq": 0.001008,
              "closed_form": 0.001
            }
          },
          "answer_holds": true,
          "see_also": [
            "182 glossary: split-half ceiling"
          ]
        },
        {
          "id": "Q5",
          "question": "How many cells do I need before a rare cell type shows up reliably?",
          "answer": "More than m/p. For a 1% type and at least 10 cells with 95% probability, the binomial tail gives the number; m/p only gives about even odds.",
          "evidence": {
            "type_frequency": 0.01,
            "min_cells_wanted": 10,
            "confidence": 0.95,
            "cells_needed": 1568,
            "naive_m_over_p": 1000,
            "closed_form_P_at_n": 0.9502,
            "monte_carlo_P_at_n": 0.9503,
            "P_at_naive_n": 0.5427
          },
          "answer_holds": true,
          "see_also": [
            "193 mistakes: rare-type loss"
          ]
        },
        {
          "id": "Q6",
          "question": "Does it matter if my 3D coordinates are rotated or shifted?",
          "answer": "Shape summaries built from distances between cells do not change. Anything compared in a fixed frame (voxel occupancy, positions) does. Check which kind your metric is.",
          "evidence": {
            "pairwise_distance_quantiles_10_50_90": [
              97.59,
              208.17,
              383.78
            ],
            "after_rotation_and_shift": [
              97.59,
              208.17,
              383.78
            ],
            "fixed_frame_voxel_dice_vs_truth": {
              "original": 0.7044,
              "rotated_and_shifted": 0.0963
            }
          },
          "answer_holds": true,
          "see_also": [
            "geometry area (alignment, axis signs)",
            "195 anatomical axes"
          ]
        },
        {
          "id": "Q7",
          "question": "Why do I get a different local score every time I run my pipeline?",
          "answer": "Random subsampling and sampling steps. Fix the seed to make runs repeatable, then report the mean and spread over several seeds, and compare methods on the same seeds.",
          "evidence": {
            "same_seed_twice_identical": true,
            "toy_score_over_seeds": {
              "mean": 0.0897,
              "sd": 0.0175,
              "min": 0.0644,
              "max": 0.1263
            },
            "max_over_min": 1.961
          },
          "answer_holds": true,
          "see_also": [
            "statistics area (seed variance)"
          ]
        },
        {
          "id": "Q8",
          "question": "Is the mean of log-expression the same as the log of mean expression?",
          "answer": "No. Because log is concave, the mean of log1p(x) is always at most log1p(mean x) (Jensen's inequality). Say which one you average, especially when you mix or interpolate stages.",
          "evidence": {
            "genes": 40,
            "genes_where_mean_of_log_below_log_of_mean": 40,
            "gap_median": 0.1034,
            "gap_max": 0.1399
          },
          "answer_holds": true,
          "see_also": []
        }
      ],
      "not_answered_here_check_official_site": [
        "rules, eligibility and team policies",
        "deadlines and phase dates",
        "file formats, required fields and cell limits",
        "submission quotas and how scores are released",
        "the official metric definitions (see veckit)"
      ]
    }

## Reading the result
- All eight answers hold (`all_answers_hold: true`).
- **Q1**: the distance is 0.30556778 before and after permuting rows together. The gene-position correlation is 0.8306 when rows are paired and 0.0534 after shuffling coordinates alone.
- **Q2**: 0.1031 with matching columns, 3.2083 with shuffled columns, 0.1031 again after aligning by name.
- **Q3**: exact scaling changes log-CPM by 0.0. Real double depth raises the raw `log1p` distance from 0.0194 to 0.5076 and the log-CPM distance from 0.0669 to 0.311, and the zero fraction drops from 0.3327 to 0.2545.
- **Q4**: simulated mean squared distances of 0.009963, 0.005451 and 0.001008 match the closed forms 0.01, 0.0055 and 0.001. Making the prediction ten times larger (2000 against 200 truth cells) only takes the floor from 0.01 to 0.0055.
- **Q5**: to see at least 10 cells of a 1% type with 95% probability you need 1568 cells, not 1000; at 1000 cells the probability is only 0.5427. The Monte Carlo check gives 0.9503 against the exact 0.9502.
- **Q6**: pairwise-distance quantiles are identical (97.59, 208.17, 383.78) after a rotation and shift, but fixed-frame voxel Dice falls from 0.7044 to 0.0963.
- **Q7**: the same seed reproduces the score exactly; over 20 seeds the toy score has mean 0.0897, SD 0.0175, and the largest is 1.961 times the smallest.
- **Q8**: for all 40 genes the mean of log is below the log of the mean, by 0.1034 at the median.

## Use it on your own predictions
    from tool import align_genes, cells_needed, binom_tail, expected_sq_mean_distance, log_cpm
    X = align_genes(X, my_genes, reference_genes)   # raises KeyError if a gene is missing
    cells_needed(p=0.005, m=20)                     # cells for >= 20 of a 0.5% type, 95% of the time
    expected_sq_mean_distance(sigma2, n_pred, n_truth)
To add a question, append a dict with `id`, `question`, `answer`, `see_also`, `run` (takes a generator, returns a JSON-safe dict) and `holds` (returns a bool) to `FAQ`.

## Limits
- The answers are general. Whether a given official metric is, for example, invariant to rotation or to depth depends on its definition in veckit.
- Each check is one small synthetic case. It supports the answer; it does not prove it for every dataset.
- The rare-type calculation assumes cells are sampled independently; spatially clustered types in a cropped region behave differently.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
