# Indirect reciprocity: level 1 at 320 cells, pre-registration

**Later (2026-12-23): the strict reading passed as well** in rung 17c (from no helping at all, helping arose and held to state 600,000 in 177 of 200 runs; [`../nowak_mechanisms/indirect_reciprocity/ladder/rung17c_emergence/RESULTS.md`](../nowak_mechanisms/indirect_reciprocity/ladder/rung17c_emergence/RESULTS.md)).

**Result (2026-12-22): PASSED, level 1 at 320 cells against D0 and Dhalf, dilemma: yes**, under the user's reading
(L1: helping holds once it has risen from the rare start; it rose in 30 of 200 runs and held in all 30, against 0 of
200 with shuffled reputations). Details: [`RESULTS.md`](RESULTS.md).

**Status: REGISTERED 2026-12-22, after the Codex review below and before any registered run.** Approved as a test by the user
on 2026-12-22 ("go ahead with the indirect reciprocity level-1 test"), after the lasts test passed at 320 cells
([`../level2_lasts_ir/`](../level2_lasts_ir/RESULTS.md)). Reopens the indirect-reciprocity ladder for this one test
(PredPreyGrass CLAUDE.md section 3, point 8). One attempt, hard stop after it.

**Duration and chance first.** About 10-50 CPU-hours (budget threshold 100), about 1-2 hours of wall time on 30
workers; under 6 hours, so no first look is registered. Chance of the level-1 label: about 25%. Chance that this moves
the project's target (level 1 among predators in PredPreyGrass): about 3-5%, because the model lies outside
PredPreyGrass and the benefit of help (3 times its cost) is assumed. What else it is for: the first level-1 test of a
mechanism other than kin selection; a failure would locate whether reputation-based helping fails to start from rare
at this size, or fails to hold while defectors keep arising.

- **Goal:** level 1: cooperation starting rare spreads and persists while defectors keep arising, and arises and lasts
  both pass in the same setting against the same invaders.
- **How:** lasts passed at 320 cells against D0 and Dhalf; arises passed only at 2,000 cells, and no run had
  defectors arising. This test adds, at 320 cells: arises (Part A), a dilemma measure (Part B) and a long run with
  mutation and repeated D0 and Dhalf immigrants (Part C).
- **Where:** documents in `EvolvedCooperation/ecological_models/level1_ir` (this folder, cloned in form from
  `EvolvedCooperation/ecological_models/level1_kg`); code in the new folder
  `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level1/` (`level1.py`,
  `run_level1.py`, `tests/`). It imports the lasts test's model and settings
  (`.../ladder/level2_lasts/model.py`, `lasts.py`) without editing them, so their hash still fixes the lasts result.

## Setting

The lasts test's setting exactly: rung 17a2's model (local observation, private views, standing assessment, q = 0.8,
b / c = 3, catches of 8, foraging, help from the store, background death 0.1 per state, offspring placed in random
order, heritable genes g and b) on a 20 × 16 = 320-cell grid with 320 food units per state. Arms: **T** (reputations
intact) and **X** (the lasts test's shuffled arm: a consulting individual reads a random other individual's view).
Labels are lineages only; behaviour comes from g and b.

| Part | Status before this test | Here |
|---|---|---|
| Lasts at 320 cells | **passed** (2026-12-22; D0 and Dhalf) | not rerun; its result is used |
| Arises at 320 cells | not tested (passed at 2,000) | **Part A** |
| Dilemma at 320 cells | not tested (mark from rung 17a2 at 2,000) | **Part B** |
| Run with invaders arising | not tested | **Part C** |

**Label.**
- **"Level 1 at 320 cells, against D0 and Dhalf"**, with the dilemma mark from Part B, if Parts A and C pass.
  Resistance to the invaders tested, not a general stability claim.
- Otherwise **"level 2 at 320 cells"** with the parts that passed named (arises, if Part A passed).
- If Part B fails, the dilemma mark reads "not shown at 320 cells".

## Part A: arises at 320 cells

The level-3 test's protocol at 2,000 cells (2% discriminators placed at random among defectors, with neutral marker
defectors placed the same way), scaled to 320 cells, with the lasts test's fixation measures.

