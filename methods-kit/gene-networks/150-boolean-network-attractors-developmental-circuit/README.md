# Methods Kit 150 — Boolean-network attractors for a toy developmental circuit

**Area:** Gene regulatory networks · **Kind:** build · **Runtime:** <1 s · **Dependencies:** NumPy

A Boolean network treats each gene as ON or OFF and updates it with a logical rule of its regulators. Its attractors, the fixed points and cycles the dynamics settle into, are read as stable cell states, and their basins say how many starting states lead to each fate. This item finds every attractor and basin exactly for small circuits, under both synchronous and asynchronous updating, and applies it to an invented signal-biased fate choice.

**Background:** Random Boolean network models of gene regulation, Kauffman, Journal of Theoretical Biology 1969; asynchronous logical models, Thomas, Journal of Theoretical Biology 1973. A minimal NumPy implementation of those ideas.

## Where it helps
- Turning a hand-drawn regulatory circuit from the literature into a list of the cell states it can hold, and checking whether those match the cell types seen in scRNA-seq.
- Predicting which states a knockout removes or creates before simulating anything quantitative.
- Asking whether a transient signal is enough to commit a cell (memory) or whether the fate needs the signal to persist.

## How it works
States are N-bit integers (gene 0 is the lowest bit), so all 2^N states can be listed for N up to about 20.

- **Synchronous update**: every gene updates at once, so each state has exactly one successor. Walking from each unvisited state until it meets a visited one finds each cycle once and labels every state with the attractor it drains into (its basin).
- **Asynchronous update**: any single gene whose rule disagrees with its current value may flip. Each state can have several successors, and the attractors are the terminal strongly connected components of this graph (components with no edge leaving them), found with Tarjan's algorithm.

A state with f(x) = x is a fixed point under both schemes. Cycles can differ: synchronous updating can create cycles that exist only because genes switch in perfect lockstep, such as the both-ON/both-OFF flip-flop of two mutually repressing genes.

The demo circuit (genes invented) has a held input Sig; fate regulators Fa = (Sig or Fa) and not Fb, and Fb = (not Sig or Fb) and not Fa; markers Ma = Fa and Mb = Fb; and a negative loop Cy = Fb and not Dy, Dy = Cy that runs only in fate B.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/150-boolean-network-attractors-developmental-circuit/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "150-boolean-network-attractors-developmental-circuit",
      "seed": 7,
      "genes": [
        "Sig",
        "Fa",
        "Fb",
        "Ma",
        "Mb",
        "Cy",
        "Dy"
      ],
      "n_states": 128,
      "synchronous_attractors": [
        {
          "length": 4,
          "genes_on": [
            "Fb",
            "Mb"
          ],
          "genes_cycling": [
            "Cy",
            "Dy"
          ],
          "basin_fraction_of_all_states": 0.375,
          "basin_fraction_given_signal": 0.0,
          "basin_fraction_given_no_signal": 0.75
        },
        {
          "length": 1,
          "genes_on": [
            "Sig",
            "Fa",
            "Ma"
          ],
          "genes_cycling": [],
          "basin_fraction_of_all_states": 0.375,
          "basin_fraction_given_signal": 0.75,
          "basin_fraction_given_no_signal": 0.0
        },
        {
          "length": 1,
          "genes_on": [
            "Fa",
            "Ma"
          ],
          "genes_cycling": [],
          "basin_fraction_of_all_states": 0.125,
          "basin_fraction_given_signal": 0.0,
          "basin_fraction_given_no_signal": 0.25
        },
        {
          "length": 4,
          "genes_on": [
            "Sig",
            "Fb",
            "Mb"
          ],
          "genes_cycling": [
            "Cy",
            "Dy"
          ],
          "basin_fraction_of_all_states": 0.125,
          "basin_fraction_given_signal": 0.25,
          "basin_fraction_given_no_signal": 0.0
        }
      ],
      "asynchronous_attractors": [
        {
          "length": 4,
          "genes_on": [
            "Fb",
            "Mb"
          ],
          "genes_cycling": [
            "Cy",
            "Dy"
          ]
        },
        {
          "length": 1,
          "genes_on": [
            "Sig",
            "Fa",
            "Ma"
          ],
          "genes_cycling": []
        },
        {
          "length": 1,
          "genes_on": [
            "Fa",
            "Ma"
          ],
          "genes_cycling": []
        },
        {
          "length": 4,
          "genes_on": [
            "Sig",
            "Fb",
            "Mb"
          ],
          "genes_cycling": [
            "Cy",
            "Dy"
          ]
        }
      ],
      "fixed_points_same_in_both_schemes": true,
      "fraction_of_1000_random_cells_per_sync_attractor": [
        0.396,
        0.374,
        0.115,
        0.115
      ],
      "naive_cell_after_3_step_signal_pulse": {
        "Sig": 0,
        "Fa": 1,
        "Fb": 0,
        "Ma": 1,
        "Mb": 0,
        "Cy": 0,
        "Dy": 0
      },
      "naive_cell_without_signal": {
        "Sig": 0,
        "Fa": 0,
        "Fb": 1,
        "Ma": 0,
        "Mb": 1,
        "Cy": 0,
        "Dy": 1
      },
      "fb_knockout_sync_attractors": [
        {
          "length": 1,
          "genes_on": [],
          "genes_cycling": []
        },
        {
          "length": 1,
          "genes_on": [
            "Sig",
            "Fa",
            "Ma"
          ],
          "genes_cycling": []
        },
        {
          "length": 1,
          "genes_on": [
            "Fa",
            "Ma"
          ],
          "genes_cycling": []
        }
      ],
      "toggle_switch": {
        "sync_attractor_lengths": [
          2,
          1,
          1
        ],
        "async_attractor_lengths": [
          1,
          1
        ]
      }
    }

