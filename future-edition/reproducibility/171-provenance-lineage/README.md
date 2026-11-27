# Toolkit 171 — Provenance lineage: link steps by file hash and prove what a submission depends on

**Area:** Agent-track reproducibility and engineering · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

"Did the held-out file influence the submission?" cannot be answered from a folder listing, because names get reused and a held-out file used only for tuning leaves no trace in the final array. Linking steps by content hash gives a graph that can be searched.

## Why it matters for the next edition
Agent pipelines for the heart, embryo or perturbation tasks have steps such as normalise, fit, tune and predict, and an agent may read a validation file in a tuning step and mention it nowhere. A lineage graph from the submission back to its raw inputs shows whether a forbidden artefact is upstream, names the chain of steps, and distinguishes a diagnostic step that reads it (allowed, not upstream) from one that feeds the prediction.

## What the tool does
Each step is `{name, inputs: [sha256], outputs: [sha256]}`. `build_graph(steps)` maps every output hash to the step that produced it and records parents of each step (the producers of its inputs); a hash with two producers is reported as `multiple_producers`.

- `lineage(g, artefact)`: all upstream steps and artefacts.
- `dependency_path(g, target, source)`: the shortest artefact chain from a source to a target, and `describe_path` turns it into `a -[step]-> b` hops.
- `impacted(g, artefact)`: downstream steps and outputs, i.e. what to rebuild when an artefact changes.
- `topo_order(g)` (Kahn's algorithm, with the steps that cannot be ordered), `steps_on_cycles(g)` and orphan detection (inputs not produced by any step and not declared raw).
- `audit(g, raw, forbidden, final)` combines these.

The demo writes real files, hashes them, and builds a six-step pipeline in which `tune_alpha` reads a held-out probe file.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/reproducibility/171-provenance-lineage/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "leaky_pipeline": {
        "topological_order": [
          "normalise",
          "fit",
          "tune_alpha",
          "predict",
          "qc",
          "write_submission"
        ],
        "lineage_steps": [
          "fit",
          "normalise",
          "predict",
          "tune_alpha",
          "write_submission"
        ],
        "forbidden_in_lineage": [
          "heldout_probe"
        ],
        "forbidden_paths": {
          "heldout_probe": [
            "heldout_probe -[tune_alpha]-> tuned_alpha",
            "tuned_alpha -[predict]-> pred",
            "pred -[write_submission]-> submission"
          ]
        }
      },
      "clean_pipeline": {
        "forbidden_in_lineage": [],
        "lineage_steps": [
          "fit",
          "normalise",
          "predict",
          "write_submission"
        ]
      },
      "rebuild_if_external_ref_changes": [
        "fit",
        "normalise",
        "predict",
        "qc",
        "tune_alpha",
        "write_submission"
      ],
      "with_feedback_loop": {
        "steps_on_cycles": [
          "bad_feedback",
          "fit",
          "normalise",
          "predict",
          "tune_alpha",
          "write_submission"
        ],
        "unorderable_steps": [
          "bad_feedback",
          "fit",
          "normalise",
          "predict",
          "qc",
          "tune_alpha",
          "write_submission"
        ]
      },
      "heldout_not_declared_raw": {
        "orphan_inputs": [
          "heldout_probe"
        ]
      },
      "two_steps_write_model": {
        "problems": [
          [
            "multiple_producers",
            [
              "fit",
              "fit_v2"
            ]
          ]
        ]
      }
    }

## Reading the result
- In the leaky pipeline the submission's lineage contains five of the six steps (`qc` is not upstream, although it also reads the held-out file). `forbidden_in_lineage` is `["heldout_probe"]`, and the path is three hops: `heldout_probe -[tune_alpha]-> tuned_alpha`, `tuned_alpha -[predict]-> pred`, `pred -[write_submission]-> submission`.
- Dropping the tuning step gives `forbidden_in_lineage: []` and lineage `fit, normalise, predict, write_submission`.
- If `external_ref` changes, six steps must be rebuilt, including `qc`.
- Adding a step that writes feedback into `normalise` creates a cycle: six steps are on the cycle and seven cannot be ordered (the extra one is `qc`, which sits downstream).
- Without declaring the held-out file as raw, it appears as an `orphan_inputs` entry. Two steps that write the same `model` hash are reported as `multiple_producers` (`fit`, `fit_v2`).

## Use it on your own predictions
    from tool import sha, build_graph, audit, describe_path
    steps = [{"name": "normalise", "inputs": [sha("train.npy")], "outputs": [sha("norm.npy")]}, ...]
    g = build_graph(steps)
    a = audit(g, raw={sha("train.npy")}, forbidden={"heldout": sha("heldout.npy")}, final=sha("submission.npz"))
    a["forbidden_in_lineage"], a["forbidden_paths"]
Record the hashes where each step runs (for example with the manifest of item 163) and assemble `steps` from those records.

## Limits
- The graph is only as complete as the recording. A step that reads a file without logging it is invisible.
- Matching is by exact content hash: a forbidden file that was re-saved, subsetted, transformed or copied into another array has a different hash and is not found. Use item 176 for text mentions.
- Lineage says a file is upstream, not how much it influenced the result.
- Hash-based nodes cannot distinguish two files with identical bytes.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
