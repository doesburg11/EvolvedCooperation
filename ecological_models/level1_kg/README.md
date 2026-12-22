# Kanwal & Gardner: level 1 at 1,000 breeders, pre-registration

**Status: REGISTERED (revision R1, approved by the user with the defaults on 2026-12-21: decisions 1-4 below as
drafted); code written and reviewed the same day (implementation notes at the end); launched 2026-12-21 22:02 as user unit `kg-level1`; finished 2026-12-22 00:32. Result: PASSED in the primary cell
(arises, dilemma and the run with invaders arising all passed); label level 1 at 1,000 breeders (n = 2, c = 0.8),
dilemma, against D0 and Dhalf. Details and a four-panel figure: [RESULTS.md](RESULTS.md).** The Kanwal &
Gardner line is past its hard stop; this test was approved under PredPreyGrass CLAUDE.md section 3, point 8. R1
revised the first draft after a Codex review; the changes are listed at the end.

**Duration and chance first.** About 60-150 CPU-hours, with a budget threshold of 200 CPU-hours. That threshold is a
projection checked at registered points, not a hard cap. Wall time is about 3-7 hours on 30 workers. Chance of the
level-1 label in the primary cell: about 35%. Chance that this moves the project's target (level 1 among predators in
PredPreyGrass): about 5%. It is an island model with a fixed number of breeders, no energy and no movement. What else
it is for: the project's first full level-1 test, and the first entry in any model that could carry "level 1,
dilemma".

- **Goal:** level 1. Cooperation starting rare spreads and persists while defectors keep arising, and arises and
  lasts both pass in the same setting against the same invaders.
- **How:** Kanwal & Gardner has both halves, but at different sizes: arises passed at 50,000 breeders, lasts at
  1,000. No run had defectors arising. This test adds the missing pieces at 1,000 breeders, the size where lasts
  passed:
  - an arises test with the lasts test's protocol;
  - a dilemma measure;
  - a long run in which the named invaders keep being introduced and mutation continues.
- **Where:**
  - documents in `EvolvedCooperation/ecological_models/level1_kg` (this folder), cloned in form from
    `EvolvedCooperation/ecological_models/level2_lasts_kg`;
  - code in new files `EvolvedCooperation/ecological_models/density_dependent_dispersal/kg_level1.py` and
    `run_level1_test.py`, with tests.

**What the code reuses and what is new.** `kg_model.py`, `kg_lineage.py` and `kg_lasts.py` are not edited, because
their hashes fix the earlier results.

| Reused as is | New in `kg_level1.py` |
|---|---|
| `kg_lineage.burn_in` (accepts `total_breeders`) | placement of a helper founder (`kg_lasts.place` only makes D0, Dhalf and markers) |
| `kg_lineage.run_common` (dilemma) | a trial function built on `kg_lasts.step_closed` |
| `kg_lasts.step_closed`, `buffers`, `gen` (closed refill, no mutation) | a mutating closed-refill kernel for Part C: `kg_lasts.step_closed` plus the authors' mutation draws, as in `kg_lineage.step4` |
| the scheduling, ledger and Stage 0 logic of `run_lasts_test.py` (copied, not imported) | the analysis: stratified bootstrap, fixation tests, Part C criteria |

## What level 1 requires here

Framework (PredPreyGrass `RESEARCH_FRAMEWORK.md`, sections 2 and 4, Evolution): *arises and lasts both pass, in the
same setting against the same invaders; and in a run where defectors keep arising by mutation or immigration,
cooperation starting rare rises and stays above a pre-registered floor to the end. Where fixation is measured: rho_C
above the neutral rate and above rho_D.*

**Setting.** The authors' model (`kg_model.py` rules: density-dependent dispersal, k = 100, c = 0.8) with 1,000
breeders, as in the lasts test. Every test run uses the lasts test's **closed refill rule**: an empty patch is refilled
with copies of breeders drawn uniformly from the previous generation, so nothing enters from outside except the
registered introductions. Only the burn-ins use the authors' refill rule, as in R2.

