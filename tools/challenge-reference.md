# 2026 challenge data and scoring

These notes combine the September 30 and October 1 board specifications with the October 5 scoring and split notes. Check the [challenge site](https://virtualembryo.ai/challenge) for later changes.

[Tasks](https://virtualembryo.ai/challenge/tasks) · [Data](https://virtualembryo.ai/challenge/data) · [Evaluation](https://virtualembryo.ai/challenge/evaluation) · [Rules](https://virtualembryo.ai/challenge/rules) · [Baselines](https://virtualembryo.ai/challenge/baselines) · [Community contributions](https://virtualembryo.ai/challenge/community) · [Local scorer](https://github.com/aristoteleo/veckit) (`veckit==0.1.2`)

## Validation boards

| Board | genes | cells | spatial |
|---|---:|---:|---|
| `T1:val` | 32,285 | 1,000-5,118 | no |
| `T2:embryo:val_interp` | 498 | 583-5,000 | yes |
| `T2:heart:val_extrap` | 500 | 1,000-25,179 | yes |
| `T2:heart:val_interp` | 500 | 1,000-17,616 | yes |
| `T3:gata4` | 500 | 1,000-7,449 | yes |

## Submission checks

- `.X` must be finite, non-negative, and already log-normalised. Raw counts can pass structural validation and still be scored incorrectly.
- T2/T3 require `obsm["spatial_3D"]`. Only the first three columns are read.
- Cell count is a sample size, not itself scored. The heaviest metrics subsample at roughly 1,500-2,000 cells.
- P3 permits two official submissions per board for the whole phase.
- One prediction file may not exceed 1200 MB.

## Data splits

Phase 3 began on October 20, 2026. The rules allowed retraining on released validation targets while test targets remained hidden. Measured held-out stages and genotypes were restricted during ranking.

- T1: train E8.5/E9.5, validation E10.5, hidden test E12.5.
- T2 heart: E8.25 train, E8.5 interpolation validation, E8.75 train, E9.5 train, E10.5 extrapolation validation, E12.5 extrapolation test.
- T2 embryo: E6.75 train, E7.25 train, E7.5 validation, E7.75 test, E8.0 train.
- T3: Mab21l2 KO E9.5 released perturbation, Gata4 KO E8.75 validation, beta-catenin KO E8.75 hidden test. E8.75 WT is the matched reference.

`veckit` scores only against local files supplied by the participant. A pseudo-target is training/released data and is **not** a preview of hidden leaderboard performance.
