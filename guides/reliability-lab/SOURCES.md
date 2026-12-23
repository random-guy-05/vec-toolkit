# Sources

The 20 machine-assisted exercises use synthetic data. They illustrate statistical assumptions and do not reproduce official scores.

- [Challenge rules](https://virtualembryo.ai/challenge/rules): held-out data and the distinction between selecting completed predictions from scores and reconstructing target properties.
- [Challenge data](https://virtualembryo.ai/challenge/data): normalized expression, spatial coordinates and per-board contracts.
- [Challenge evaluation](https://virtualembryo.ai/challenge/evaluation): the official definitions take precedence over these teaching examples.
- [NumPy Generator](https://numpy.org/doc/stable/reference/random/generator.html): seeded random sampling used in the exercises.
- [SciPy Spearman reference](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html): rank correlation and undefined constant-input cases. Our small tie-aware implementation is for instruction, not inferential testing.

## Related work

- [Virtual Embryo Intuition Lab](https://github.com/i-habib/virtual-embryo-community/tree/main/intuition-lab) demonstrates scorer behavior.
- [BatchRank](../../tools/batchrank) ranks candidates. Lessons 14 and 16 cover surrogate scores and correlated variants.
- [SplitForge](../../tools/splitforge) audits data splits. Lesson 15 covers the choice of biological grouping unit.

References checked 20 October 2026.