**Primary cell:** n = 2 (500 patches); the label comes from this cell only. **Secondary**, reported only: n = 5
(200 patches). Level 1 cannot be reached at n = 5, because lasts failed there against Dhalf (growth).

**Named invaders:** D0 (z = 0) and Dhalf (z = half the replaced breeder's z, keeping its b1 and b2), exactly as in R2.

| Part | Status before this test | Here |
|---|---|---|
| Lasts at 1,000 breeders | **passed** (R2, 2026-12-21; D0 and Dhalf, primary cell) | not rerun; R2's result is used |
| Arises at 1,000 breeders | not tested (passed at 50,000) | **Part A** |
| Dilemma at 1,000 breeders | not tested (shown at 50,000) | **Part B** |
| Run with invaders arising | not tested | **Part C** |

**Label (primary cell).**
- **"Level 1 at 1,000 breeders (n = 2, c = 0.8), dilemma"**, if A, B and C all pass. It is reported with its scope:
  - against D0 and Dhalf;
  - over 200,000 generations, judged on the registered smoothed floor;
  - lasts passed at the second attempt.

  This is resistance to the invaders tested, not a general stability (ESS) claim.
- **"Level 2 at 1,000 breeders"**, with the passed parts named, if A or C fails.
- If B fails, the dilemma mark reads "not shown at 1,000 breeders".

**Estimand.** All trial-based results are conditional on the five registered resident populations per cell. They are
reported per burn-in as well as pooled, and intervals are bootstrapped with trials resampled **within** each burn-in
(stratified). Generalising to other resident histories is not claimed.

## Part A: arises at 1,000 breeders

The lasts test's trial protocol with the roles reversed: one rare helper and one neutral marker enter a population
without helping.

**Residents.** Per cell, five burn-ins at 1,000 breeders, using `kg_lineage.burn_in(..., total_breeders=1000)`:
- start: z = 0 and b1 = b2 = z\*(n, c) everywhere;
- 5,000 generations; b1 and b2 mutate at the authors' rate (0.01, steps of ±0.05); z does not mutate;
- the authors' refill rule (z = 0 in this function).
- Seeds: 650-654 (n = 2) and 660-664 (n = 5). Trial i uses burn-in i mod 5.
- Reported, not a gate: mean b1 and b2, mean dispersal rate at low and high patch density, and refills.

**Trial.**
- One copy of a burn-in state, all mutation off, closed refill.
- **One helper founder** (z = z_h) and **one marker founder** (z = 0; only the id changes).
- Placement: two distinct patches drawn uniformly, then one slot within each (generator seed + 2,000,003, the rule of
  `kg_lasts.place`). Each founder keeps the b1 and b2 of the breeder it replaces.
- z_h = the cell's Stage M endpoint mean: 0.384 (n = 2) and 0.306 (n = 5), as in the level-3 test (see
  implementation note 1).
- Each trial runs to fixation of one lineage, loss of both, or G_max = 200,000 generations (censored).

