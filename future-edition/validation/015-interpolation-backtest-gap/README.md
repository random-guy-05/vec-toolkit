# Toolkit 015 — A held-out-stage backtest for interpolation, and why its gap must match the task

**Area:** Local validation and score prediction · **Kind:** teach · **Runtime:** ~1 s · **Dependencies:** NumPy

To choose an interpolation method for an unobserved stage, you hide observed stages and predict them from their neighbours. The result depends on how far apart those neighbours are. At a gap smaller than the task's, measurement noise dominates and the backtest can prefer a different method than the one that will work at the real gap. This item shows the effect with linear and cubic midpoints.

## Why it matters for the next edition
Interpolation tasks (a held-out stage between two observed ones) have a fixed gap, often larger than the spacing among the stages you can use for a backtest. A backtest at the closest spacing is cheap and tempting, but it measures noise more than curvature.

## What the tool does
- Truth: per-gene sigmoid switches on a stage grid with spacing 0.125, observed with noise sd 0.05; the target stage (2.0) is removed. Task gap `H = 0.5`.
- Methods: linear midpoint (`(f(t-h) + f(t+h))/2`) and cubic midpoint through `t-3h, t-h, t+h, t+3h` (`(-f_-3 + 9 f_-1 + 9 f_+1 - f_+3)/16`).
- Truncation error grows with `h` (about `h^2` for linear, `h^4` for cubic); noise does not shrink with `h` and the cubic stencil amplifies it (sum of squared weights 0.64 against 0.5).
- `backtest(series, h)`: hide each observed stage and predict it from stencil neighbours at gap `h`; `target_error`: error at the real target against the noise-free truth. The tool compares backtests at `H/4, H/2, H` against the target. 30 repetitions of 80 genes.

## Run
    git clone https://github.com/random-guy-05/vec-toolkit.git
    cd vec-toolkit && python3 -m pip install -r future-edition/requirements.txt
    python3 future-edition/validation/015-interpolation-backtest-gap/tool.py --seed 7

## Reference output (seed 7)
    {
      "seed": 7,
      "task_gap_H": 0.5,
      "backtest": [
        {
          "gap": 0.125,
          "rmse_linear": 0.0632,
          "rmse_cubic": 0.0643,
          "picks_same_method_as_target": 0.0333
        },
        {
          "gap": 0.25,
          "rmse_linear": 0.0843,
          "rmse_cubic": 0.0771,
          "picks_same_method_as_target": 1.0
        },
        {
          "gap": 0.5,
          "rmse_linear": 0.1752,
          "rmse_cubic": 0.1542,
          "picks_same_method_as_target": 1.0
        }
      ],
      "target_rmse": {
        "linear": 0.1674,
        "cubic": 0.1462
      },
      "target_cubic_wins_fraction": 1.0
    }

## Reading the result
- At the target (gap 0.5) cubic is better: RMSE 0.146 against 0.167 for linear, and cubic wins in 100% of repetitions.
- A backtest at gap 0.125 reports linear 0.0632 and cubic 0.0643, so it prefers linear. These values are close to the noise floor of the comparison (0.061 and 0.064 for the two stencils given observation noise 0.05), so the backtest is mostly measuring noise. It picks the same method as the target in only 3% of repetitions.
- At gap 0.25 and at gap 0.5 the backtest picks cubic, matching the target in 100% of repetitions (0.0843 against 0.0771; 0.1752 against 0.1542).
- Backtest errors at the matching gap (0.175 and 0.154) are somewhat higher than the target errors (0.167 and 0.146) because the backtest compares with noisy observations, while the target error is against the noise-free truth.

## Use it on your own predictions
    from tool import backtest, linear_mid, cubic_mid, predict
    # series needs: .obs (dict stage -> expression vector), .get(t), .target, .truth(t) for the target error
    res = backtest(series, h)         # {"n_targets": ..., "linear": rmse, "cubic": rmse}
For real data, build a small class with an `obs` dict and `get(t)` that returns the vector at a stage or `None`, then run `backtest` at the task's gap and at smaller gaps. Trust the backtest at (or close to) the task's gap; if only smaller gaps exist, treat a close result as uninformative. `target_error` and `truth` exist only in simulation.

## Limits
- Two methods, a stage grid with equal spacing, and smooth sigmoid trajectories. Real stage spacing is irregular and cell composition changes abruptly.
- The comparison assumes the noise level of the observed stages. Different noise changes the gap at which the preference flips.
- Only one target gap is shown (H = 0.5). The flip point is not a general constant.
- A backtest at the full task gap needs stages on both sides far enough apart; with a short series there may be no valid stencil.

[Toolkit index](../../README.md) · [Contract](../../CONTRACT.md)
