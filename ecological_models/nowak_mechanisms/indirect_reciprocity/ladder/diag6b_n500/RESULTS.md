# Diagnostic D6: rung 6b at N = 500, results (2026-11-29)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-11-28 before the adapter or any run). Adapter commit 7414bb3;
rung 6b's registered model and runner unchanged, N = 500, seeds 3900-3999, 100 test and 100 shuffled runs, 4,000
generations. All runs passed rung 6b's validation (the runner produced a MET/NOT MET line, which it does only after
`validate()` succeeds). CPU 13.2 hours (projected 8.1). Summaries: `results.json` (diagnostic), `results_runner.json`.
This is a diagnostic, not a ladder rung.

## Diagnostic verdict: lower pass rate at N = 500

| | N = 1,000 (rung 6b) | **N = 500 (D6)** |
| --- | --- | --- |
| Test runs meeting both endpoints | 82/100 | **60/100** |
| One-sided Fisher exact p (registered bar p < 0.05, i.e. at most 71) | – | **0.0005** |
| Shuffled runs meeting either endpoint (≤ 20 for interpretability) | 0 / 0 | 0 / 0 |
| Test, cooperators ≥ 0.8 at generation 1,000 | 97 | 88 |
| Test, mean cooperators over generations 3,001-4,000 | 0.821 | 0.645 |
| Test, mean ALLC / ALLD over the window | 0.068 / 0.179 | 0.057 / 0.355 |
| Runs ever below 0.5 cooperators | 18 | 40 |
| Runs dropping below 0.8 after generation 1,000 | 27 | 57 |
| Carried views about ALLD that are good | 0.44 | 0.47 |

The N = 1,000 column is rung 6b's registered result (code commit 0a29cac, results commit 2013f5a), with different
seeds.

**Reading (hedged).** Under the registered rule, halving the population was followed by a lower pass rate (60 against 82 of
100; p = 0.0005). The N = 500 arm had more runs failing the late endpoint (61/100 met it against 82/100), more runs
dropping below 0.8 after generation 1,000 (57 against 27) and more defectors late in the runs (0.36 against 0.18).
These differences are consistent with chance fluctuations, including demographic or reputation noise, contributing to
late erosion. It does not isolate drift: halving N also halves the
observers per act, the expected number of mutants and the size of each strategy block, and changes view
correlations. It motivates testing whether a larger population would erode less; that was not tested.

**What follows (pre-registration).** Chance is a plausible driver of the erosion. A larger population, or an
ingredient that damps fluctuations, is a candidate to propose before further ecological steps; any next step needs
the user's agreement.