**Trial.** A fresh start: 6 discriminators (genes (1, 0); DISC label), 6 neutral markers (genes (0, 0); ALLC label)
and 308 defectors (genes (0, 0); ALLD label), cells uniformly random, views all good, energy zero, as in the level-3
test (6 = 2% of 320, rounded down). Mutation off. Run until the discriminator group holds the whole population, the
marker group does, both are lost, the population dies out (fewer than 3), or G_MAX = 100,000 states (censored).
The 6 discriminators interact: this is growth from a few scattered individuals (the framework's "a few scattered
ones"), not from single lineages. **The start crashes:** with zero stored energy, the population falls from 320 to
about 50 within about 200 states (neutral pilot below), and most groups of 6 are lost within a few states; markers and
discriminators go through the same crash.

**Stage 0 (neutral calibration, sees no discriminator outcome).** Per arm, trials in which the DISC group also starts
as defectors (`disc_defect`), jobs of 100 (seeds 9,000,000 + i in T, 9,500,000 + i in X), in rounds of 30 jobs until 40
fixations or 30,000 trials. Gives ρ_M per group (half the Clopper-Pearson interval of the share of trials with a
fixation), costs and censored and extinct shares. **Block-position check:** two-sided exact binomial of DISC-group
against ALLC-group fixations; p < 0.05 stops the test. **K per arm:** the smallest multiple of 100 with K × (lower
bound of ρ_M) ≥ 40, at most 40,000. If an arm has more than 1% censored or fewer than 10 fixations, its criteria are
inconclusive.

**Trials:** K per arm, seeds 10,000,000 + i (T) and 10,500,000 + i (X), jobs launched in one random order (generator
seed 2); stage a1 runs the first half of each arm's jobs, then the interim check, then stage a2.

**Measures.**
- **R** = Σ discriminator-group individuals / Σ marker-group individuals at **state 200** over all trials (after a
  trial resolves, its counts at resolution are kept); states 50, 100, 400 and 1,000 reported. 95% interval by
  bootstrap over trials (10,000 resamples; generator seed 0 for T, 1 for X). A resample with 0 / 0 counts against a
  pass: as 0 for (a), as +∞ for (c1); x / 0 is +∞.
- Fixations f_C (discriminator group), f_M (marker group), u (censored).

**Criteria.**
- **(a) T:** lower 95% bound of R_T above 1.
- **(b) T, above the neutral rate:** f_C > f_M, one-sided exact binomial p < 0.05 with every censored trial counted as
  a marker fixation.
- **(b2) T, above rho_D:** the Clopper-Pearson lower 95% bound of the group fixation rate f_C / K_T, divided by 6
  (per founder), lies above the
  upper 95% bound of the lasts test's T-arm fixation rate of each invader, censored trials counted as invader
  fixations (D0: 0 of 12,700; Dhalf: 0 of 12,700; upper bound about 2.9 × 10⁻⁴). The protocols differ (here founders in
  a group of 6 that interact, in a defector population; there single founders in a cooperative one), so dividing by 6
  does not give the fixation chance of one isolated discriminator; the comparison is between these two registered
  protocols, and the per-founder rate is the conservative choice.
- **(c1) X, no discriminator advantage detected:** lower 95% bound of R_X at or below 1.
- **(c2):** lower 95% bound of R_T / R_X above 1 (arms resampled independently; a resample with an undefined R_T or
  R_X, or +∞ / +∞, counts as 0).

**Verdict order:** inconclusive (budget stop, an arm's neutral trials do not finish, more than 1% of an arm's trials
extinct); otherwise failed (stopped for futility); otherwise failed if a criterion missed; otherwise passed.

## Part B: dilemma at 320 cells (shuffled arm)

- **Within-group disadvantage:** 20 runs (seeds 950-969), X arm, fresh start with half discriminators (genes (1, 0))
  and half defectors, mutation off, 200 states. Measure: the discriminators' share of the population at state 200 (an
  extinct run counts as 1). Criterion: the upper 95% bound of the mean share (bootstrap over runs, 10,000 resamples,
  seed 0) below 0.5.
