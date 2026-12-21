# Methods Kit 179 — Planar cell polarity by local feedback alignment

**Area:** Developmental models · **Kind:** teach · **Runtime:** < 1 s · **Dependencies:** NumPy

Model how local interactions align cell orientations in the plane of a tissue. A weak directional cue can align the resulting pattern to a shared axis.

**Background** A minimal angle-alignment model inspired by cell-polarity feedback in Amonlirdviman et al., Science (2005).

## Where it helps

Use measured cell polarity angles to ask whether the main signature is local coordination, alignment to an anatomical axis, or both. Simulations offer an interpretable check on these summaries.

## How it works

Each pair contributes a sine torque proportional to the difference in orientation. A global cue adds a sine term pointing toward the preferred direction. Alignment is the magnitude of the complex mean of unit direction vectors, with neighbour alignment measured by mean cosine of adjacent differences.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/developmental-models/179-planar-cell-polarity-feedback/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "seed": 7,
      "conditions": {
        "uncoupled": {
          "global_alignment": 0.72742,
          "cue_alignment": 0.71882,
          "neighbour_alignment": 0.51379
        },
        "local_alignment": {
          "global_alignment": 0.97805,
          "cue_alignment": 0.96589,
          "neighbour_alignment": 0.99977
        },
        "local_and_global": {
          "global_alignment": 0.99956,
          "cue_alignment": 0.99932,
          "neighbour_alignment": 1.0
        }
      }
    }

</details>

## Reading the result

Local coupling increases the neighbour alignment and overall coherence. The weak cue also makes the orientation agree more closely with its specified direction.

## Use it in your own project

Supply directed angles in radians on a regularly ordered ring to evolve. For a segmented tissue, replace the ring with an adjacency graph and compute one neighbour torque per shared edge. SciPy's solve_ivp can integrate coupled orientations on larger contact graphs.

## Limits

A ring omits realistic sheet geometry, molecular gradients and feedback delays. A directional marker has two distinct ends, while axial measurements require a different angular representation.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
