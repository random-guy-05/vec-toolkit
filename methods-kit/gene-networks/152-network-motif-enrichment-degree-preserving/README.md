# Methods Kit 152 — Network motif enrichment against degree-preserving randomisation

**Area:** Gene regulatory networks · **Kind:** build · **Runtime:** ~1.5 s · **Dependencies:** NumPy

A network motif is a small wiring pattern, such as the feed-forward loop, that appears more often than in comparable random networks. Whether a pattern is "enriched" depends almost entirely on what counts as comparable. This item counts three directed patterns exactly, builds the standard degree-preserving null by edge swaps, and shows on synthetic networks that hubs alone can make feed-forward loops look highly enriched against a naive null.

**Background:** Network motifs, Milo, Shen-Orr, Itzkovitz, Kashtan, Chklovskii & Alon, Science 2002; degree-preserving edge-swap randomisation, Maslov & Sneppen, Science 2002. A minimal NumPy implementation of those ideas.

## Where it helps
- Asking whether an inferred regulatory network (from SCENIC-style analysis, ChIP data or a curated database) contains more feed-forward or feedback loops than its degree sequence predicts.
- Comparing motif content between networks inferred for two lineages or stages.
- Testing any network statistic (clustering, reciprocity, path lengths) against a null that keeps hubs as hubs.

## How it works
For a directed 0/1 adjacency matrix A without self-loops:
- feed-forward loops (i→j, j→k, i→k on distinct genes) = sum((A A) ∘ A);
- feedback 3-cycles = trace(A³) / 3;
- mutual pairs = sum(A ∘ Aᵀ) / 2.

The degree-preserving null repeatedly picks two edges a→b and c→d and rewires them to a→d and c→b, skipping swaps that would create a self-loop or a duplicate edge. Every gene keeps its in-degree and out-degree. Ten swaps per edge is a common choice. The Erdős–Rényi null keeps only the number of genes and edges. The enrichment is z = (observed − null mean) / null standard deviation over the ensemble.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/gene-networks/152-network-motif-enrichment-degree-preserving/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "152-network-motif-enrichment-degree-preserving",
      "seed": 7,
      "genes": 50,
      "edges": 210,
      "random_networks_per_null": 100,
      "planted_ffl": {
        "max_out_degree": 9,
        "ffl": {
          "observed": 111,
          "z_degree_preserving": 4.69,
          "z_erdos_renyi": 3.99,
          "null_mean_degree_preserving": 82.36
        },
        "cycle3_z_degree_preserving": 1.23,
        "mutual_z_degree_preserving": -1.78
      },
      "hubs_no_motif": {
        "max_out_degree": 20,
        "ffl": {
          "observed": 318,
          "z_degree_preserving": 0.82,
          "z_erdos_renyi": 30.46,
          "null_mean_degree_preserving": 303.53
        },
        "cycle3_z_degree_preserving": 0.71,
        "mutual_z_degree_preserving": 0.29
      },
      "random_graph": {
        "max_out_degree": 9,
        "ffl": {
          "observed": 70,
          "z_degree_preserving": -0.68,
          "z_erdos_renyi": -0.23,
          "null_mean_degree_preserving": 75.06
        },
        "cycle3_z_degree_preserving": 0.95,
        "mutual_z_degree_preserving": -0.48
      },
      "fraction_of_edges_unchanged_after_shuffle": 0.138
    }

</details>

## Reading the result
Three 50-gene networks with about 210 edges are compared against 100 random networks per null.

- **Planted loops**: 35 feed-forward loops planted on random background edges. The network has 111 loops against a degree-preserving null mean of 82.36, z = 4.69 (3.99 against the Erdős–Rényi null). The patterns that were not planted are not enriched (3-cycles z = 1.23, mutual pairs z = −1.78).
- **Hubs, no motif**: four genes act as hub regulators and hub targets (maximum out-degree 20), and nothing is planted. The network has 318 loops: against the Erdős–Rényi null that is z = 30.46, but against the degree-preserving null (mean 303.53) only z = 0.82. The degree sequence explains the excess.
- **Plain random graph**: z = −0.68 and −0.23, as expected.

After one shuffle only 0.138 of the original edges remain, so ten swaps per edge mix the network well.

## Use it in your own project
`motif_counts(A)` takes a (genes, genes) 0/1 integer array with zero diagonal (row = regulator, column = target). `enrichment(A, rng, n_random, null="degree"|"er")` returns observed counts, null mean, null SD and z for each motif; `degree_preserving_shuffle(A, rng, swaps_per_edge)` gives one null network you can use for any other statistic. Binarise a weighted inferred network first (for example the top edges per target). For four-node motifs or large networks, use dedicated software such as FANMOD, mfinder or igraph's motif functions.

## Limits
- Only three three-node patterns; four-node motifs such as the bi-fan need more counting code.
- z-scores assume a roughly normal null; with small counts, report the empirical p-value (fraction of null networks at least as extreme) instead.
- Inferred networks have their own biases (for example, inference methods may create or miss triangles), so enrichment in an inferred network is not the same as enrichment in the true network.
- Planted loops raise the degrees of the genes they use, so the degree-preserving null absorbs part of a real enrichment; z-scores here are conservative.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
