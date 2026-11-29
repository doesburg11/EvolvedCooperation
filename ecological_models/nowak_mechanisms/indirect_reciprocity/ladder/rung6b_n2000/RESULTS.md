# Rung 6b at N = 2,000: results (2026-11-29)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-11-29 before the adapter or any run). Adapter commit b000008;
rung 6b's registered model and runner unchanged, N = 2,000, seeds 4100-4199, 100 test and 100 shuffled runs, 4,000
generations. All runs passed rung 6b's validation (the runner returns MET only after `validate()` succeeds with zero
check mismatches and sanity violations). CPU 204.1 hours (projected 127.6; launch gate 200; watcher 320); wall time
7.9 hours. Summaries: `results.json`, `results_runner.json`.

## Verdicts

- **Q1, ladder criterion: met.** 98/100 test runs met both endpoints; shuffled 0/100 on each endpoint.
- **Q2, comparison with N = 1,000: higher pass rate at N = 2,000.** 98 against 82 of 100, one-sided Fisher exact
  p = 0.0001 (registered bar: at least 91).

| Population N (different seeds) | 500 (D6) | 1,000 (rung 6b) | **2,000** |
| --- | --- | --- | --- |
| Test runs meeting both endpoints | 60/100 | 82/100 | **98/100** |
| Shuffled runs meeting either endpoint | 0 / 0 | 0 / 0 | 0 / 0 |
| Test, cooperators ≥ 0.8 at generation 1,000 | 88 | 97 | 100 |
| Test, mean cooperators over generations 3,001-4,000 | 0.645 | 0.821 | 0.967 |
| Test, mean ALLC / ALLD over the window | 0.057 / 0.355 | 0.068 / 0.179 | 0.085 / 0.033 |
| Runs dropping below 0.8 after generation 1,000 | 57 | 27 | 3 |
| Runs ever below 0.5 cooperators | 40 | 18 | 2 |
| Mean DISC over the window | 0.59 | 0.75 | 0.88 |
| Carried views about ALLD that are good | 0.47 | 0.44 | 0.29 |

**Reading (hedged).** At this setting the pass rate rose with population size across the three tested sizes (60, 82,
98 of 100), with late erosion nearly gone at N = 2,000 (3 runs dropped below 0.8 after generation 1,000). Q2 is a
prospective comparison against a historical comparator chosen after inspecting earlier results, and the three sizes
used different seeds. The pattern is consistent with smaller populations showing more chance fluctuation and late
erosion, but it does not identify chance fluctuation as the cause. Changing N also changes the observers per act,
expected mutants and view correlations, so the comparison does not isolate drift. These are results at three tested sizes, not a scaling law.

**What follows (pre-registration).** The user decides whether the next ecological rungs use N = 2,000 (about four
times the total compute per 200-run stage: 204.1 CPU-hours here, about 1.02 CPU-hours per run) or stay at N = 1,000.
