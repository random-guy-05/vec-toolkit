# Toolkit 144 — Estimating how many genes are truly changed, not just how many pass BH

**Area:** Statistics and experimental design · **Kind:** build · **Runtime:** ~1 s · **Dependencies:** NumPy

The number of genes that pass a BH threshold is a count limited by power. It is not the number of genes that changed. Storey's estimator reads the flat right-hand part of the p-value histogram to estimate the fraction of genes that are null, `pi0`, and so gives a lower bound on the number of changed genes. This item implements the estimator with a fixed lambda and the bootstrap choice of lambda from Storey, Taylor and Siegmund (2004), and Storey q-values.

## Why it matters for the next edition
Perturbation and stage-to-stage tasks are scored on DE agreement with a truth DE set. The size of that truth set depends on the sample size and the threshold, not only on biology. If you can estimate, from the p-value histogram of a reference comparison, how many genes are non-null versus how many are called, you know how much of the biology the called set misses. That separates "my prediction missed real changes" from "the call set could not have contained them".

## What the tool does
For p-values `p_1..p_m` and a tuning value `lambda`:

    pi0_hat(lambda) = #{p_i > lambda} / (m (1 - lambda)),  clipped to [1/m, 1]

This works because null p-values are uniform, so a share `1 - lambda` of them fall above lambda, while few non-null p-values do. `m (1 - pi0_hat)` estimates the number of non-null genes and is biased low (conservative): non-null genes with weak effects have p-values above lambda and are counted as null. `storey_pi0_bootstrap` picks lambda from a grid by minimising the bootstrap mean squared error around the minimum estimate. `storey_q(p, pi0) = min(1, pi0 * bh_adjust(p))`.

`simulate_pvalues` uses 2000 genes, 20% non-null, with non-null z-effects `|N(0, 2)|`, so many are small. That makes the case honest: some changed genes are indistinguishable from null.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/statistics/144-storey-null-fraction/tool.py --seed 7

## Reference output (seed 7)
    {
      "genes": 2000,
      "true_nonnull_genes": 394,
      "true_pi0": 0.803,
      "bh_discoveries_q0.05": 65,
      "storey_discoveries_q0.05": 67,
      "pi0_hat_lambda_0.5": 0.89,
      "pi0_hat_bootstrap": 0.8858,
      "bootstrap_lambda": 0.4,
      "estimated_nonnull_lambda_0.5": 220.0,
      "estimated_nonnull_bootstrap": 228.3333,
      "all_null_panel_pi0_hat": 1.0
    }

## Reading the result
- In this draw 394 of 2000 genes are non-null (`true_pi0` 0.803). BH at q < 0.05 calls 65 genes, which is only a sixth of the non-null genes.
- `pi0_hat_lambda_0.5` is 0.89, giving about 220 non-null genes; the bootstrap choice (lambda 0.4) gives `pi0_hat` 0.8858 and about 228. Both are far closer to 394 than the BH count of 65, and both are below the truth, as expected: the estimate counts genes that are distinguishable from null in aggregate, not genes whose effect is too small to detect at all.
- Storey q-values call 67 genes against BH's 65. Multiplying by `pi0_hat` only buys a factor of about `1/pi0`, here around 12%, so with a large null fraction the gain is small.
- On a panel of 2000 uniform p-values the estimator returns 1.0 (clipped), which is the correct answer for no signal.

## Use it on your own predictions
    from tool import storey_pi0, storey_pi0_bootstrap, storey_q
    pi0 = storey_pi0(p, lam=0.5)
    pi0_b, lam_b = storey_pi0_bootstrap(p, np.random.default_rng(0))
    n_nonnull_lower_bound = len(p) * (1 - pi0_b)
Use it on a reference comparison where p-values come from a valid test, such as a control against a perturbed set with cells aggregated to specimens (see item 147). The same function applied to a predicted-versus-truth comparison does not mean the same thing.

## Limits
- The estimator assumes null p-values are uniform and independent enough that the histogram tail is flat. Tests that are conservative (item 141 shows an uncorrected rank test) or cells that are pseudoreplicated (item 147) break that, and `pi0_hat` will be wrong in the direction of the miscalibration.
- It is a lower bound for the number of non-null genes, not a count of genes a threshold such as |Δ| ≥ 0.25 would call.
- One draw is shown at seed 7. Estimates vary from draw to draw; the tests check the bias direction across seeds, not a particular value.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
