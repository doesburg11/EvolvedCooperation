# Rung 6b at N = 2,000: does a larger population restore the margin? Pre-registration (2026-11-29)

**Outcome (2026-11-29): Q1 met (98/100, shuffled 0/100); Q2 higher pass rate than N = 1,000 (98 against 82, one-sided p = 0.0001). See `RESULTS.md`.**

**Status: agreed with the user 2026-11-29, before the adapter or any run.** The user chose (2026-11-29) to test a larger population before the next ecological
step, after diagnostic D6 (N = 500: 60/100 against 82/100 at N = 1,000; one-sided p = 0.0005). If agreed, an
explicit, dated exception to the earlier stops for this one run; all earlier results stand.

## Design

Rung 6b exactly (its registered model and runner, unchanged, via an adapter that sets the runner's globals, as D6
did; forked workers), except **N = 2,000** (1,000 survivors and 1,000 offspring per generation; each individual still
has k = 10 encounters per generation; o, q, e, a, μ, p, r and the start shares unchanged). Seeds **4100-4199**, test and
shuffled arms, 4,000 generations, endpoints at generation 1,000 and over generations 3,001-4,000, rung 6b's validity
rules and checks. Own data folder.

**Compute.** The work per generation grows roughly with N² (everyone may observe every act), so about four times rung
6b's. Launch gate: the benchmark (seed 9999, 100 generations, N = 2,000) must project at most **200 CPU-hours** for the
200 runs; the watcher stops the stage at **320 CPU-hours** (about 1.6 times the gate, an empirical allowance from
earlier runs, not a guaranteed ratio; the watcher samples heartbeats, so this is a stopping threshold, not an exact
cap). The adapter sets `LAUNCH_MAX_CPU_H = 200.0` and `BUDGET_CPU_H = 320.0` alongside N, SEEDS, DATA and STEP.
Expected wall time about 8 hours on 28 workers (the watcher limit corresponds to about 11.4 hours fully occupied).

## Two registered questions

Q1 is the ladder's decision criterion; Q2 is a statistical comparison. Q2 is a prospective comparison against a
historical comparator chosen after inspecting earlier results, and it tests the joint endpoint (any failure, early
or late), not specifically late erosion.

1. **Ladder criterion (rung 5a's rule):** met if at least 80/100 test runs meet both endpoints and the shuffled arm
   meets each endpoint in at most 20/100.
2. **Margin compared with N = 1,000:** `scipy.stats.fisher_exact([[x, 100 - x], [82, 18]], alternative="greater")`
   with x the test runs meeting both endpoints; **higher pass rate at N = 2,000** if p < 0.05 (x ≥ 91), otherwise
   **not shown**. Reference: rung 6b (code commit 0a29cac, results commit 2013f5a). Precedence: any validity failure →
   no verdict for either question; the shuffled arm above 20/100 on either endpoint → question 2 uninterpretable.

**Reported, not tested:** rung 6b's summaries, the late-window 99th percentile of the ALLD share in runs that held,
and the three population sizes side by side (500, 1,000, 2,000; different seeds).

## What follows

Invalid runs give no verdict for either question; a shuffled arm above 20/100 means Q1 is not met and Q2 is
uninterpretable. Otherwise:

- **Higher pass rate and met:** N = 2,000 shows a higher joint-endpoint pass rate at this setting; the user decides whether the
  next ecological rungs use N = 2,000 (about four times the cost per run) or stay at N = 1,000.
- **Met but not shown higher:** N = 2,000 is not shown to add margin beyond N = 1,000 at this sample size (power is
  limited); the next step stays at N = 1,000 unless the user decides otherwise.
- **Not met:** the larger population does not keep the ladder's criterion (D6 does not establish that the pass rate
  rises monotonically with N).

Limits: as in D6, changing N also changes the observers per act (o × (N − 2)), the expected mutants and view
correlations; a higher pass rate is consistent with less chance fluctuation, not proof of it.

## Hard stop

This one run. No other N, seeds or settings.

## Forecasts (mine, before any data)

Met: 90%. Higher pass rate (x ≥ 91): 50%.
