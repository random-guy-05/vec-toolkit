# Methods Kit 068 — Unbalanced optimal transport with growth rates between time points

**Area:** Trajectories, velocity and fate · **Kind:** build · **Runtime:** ~3 s · **Dependencies:** NumPy

Optimal transport links cells sampled at one time point to cells at the next by moving mass as cheaply as possible. If one state divides faster than another, balanced transport cannot represent it, because each ancestor must send out exactly its own mass. Unbalanced transport softens the marginal constraints, and the mass an ancestor ends up sending is an estimate of its growth. This item implements entropic unbalanced transport with a separate penalty on each side and shows which penalty setting recovers a planted growth difference.

**Background:** Entropic unbalanced optimal transport and its scaling algorithm, Chizat, Peyré, Schmitzer & Vialard, Mathematics of Computation 2018; applied to developmental time courses with growth in Waddington-OT, Schiebinger et al., Cell 2019. This is a minimal NumPy implementation of the idea, not the published software.

## Where it helps
- scRNA time courses (embryos, organoids, reprogramming) where cell numbers per state change between samples.
- Estimating relative proliferation of states from the data, or checking a signature-based growth prior (item 069) against the coupling.
- Building ancestor and descendant distributions across time points, for fate or lineage questions without barcodes.

## How it works
For ancestor masses `a`, descendant masses `b` and cost `C`, minimise over `pi >= 0`

    <pi, C> + eps KL(pi | 1) + lam_a KL(pi 1 | a) + lam_b KL(pi^T 1 | b)

with generalised KL. The scaling iterations (log domain for stability) are

    log u = lam_a/(lam_a + eps) · (log a - logsumexp(-C/eps + log v))
    log v = lam_b/(lam_b + eps) · (log b - logsumexp(-C^T/eps + log u))

and `pi = diag(u) exp(-C/eps) diag(v)`. An infinite penalty fixes that marginal exactly; both infinite gives balanced Sinkhorn. Growth of ancestor `i` is `pi_i. / a_i`.

The choice that matters is the pair of penalties. Each observed descendant should be accounted for, so `lam_b` is large; how much each ancestor sends out is what you want to learn, so `lam_a` is small. With equal penalties the two sides compromise: for a single pair at zero cost the plan mass is the geometric mean `sqrt(a b)`, so a three-fold growth difference is pulled towards 1. Masses must be on a common scale: here each cell weighs `1/n1` at both time points, so the total descendant mass is the population fold change.

## Run from the repository root

```sh
python3 -m pip install -r methods-kit/requirements.txt
python3 methods-kit/dynamics/068-unbalanced-ot-growth/tool.py --seed 7
```

<details>
<summary>Show JSON output for seed 7</summary>

## Reference output (seed 7)

    {
      "item": "068-unbalanced-ot-growth",
      "seed": 7,
      "n_t1": 300,
      "n_t2": 600,
      "true_growth_ratio_A_over_B": 3.0,
      "equal_penalties": {
        "lam_ancestors_1_lam_descendants_1": {
          "growth_A": 1.8492,
          "growth_B": 1.2011,
          "ratio_A_over_B": 1.5396
        },
        "lam_ancestors_10_lam_descendants_10": {
          "growth_A": 1.4885,
          "growth_B": 1.345,
          "ratio_A_over_B": 1.1067
        }
      },
      "descendants_fixed_ancestors_free": {
        "lam_ancestors_1_lam_descendants_100": {
          "growth_A": 2.6168,
          "growth_B": 1.3595,
          "ratio_A_over_B": 1.9248
        },
        "lam_ancestors_0.1_lam_descendants_100": {
          "growth_A": 2.9687,
          "growth_B": 1.0372,
          "ratio_A_over_B": 2.8622
        },
        "lam_ancestors_0.01_lam_descendants_100": {
          "growth_A": 3.0072,
          "growth_B": 1.0039,
          "ratio_A_over_B": 2.9955
        }
      },
      "balanced_with_normalised_masses": {
        "ratio_A_over_B": 1.0,
        "max_row_marginal_error": 0.0
      },
      "single_pair_check": {
        "solver": 0.9986572123,
        "closed_form": 0.9986572123
      },
      "equal_penalties_single_pair_mass_vs_sqrt_ab": {
        "solver": 1.0,
        "sqrt_ab": 1.0
      }
    }

</details>

## Reading the result
Two states of 150 cells each move apart between time points; state A triples and state B stays the same size (600 cells at t2), so the true growth ratio is 3.0. With equal penalties of 1 the recovered ratio is 1.5396, and with equal penalties of 10 only 1.1067: both underestimate the difference. Holding descendants nearly fixed (`lam_b = 100`) and relaxing ancestors moves the ratio up as `lam_a` falls: 1.9248 at 1, 2.8622 at 0.1 and 2.9955 at 0.01, with growth of A at 3.0072 and B at 1.0039. Balanced transport with normalised masses gives a ratio of exactly 1.0, since every row is forced to its own mass. The solver matches the single-pair closed form `exp((lam_a log a + lam_b log b - c)/(eps + lam_a + lam_b))` to 10 decimals, and with equal penalties at zero cost it gives the geometric mean 1.0.

## Use it in your own project
    from tool import sq_cost, unbalanced_sinkhorn, growth_from_plan
    C = sq_cost(X1, X2); C /= np.median(C)        # X1: (n1, d), X2: (n2, d), e.g. shared PCA
    a = np.full(n1, 1 / n1); b = np.full(n2, 1 / n1) * fold_change_in_cell_number
    pi = unbalanced_sinkhorn(a, b, C, eps=0.05, lam_a=0.1, lam_b=100.0)
    g = growth_from_plan(pi, a)                    # (n1,) descendants per ancestor

Use a shared low-dimensional embedding for both time points and scale the cost (here by its median) so that `eps` and the penalties have a stable meaning. The dense `n1 x n2` cost limits this to a few thousand cells per time point; for more, use the Python Optimal Transport library (`ot.unbalanced`) or Waddington-OT / moscot, which also accept a growth prior.

## Limits
Absolute cell numbers between samples are rarely known; without them only relative growth is identified. A small `lam_a` also lets ancestors with no nearby descendants simply vanish, which looks like death; separate real death from poor sampling with priors (item 069). Results depend on `eps`: too small and the iterations converge slowly, too large and the plan blurs across states.

[Kit index](../../README.md) · [Contract](../../CONTRACT.md)