**Arms.**
- **T** (the authors' model).
- **X** (all juveniles shuffled across patches before survival).

With helpers rare and scattered, X removes the helper's cost and its benefit together, so helpers are close to
neutral there by construction. X also changes kin competition and drift.

**Stage 0 and K.** As in the lasts test, in these residents:
- Two marker founders per trial, per cell and arm. Run until 40 fixations or 8 CPU-hours. Seeds from 5,000,000. Jobs
  of 20 trials, with the same in-flight cap.
- ρ_M per founder: half the Clopper-Pearson interval for the share of trials with a fixation. Because Stage 0 stops on
  a fixation count, this coverage is approximate; it is used for planning K only.
- K is the smallest multiple of 1,000 for which K × (lower bound of ρ_M) ≥ 40.
- Gates: at most 1% censored and at least 10 fixations, otherwise (b) and (b2) are inconclusive.
- Part A trials use seeds from 6,000,000 and are launched in jobs of 100, in a random order fixed in advance
  (generator seed 2).

**Measures.**
- **R** = Σ helper-descended breeders / Σ marker-descended breeders at **generation 50** over all trials of a
  combination. Generation 50 is the lasts test's horizon; generation 100 is reported.
- 95% interval by stratified bootstrap (10,000 resamples, generator seed 0). Undefined or extreme resamples are always
  counted against a pass:
  - 0/0 counts as 0 for (a) and as +∞ for (c1);
  - a positive count over 0 counts as +∞, which works for (a) and against (c1);
  - for R_T / R_X, any resample with an undefined R_T or R_X counts as 0.
- Fixations: f_H, f_M and u (censored).

**Criteria (per cell).**
- **(a) T:** lower 95% bound of R_T above 1.
- **(b) T, rho_C above the neutral rate:** helpers fix more often than markers. One-sided exact binomial on f_H of
  f_H + f_M against 1/2, p < 0.05. It must still hold when every censored trial is counted as a marker fixation.
- **(b2) T, rho_C above rho_D, for each named invader.** The Clopper-Pearson lower 95% bound of f_H / K_T must lie
  above the upper 95% bound of R2's fixation rate for that invader, in the same cell's T arm, counting R2's censored
  trials as invader fixations. R2's figures:

  | Cell | D0 | Dhalf |
  |---|---|---|
  | n = 2 | 0 of 59,000 | 12 of 59,000 |
  | n = 5 | 0 of 52,000 | 16 of 52,000 |

  Comparing two intervals is conservative.
- **(c1) X, no helper advantage detected:** lower 95% bound of R_X at or below 1. This is the framework's literal
  "with the mechanism shuffled they do not". It does not show that helpers have no advantage in X. With many trials,
  a small true advantage in X would fail it, and that would be reported as a real finding, not an artefact.
- **(c2):** lower 95% bound of R_T / R_X above 1 (arms resampled independently). This is the substantive control.

**Arises at 1,000 breeders: passed** if (a), (b), (b2), (c1) and (c2) all hold. **Failed** if one was tested and
missed. **Inconclusive** under the censoring, Stage 0 or budget rules.

## Part B: dilemma at 1,000 breeders

The level-3 test's dilemma measure, `kg_lineage.run_common`, at 1,000 breeders.

**Runs.**
- Per cell, 10 runs of the X arm, seeds 700-709, 100 generations, all mutation off.
- Start from the Part A burn-ins (run i uses burn-in i mod 5), with half of all breeders turned into helpers
  (z = z_h).

**Criteria.**
- **Within-group disadvantage:** the upper 95% bound of the mean helper share at generation 100 is below 0.5. The
  bound comes from a run bootstrap (10,000 resamples, generator seed 0). A crashed run counts as share 1.
- **Group benefit:** a patch of helpers survives at 0.5 + 0.5(1 − z_h)z_h > 0.5. This follows from the survival
  rule and is recorded, not simulated.

**Dilemma: yes** if both hold.

## Part C: the run with invaders arising

**Start.** The Part A burn-in states, with no helping (z = 0 everywhere). Run i uses burn-in i mod 5.

**Dynamics.** The new mutating closed-refill kernel:
- **Mutation:** the authors' rule, rate m = 0.01 for all genes. b1 and b2 move in steps of ±0.05; a mutant's z is
  drawn anew from U(0, 1).
- **Refill:** closed.
- **Immigration of the named invaders, on a fixed schedule.** After breeder selection, every 200 generations from
  generation 200 on, one breeder is replaced by an immigrant. The breeder is chosen by drawing a patch and then a slot
  uniformly. D0 and Dhalf alternate, so each arrives every 400 generations: 500 of each per run.
- **Tagging:** each immigrant carries a class id (1 = D0, 2 = Dhalf) that its descendants keep, also after their z
  mutates. Residents and mutants carry id 0.

**How helpers and defectors arise.**
- **Helpers** arise only as **single mutants**. At 1,000 breeders about 1,000 of the 100,000 juveniles per
  generation carry a new z. The framework names single mutants as one form of "rare". The number is fixed in
  expectation by the authors' rate, not as an exact count; whether this reading of "starting rare" counts is
  decision 1 below.
- **Defectors** arise in two ways:
  - by mutation: about 50 juveniles per generation with z below 0.05;
  - by the scheduled immigration of exact D0 and Dhalf.

**Seeds and length.**
- Per cell, arms T and X, 20 runs each. Seeds 800-819 (n = 2) and 820-839 (n = 5).
- The two arms of a cell share seeds, burn-ins and immigration times.
- Length: **200,000 generations**, the lasts test's trial horizon.

**Recorded.**
- Mean breeder z every generation.
- Every 100 generations: deciles of breeder z; the number of breeders with z < 0.05; the number with z below half the
  mean z.
- Refills per generation.
- **Exposure check (reported):** for each immigrant, its class, its arrival generation and how many generations its
  lineage held breeders. Also, every 100 generations, the number of breeders descended from each class.

**Floor.** z_floor = 0.24 at n = 2 and 0.20 at n = 5. These are the midpoints between the Stage M endpoints at 50,000
breeders: the authors' model (0.384 and 0.306) and the shuffled control (0.10 in both cells).

**Smoothed measure.** w(g) is the mean of breeder z over generations g-999 to g. A run **holds** if both conditions
hold:
- w(g) ≥ z_floor for every g from 5,000 to 200,000;
- the mean z of the last 100 generations is at least z_floor (a terminal check, so a late collapse is not averaged
  away).

At 50,000 breeders, mean z at generation 5,000 was 0.38 at n = 2 and about 0.29-0.30 at n = 5 in the Stage M runs
whose records I checked (from a z = 0 start, with the authors' mutation).

**Criteria (per cell).**
- **(L1) T, rises and holds:** at least 18 of 20 T runs hold. A T run that crashes or ends early counts as not
  holding.
- **(L2) X, the control loses it:** in at least 18 of 20 X runs, mean z over the last 5,000 generations is below
  z_floor. An X run that crashes or ends early counts as at or above the floor.
- **(L3) T against X:** in at least 18 of 20 seed pairs, T's mean z over the last 5,000 generations is above X's. A
  pair with a crashed or short run counts against (L3).

**Part C passed** if (L1), (L2) and (L3) all hold.

18 of 20 is a descriptive bar. Its exact lower 95% bound for the per-run success probability is about 0.68, so it
does not show a rate of at least 90%.

**Recovery (entry check 7, reported only).** A dip is a stretch of g ≥ 5,000 with w(g) below z_floor. Per run, the
number of dips and their lengths are reported, and for each dip whether w returns to z_floor within 5,000 generations.

## Interim checks and first look

- **Benchmark before launch.** The Part C kernel's speed is measured on one run of 2,000 generations per cell and
  arm, reading speed only. Part C's compute estimate is then updated before launch.
- **First look at about 10%** (my rule for runs over about 6 hours; this one may exceed 6 hours). I will report to
  the user:
  - Part A's pooled R and fixation counts on the first 10% of trials in launch order;
  - Part C's w(g) at generation 20,000;
  - a new prediction and continue/stop advice.

  This informs the user's decision only; no test, bar or setting changes.
- **Part A futility (kill rule):** at half K of a T arm (the first half of its jobs in launch order, as in the lasts
  test), stop that arm if f_H ≤ f_M and the pooled R_T ≤ 1.
- **Budget:** at the same point, stop launching Part A if the projected total of all parts exceeds 200 CPU-hours. The
  projection uses Part C's measured cost so far. Criteria of an arm stopped there are inconclusive.
- **Part C hard failure:** when every T run of a cell has passed generation 100,000, the cell's (L1) has failed if 3
  or more of its T runs already have w(g) < z_floor for some g ≥ 5,000. That is the same measure as (L1). The cell's
  remaining runs then stop; the outcome is already fixed, so this is not a futility guess.

## Order and compute

**Order.**
1. Tests. Part A burn-ins. Part B. The benchmark.
2. Stage 0. Part A trials and Part C runs, in parallel (Part C uses about a quarter of the workers).
3. Analysis.

**Compute.**
- Burn-ins: under 1 CPU-hour.
- Part B: minutes.
- Stage 0: about 6 CPU-hours (the lasts test's figure).
- Part A: about 30-100 CPU-hours. This is uncertain. Trials where a helper lineage sweeps cost more than neutral
  trials, and lasts attempt 1 showed that a budget planned from neutral trials can be far too low.
- Part C: 80 runs × 200,000 generations. At the mutation-off speed of 0.004-0.006 s per generation that is about
  18-27 CPU-hours; mutation adds three draws per juvenile, so it may cost more (benchmark above).

**Output.** Raw output in `~/simulation_results/kg_level1/`; summaries in
`density_dependent_dispersal/data/level1/`.

**Hard stop.** One attempt. A failed or inconclusive result ends the Kanwal & Gardner line. There will be no further
cells, sizes, floors, seeds, schedules or mutation rates.

## Entry checks (CLAUDE.md section 3, point 2)

- **1** (cheating pays at the level reached): met. With the shuffle, D0 fixed 407 times against 38 in R2.
- **2** (ecology produces the benefit): met (patch-mate survival).
- **3** (more food, not moved): met.
- **4** (protection acts many times per life): not applicable to kin structure.
- **5** (strict at least as good as lenient): partly. Dhalf lost in the primary cell and was not shown to grow more
  slowly at n = 5.
- **6** (evolving traits, continuing mutation, half-hearted cheaters): **this is Part C**. All genes evolve, and
  partial cheaters arise both by mutation and by Dhalf immigration.
- **7** (recovery): Part C reports it.
- **8** (control loses cooperation; tests finish): (L2) tests the control. Stage 0 gates whether the neutral trials
  finish.

## Forecast (before any data; subjective)

| Event | Chance |
|---|---|
| Stage 0 resolves | 90% |
| n = 2, (a) | 90% |
| n = 2, (b) | 90% |
| n = 2, (b2), both invaders | 85% (needs enough helper fixations to clear Dhalf's upper bound, about 3.6 × 10⁻⁴) |
| n = 2, (c1) | 80% (narrow interval; a small true helper advantage in X would fail it) |
| n = 2, (c2) | 90% |
| Arises passed at n = 2 | about 60% |
| Dilemma at n = 2 | 85% |
| (L1) with immigration and the terminal check | 80% |
| (L2) | 90% |
| (L3) | 95% |
| **Level-1 label in the primary cell** | **about 35%** |

## Decisions for the user before approval

1. **"Starting rare" in Part C.** Helpers arise as single mutants from a start without helping, at the authors' rate
   (about 1% of juveniles mutate each generation). The framework lists single mutants as rare, but their number is
   fixed only in expectation. If you do not accept this reading, Part C is reported as "establishment from no helping
   under continuing mutation", and level 1 is not claimed. The alternative, a lower z mutation rate, departs from the
   authors' model.
2. **Immigration schedule:** one named invader every 200 generations, alternating D0 and Dhalf.
3. **Floor and bars:** z_floor 0.24 / 0.20, with the terminal check; 18 of 20 runs.
4. **Budget and stop:** a projection threshold of 200 CPU-hours; one attempt.

## Changes from the first draft after the Codex review (gpt-6.1-sol, medium, 2026-12-21)

1. **Same invaders:** Part C relied on random mutation, which never produces exact D0 or Dhalf. It now adds scheduled,
   tagged immigration of both, with an exposure record.
2. **"Starting rare":** the reading is stated, with the fallback wording, as decision 1.
3. **Refill:** Part C used the authors' refill while A and R2 used the closed one. Now closed in every test run.
4. **rho_C above rho_D:** the comparison only covered D0. Now for both D0 and Dhalf.
5. **Floor:** a terminal check was added, the window indexing defined, and the hard-failure check now uses the same
   measure.
6. **(c1)** is described as "no advantage detected", with its risk stated.
7. **Code reuse:** stated per function; the new parts are listed.
8. **Estimand:** conditional on the five residents per cell, with a stratified bootstrap and per-burn-in reports.
9. **Edge cases:** rules for undefined bootstrap resamples, crashed runs, and Part B's bootstrap; the conflicting
   (L3) wording was fixed.
10. **Density gate:** it was close to meaningless (any nonzero mean passes). Now reported only.
11. **Compute:** a benchmark before launch; the budget stated as a projection, not a cap.
12. **Wording:** the label's scope is stated; the Stage M rise is described per cell.

## Implementation notes (2026-12-21, at coding, before any registered run)

Choices the registration left open, fixed in code before any data. Codex reviewed the code (gpt-6.1-sol, medium); its
findings were fixed with tests (notes 2-9). It found no defect in the mutation kernel, the immigration or the segment
reseeding.

1. **z_h at n = 5 is 0.306**, as computed by `run_lineage_test.z_primary` from the Stage M summary. That is the value
   the level-3 runner and the lasts test used. The level-3 README and R1's first draft wrote 0.307. This is the
   secondary cell only; the primary value, 0.384, is unchanged.
2. **Part B uses the closed refill.** R1 names `kg_lineage.run_common`, but that function refills an empty patch with
   untagged z = 0 breeders, while R1 also says that every test run uses the closed refill. `kg_level1.run_common_closed`
   keeps run_common's placement (generator seed + 3,000,017, half of all breeders) and uses the closed-refill kernel.
   Refills are counted and reported.
3. **Crashed runs.**
   - A crashed Part B run counts as helper share 1.
   - A crashed Part C run counts against (L1), (L2) and (L3). It is recorded in a `.crashed.json` file and not retried.
   - At 3 crashes the stage stops launching, also on a restart.
   - A crash in a Part A trial stops the stage, as in the lasts test.
4. **Part C scheduling.** Up to a quarter of the workers. The run with the fewest launched segments goes first, so runs
   advance evenly and the first look (generation 20,000) and the hard-failure check (generation 100,000) come at
   their points. When Part A has nothing left to launch, idle workers go to Part C. This changes resources only;
   every segment has its own seed.
5. **Part C segments.** Each run is computed in segments of 10,000 generations. Each segment reseeds the numba
   generator with run seed × 1,000 + segment number and saves its state, so a run can restart from any segment with
   the same result.
6. **Bootstrap seeds.** T arm resamples use generator seed 0 and X arm seed 1, independent for R_T / R_X. Resamples
   are stratified by burn-in (trial i mod 5).
7. **Exposure** counts the arrival generation: last generation seen − arrival + 1.
8. **Safety.**
   - Summary JSON files are written atomically.
   - The budget projection after a restart uses every finished segment's measured CPU time.
   - A lock file allows one runner at a time.
   - The code hash covers the whole runner, including the scheduler, stop rules and verdicts.
9. **Labels** are given for the primary cell only; n = 5 is reported only. Level 1 needs Parts A and C; Part B sets the
   dilemma mark (the "Label" section).
10. **K reduction.** "As in the lasts test": if Part A is projected to exceed the budget left after Part C's
    benchmark projection, every K is scaled by the same factor and rounded down to whole jobs of 100. The achieved
    power is reported. This is the lasts test's registered rule (its D2, step 3, and implementation note 5).
11. **Benchmark.** A 2-generation warm-up first, so compilation is not timed. A check at coding (speed only, no trait
    value read) gave about 0.004 s per generation in T and 0.006 in X at 1,000 breeders, as assumed.

**How to run** (repo root):

    ./.conda/bin/python -m pytest -n 8 ecological_models/density_dependent_dispersal/tests      # exit code 0
    for st in prep stage0 main analyse; do
      ./.conda/bin/python -m ecological_models.density_dependent_dispersal.run_level1_test $st; done
