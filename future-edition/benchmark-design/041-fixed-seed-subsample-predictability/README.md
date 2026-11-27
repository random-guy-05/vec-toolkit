# Toolkit 041 — A fixed-seed row subsample tells everyone which rows are scored

**Area:** Benchmark robustness and scorer design for organisers · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

If a scorer evaluates only m of the n rows in a submission and picks them with a fixed random seed, anyone who knows the seed and the row count can compute the scored rows offline. The other rows are "free": they are never looked at. This item shows the effect on a synthetic cell-level metric and compares three policies: fixed seed, a secret submission-dependent salt, and scoring all rows.

## Why it matters for the next edition
Cell-level tasks (temporal scRNA, 3D MERFISH interpolation and extrapolation) ask for a point cloud of cells, and scorers often subsample large uploads to keep distance computations affordable. Whenever that subsample is a deterministic function of public quantities, the upload is effectively split into rows that count and rows that do not. This is a general design class, not a statement about any particular scorer. Organisers can check for it in a few minutes and fix it without changing the metric.

## What the tool does
- `scored_indices(n_rows, m, seed)`: the rows a subsampling scorer would pick, `default_rng(seed).choice(n_rows, m, replace=False)`.
- `salted_seed(secret, submission)`: organiser-side seed `sha256(secret || submission bytes)`, truncated to 64 bits. It is reproducible for the organiser (same file, same secret, same subsample) but cannot be predicted without the secret.
- `energy_distance(x, y)`: plug-in energy distance `2E|X-Y| - E|X-X'| - E|Y-Y'|` (lower is better), a stand-in for a distributional metric.
- `run_demo(seed)`: builds a three-cluster truth, an honest upload of 2000 cells, and an "attack" upload that keeps the honest rows only at the 400 positions a fixed seed 0 would score and holds all-zero junk in the other 1600. It scores both under the three policies.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/benchmark-design/041-fixed-seed-subsample-predictability/tool.py --seed 7

## Reference output (seed 7)
    {
      "n_rows": 2000,
      "m_scored": 400,
      "free_row_fraction": 0.8,
      "attack_junk_row_fraction": 0.8,
      "fixed_seed_policy": {
        "honest_energy": 0.017524,
        "attack_energy": 0.017524,
        "predicted_rows_hit_rate": 1.0
      },
      "salted_seed_policy": {
        "honest_energy": 0.022222,
        "attack_energy": 1.396177,
        "predicted_rows_hit_rate": 0.23
      },
      "score_all_rows_policy": {
        "honest_energy": 0.009451,
        "attack_energy": 1.494771
      },
      "verdict": "fixed seed: attack scores identically to honest; salted or all-rows scoring exposes the junk rows"
    }

## Reading the result
- Under the fixed seed the attack and honest uploads get exactly the same energy (0.017524 both) and the predicted rows hit rate is 1.0: every scored row was known in advance, and 80% of the file (`free_row_fraction` 0.8) was unconstrained.
- With the salted seed the honest file scores 0.022222 and the attack file 1.396177. Only 0.23 of the scored rows fall on the attacker's predicted rows, close to the chance level m/n = 0.2.
- Scoring all rows gives the same ordering (0.009451 vs 1.494771). The salt costs a little noise (the honest score moves from 0.0175 to 0.0222 because a different subsample is drawn) but removes the predictability.

Mitigation for organisers: derive the subsample seed from a secret plus a hash of the submission (as in `salted_seed`), log the seed for audit, or score all rows when the metric is affordable. Do not publish the secret. If the subsample must be reproducible by participants, say so in the rules and treat the unscored rows as intentionally unconstrained.

## Use it on your own scorer / predictions
    from tool import scored_indices, salted_seed
    idx = scored_indices(n_rows, m, seed=YOUR_SCORER_SEED)     # which rows does your scorer keep?
    seed = salted_seed(secret_bytes, submission_array)         # replacement seed
Feed your scorer a file whose rows outside `idx` are replaced by junk and compare the score with the original file. A score that does not move shows predictable subsampling in your pipeline. Run this on a private copy of your own scorer, not on a live endpoint.

## Limits
- The energy distance is a stand-in, not a challenge metric (illustrative reimplementation; check veckit for the official definitions).
- The demo uses an extreme attack (all-zero junk). Subtler uses of free rows exist and are not modelled.
- Hashing the submission means a one-byte change reshuffles the subsample; this adds score noise that organisers may want to average (see item 051).
- Salting protects only against prediction; it does not stop an attacker who has other ways to learn the seed.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