- **Group benefit:** 10 runs each (seeds 970-979) of all discriminators and all defectors, X arm, mutation off, 1,000
  states. Measure: mean population over states 501-1,000 (0 after an extinction). Criterion: the lower 95% bound of
  the difference (all discriminators minus all defectors; bootstrap, seed 1) above 0.
- **Dilemma: yes** if both hold.

## Part C: the run with invaders arising

**Start.** A fresh start like Part A's without markers: 6 discriminators (genes (1, 0)) among 314 defectors, cells
uniformly random.

**Dynamics.** Mutation on at rung 17a2's rule (each offspring mutates with probability 0.001, normal steps of 0.05 in
g then b, clipped to [0, 1]). **Immigration of the named invaders:** every 200 states from state 200 on, one
individual drawn uniformly is replaced by an exact immigrant, alternating D0 (genes (0, 0)) and Dhalf (half the
replaced individual's g and b), D0 first; the immigrant keeps the replaced individual's cell, energy and views. Each
kind arrives every 400 states: 499 immigrants per run (250 D0, 249 Dhalf; none at the last state, where it could
not reproduce). The rows recorded at an immigration state are taken just before the replacement. **Tagging:** at the first immigration every individual is
relabelled DISC (labels are bookkeeping); from then on D0-immigrant lineages are the ALLD block and Dhalf-immigrant
lineages the ALLC block; their sizes are recorded every 100 states (exposure check, reported).

**Runs.** 200 per arm, seeds 1000-1199; T and X share seeds (same start and immigration draws until the arms diverge).
Length **100,000 states** (the lasts test's trial horizon; about 10,000 mean lifetimes).

**Recorded.** Mean g every state; every 100 states the gene-state row (mean g, mean b, shares of discriminators,
unconditional cooperators, defectors, other), the immigrant lineages' sizes and the population.

**Floor and smoothed measure.** Floor 0.5 for mean g (residents at 320 cells hold g ≈ 1.0; with shuffled reputations
helping collapsed to about 0.01 in the pilot of the lasts test). w(s) = mean of mean g over states s − 999 .. s.
- A run has **risen** if w(s) ≥ 0.5 for some s ≤ 5,000.
- A run **holds** if w(s) ≥ 0.5 for every s from 5,000 to 100,000 and the mean g of the last 100 states is ≥ 0.5.
- A run whose population dies out does not hold, and counts against (L2); whether it had risen is judged on the
  states it lived, so a run that rose and then died out is a risen run that failed (Codex review).

**Criteria.**
- **(L1) T, holds once risen:** at least 10 T runs have risen, and at least 90% of the risen T runs hold.
- **(L2) X, the control loses it:** in at least 90% of X runs, mean g over the last 5,000 states is below 0.5.
- **(L3) T against X:** T runs that hold are more frequent than X runs that hold: one-sided Fisher exact p < 0.01.

**Part C passed** if (L1), (L2) and (L3) all hold.

**Reading of "starting rare" (the user's decision, 2026-12-22, after Codex flagged it as weaker than the Kanwal &
Gardner precedent, where 18 of 20 runs had to rise and hold; chosen over the strict reading and over a hedged label).** In this
model a scattered start of 6 is often lost by drift and the crash at the start, whatever helping does; how often
discriminators start to spread is what Part A tests against markers and the control. (L1) therefore asks whether
helping, once it has risen from the rare start, holds while defectors keep arising, and (L3) whether starting rare
gives holding runs more often with reputations than without. The **strict reading**, the share of all T runs that rise
and hold, is reported beside the verdict; it is not a criterion. 90% of risen runs is a descriptive bar, not a shown
rate. A pass with only a small strict share is reported as such: level 1 then means that helping, once risen from a
rare start, held, not that rare starts usually succeed.

**Recovery (entry check 7, reported):** per run the number of dips (w falling below 0.5 after state 5,000) and the
lowest w after state 5,000.

## Interim check and order

- **Futility (kill rule):** after stage a1, the T arm of Part A stops if f_C ≤ f_M and R_T ≤ 1 on its first half; it
  counts as failed (stopped for futility).
- **Budget:** at the same point, if the projected total (Stage 0 spent, Part A at a1's cost per trial, Part C at 400
  CPU-seconds per run, the benchmark's upper bound) exceeds 100 CPU-hours, stage a2 is not run and Part A is
  inconclusive; Parts B and C (fixed cost, at most about 45 CPU-hours) still run and are reported.
- **Order:** tests; Stage 0; a1; interim; a2; Part B; Part C; analysis. Each stage refuses to start before the
  stages it follows are complete, so no Part B or C outcome is seen before Part A is finished.
- Raw output `~/simulation_results/ir_level1/`; summaries in
  `ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level1/data/`.
- **Experiment hash:** the model, the lasts settings, the rung-17b runner (whose constants the model is called with),
  `level1.py` and the whole runner; every output file and summary carries it and is checked.
- **Hard stop:** one attempt. No other sizes, starts, floors, schedules, seeds or mutation rates.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

1 (cheating pays at the level reached): met in the lasts test's shuffled arm (D0 fixed in 51% of trials). 2 (ecology
produces the benefit): **missing**, b / c = 3 assumed. 3 (more food, not moved): missing for the same reason.
4 (protection acts many times per life): met. 5 (strict at least as good as lenient): unconditional cooperators lost
against markers in the lasts test (partial test); in Part C they can arise by mutation of b. 6 (evolving traits,
continuing mutation, half-hearted cheaters): **this is Part C** (g and b evolve; Dhalf immigrants and small-step
mutants are partial cheaters). 7 (recovery): Part C reports dips. 8 (control loses cooperation; tests finish): (L2)
and Stage 0.

## Pilot before registration (disclosed)

Run 2026-12-22, **no discriminator outcome seen.** (1) 600 neutral calibration trials in T (both tagged groups
defectors; seeds 91,000-91,599): 572 both lost, 15 marker-group and 13 DISC-group fixations, no extinctions; median
trial length 2 states, 90% within 42, at most 248; population at state 200 median 50 (minimum 11); about 0.3
CPU-seconds per trial. (2) Part C speed only (seeds 99,998-99,999, 3,000 states; only CPU time was read): about 0.6
CPU-seconds per 1,000 states at low population; at 320 individuals about 4 (lasts test).

## Forecast (before any registered data; subjective)

| Event | Chance |
|---|---|
| Stage 0 resolves, block check passes | 90% |
| (a) | 65% (depends on how often 6 scattered discriminators survive the crash and start to spread) |
| (b) | 65% |
| (b2) | 60% |
| (c1) | 90% |
| (c2) | 65% |
| Arises passed | about 55% |
| Dilemma at 320 cells | 80% |
| (L1): at least 10 risen | 75% |
| (L1): 90% of risen hold over 100,000 states with mutation and immigrants | 65% |
| (L2) | 90% |
| (L3) | 85% |
| **Level-1 label** | **about 25%** |

## Review (Codex, gpt-6.1-sol, medium, 2026-12-22, before registration)

Six findings, all addressed before any registered run. (1) The conditional reading of (L1) lets Part C pass with a
small share of successful rare starts, and a run that rose and then died out dropped out of the count: such runs now
count as risen runs that failed; the reading was put to the user, who chose it (section "Reading of starting rare").
(2) The experiment hash missed verdict functions and the rung-17b runner's constants: it now covers whole files.
(3) The immigrant count is 499, not 500, and rows are recorded before the replacement: stated. (4) The (b2) interval
is now exact for the group rate, divided by 6, and its wording narrowed. (5) Stages now refuse to start out of order;
the budget-stop scope is stated. (6) Tests added for chunk boundaries, late resolution, replacement of tagged
individuals, the rise boundary and extinction after a rise, and the Part C criteria. A targeted re-review found no
material defect; it noted that the stage prerequisites, the hash and the (b2) interval have no dedicated tests.

## How to run (repo root)

    ./.conda/bin/python -m pytest -n 8 ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level1/tests  # exit 0
    ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level1/run_all.sh
