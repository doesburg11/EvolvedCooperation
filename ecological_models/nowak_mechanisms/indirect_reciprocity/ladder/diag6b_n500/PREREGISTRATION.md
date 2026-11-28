# Diagnostic D6: does chance drive the late erosion? (rung 6b at N = 500), pre-registration (2026-11-28)

**Outcome (2026-11-29): lower pass rate at N = 500 (60/100 against 82/100, one-sided Fisher p = 0.0005; shuffled 0/100). See `RESULTS.md`.**

**Status: agreed with the user 2026-11-28, before the adapter or any run.** A diagnostic, **not a ladder rung**: its result does not move the ladder. The user chose
(2026-11-28) to test the drift hypothesis from rung 6b's post-hoc diagnosis before the next ecological step.

## Question

Since rung 6a (overlapping generations), about 18/100 test runs erode late, with ALLD rising early alongside ALLC.
Hypothesis H (untested): the erosion is driven by chance fluctuations of strategy frequencies (drift), which are
larger with overlapping generations. Frequency variance from drift scales roughly as 1/N (fluctuation size as
1/√N), so if H is right, a smaller population should fail more often. This is a prospective diagnostic against a
historical comparator chosen after inspecting earlier results.

## Design

Rung 6b exactly (its registered model and runner, unchanged, via an adapter that sets the runner's globals as the
bridge did; forked workers), except **N = 500** (so 250 survivors and 250 offspring per generation; every individual
still has k = 10 encounters per generation, and o, q, e, a, μ, p, r and the start shares are unchanged). Seeds
**3900-3999**, test and shuffled arms, 4,000 generations, endpoints at generation 1,000 and over generations
3,001-4,000, rung 6b's validity rules and checks. Own data folder. Benchmark at N = 500; launch gate 50, watcher 80
CPU-hours (expected about a quarter of rung 6b's).

## Pre-registered test (one-sided)

Reference: rung 6b's registered result, 82/100 test runs meeting both endpoints (N = 1,000, seeds 3800-3899).
Frozen test: `scipy.stats.fisher_exact([[x, 100 - x], [82, 18]], alternative="less")` with x the N = 500 test runs
meeting both endpoints (significant only if x ≤ 71). Precedence: (1) any validity failure → **no verdict**; (2) the
shuffled arm meeting either endpoint in more than 20/100 runs → **uninterpretable**; (3) p < 0.05 → **lower pass
rate at N = 500, consistent with increased demographic or reputation noise**; (4) otherwise → **not shown**. Rung 6b's
own MET/NOT MET line in the runner output is kept as a legacy field and is not this diagnostic's verdict. The test
counts any failure of the joint endpoint, early or late, not specifically late erosion. Power is limited (about 45%
if the true pass rate at N = 500 were 0.72), so "not shown" is not evidence against H. Reference: rung 6b's results
at commit 2013f5a.

**Reported, not tested:** rung 6b's summaries; the late-window 99th percentile of the ALLD share in runs that held;
the composition before the first drop in eroded runs (late-window mean below 0.8), computed by a copy of rung 6b's
diagnosis script that normalises by the saved N and reads this diagnostic's folder.

## What follows

- **Lower pass rate:** chance is a plausible driver of the erosion; a larger population (or a structural ingredient that
  damps fluctuations) becomes a candidate fix to propose before further ecological steps.
- **Not shown:** drift at this scale is not shown to drive the erosion; the next step returns to the ecological
  ingredients, and other explanations stay open.

Either way, any next step needs the user's agreement. Limits: halving N also halves the observers per act (499 → 249 eligible; each still
observes with probability o), the expected mutants per generation (0.5 → 0.25) and per run (2,000 → 1,000), and
changes view correlations and repeat encounters; a lower pass rate is consistent with H, not proof of it.

## Hard stop

This one run. No other N, seeds or settings.

## Forecast (mine, before any data)

Lower pass rate at N = 500 (p < 0.05): 45%.