</details>

## Reading the result
The 7-gene circuit has 128 states and four synchronous attractors: for each value of the signal, a fate-A fixed point (Fa and Ma on) and a fate-B cycle of length 4 in which Fb and Mb stay on while Cy and Dy oscillate. Asynchronous updating finds the same four attractors, and the fixed points are the same in both schemes (true).

The basins show how the signal biases the choice. With the signal on, 0.75 of all states reach fate A and 0.25 reach fate B; with it off the split reverses (0.75 to B, 0.25 to A). The minority basin in each case is memory: cells that already had the other fate keep it. Of 1000 random starting cells the four attractors received 0.396, 0.374, 0.115 and 0.115, close to the basin fractions of 0.375, 0.375, 0.125 and 0.125.

A naive cell (all genes off) given a 3-step signal pulse ends with Fa and Ma on after the signal is gone; the same cell without the signal goes to fate B (Fb and Mb on, here caught at the Dy-on step of its oscillation). Knocking out Fb removes both oscillating attractors and leaves an all-off fixed point without signal, a state with no fate. The two-gene toggle has a 2-cycle plus two fixed points under synchronous updating, but only the two fixed points under asynchronous updating: the cycle is an artefact of lockstep updates.

## Use it in your own project
Build `BooleanNetwork(names, rules)` with `rules = {gene: lambda x: ...}` reading a dict of 0/1 values. `net.successor_table()` returns the synchronous successor of all 2^N states; `synchronous_attractors(succ)` returns (cycles, basin labels); `asynchronous_attractors(net)` returns terminal components; `net.knockout(gene, value)` clamps a gene. To relate attractors to data, binarise mean expression of each gene per cluster and compare with the attractor bit patterns. Beyond about 20 genes, exhaustive listing is too large; use dedicated tools such as BoolNet (R), PyBoolNet or MaBoSS, which use symbolic or stochastic methods.

## Limits
- Exhaustive enumeration grows as 2^N; this code is for circuits of up to roughly 15–20 genes.
- Boolean logic has no thresholds, timescales or graded levels; two genes that differ only in speed look the same.
- The asynchronous scheme here allows every single-gene flip; it says which states are reachable, not how likely each route is.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
