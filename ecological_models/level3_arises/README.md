# Level 3 ("arises") by the full test: Kanwal & Gardner and indirect-reciprocity rung 17b, pre-registration

**Status: done (run 2026-12-20). Part A (Kanwal & Gardner): arises passed in both cells, dilemma yes: level 3,
dilemma. Part B (IR rung 17b's model): arises passed, dilemma not shown in this test: level 3. Details: `RESULTS.md`.**
Registered as revision R1 (agreed with the user 2026-12-20) with amendment A1 (code fixes after the Codex review, no
design change; end of this file), before any registered run. Part A helper outcomes were seen in a reviewer's pilot
(section "Disclosure and review findings"); Part B outcomes were not. It reopened two finished tests for one purpose
only: adding the comparisons the research framework (PredPreyGrass `RESEARCH_FRAMEWORK.md`, section 4, "Evolution")
requires for **arises** that the original registrations lacked. It changes no earlier verdict.

## Why

The re-grade of 2026-12-19 (PredPreyGrass `REGRADE_2026-12-19.md`) put both entries at "none; partial tests point
to level 3 (dilemma: yes)". In both, cooperation rose in the registered runs; what was missing was protocol, not
biology:

| Entry | Already shown | Missing for "arises" (framework section 4) |
| --- | --- | --- |
| Kanwal & Gardner (2022), `density_dependent_dispersal/` | From z = 0 everywhere, help fed by mutation (about 50,000 mutants a generation) rose to the endpoint in 10/10 runs per cell; 0/10 with juveniles shuffled across patches | Rare lineages (single founders, placed in advance) compared with **neutral markers introduced the same way**; the original was establishment from a low start of the whole population |
| Indirect reciprocity rung 17b, `nowak_mechanisms/indirect_reciprocity/ladder/rung17b_imitation/` | From 2% discriminators placed at random, takeover in 73/100 (no imitation) and 71/100 (imitation), 0/100 with shuffled reputations | **Neutral markers** at the same 2%; a shuffled arm that differs from the test arm in **one** thing (17b's shuffled arm also had imitation on) |

Framework definition tested here: *rare cooperators' lineages grow faster than neutral marker lineages introduced the
same way (same number, placement and ages), and with the mechanism removed or its information shuffled they do not.*

**What a pass would and would not show.** A pass in a model gives that model **"level 3, dilemma: yes"** with
"lasts: not tested" (Kanwal & Gardner) or "lasts: not established" (rung 17b, whose lasts evidence is partial). It
would be the project's first entry that reaches a level by the full test. It is not progress in PredPreyGrass: both
are simple or ecological models (fixed breeder number for Kanwal & Gardner; an assumed benefit of 3x the cost in rung
17b), so the core test of PredPreyGrass CLAUDE.md section 6 does not apply and is not touched. A fail would show that
the pointers to level 3 rested on the weaker comparisons.

**Entry checks (CLAUDE.md section 3, point 2)**, for the record; this is a protocol completion of existing models,
not a new design. 1 (cheating pays at the level reached): Kanwal & Gardner met (net direct cost share 1.00 at the
endpoint); rung 17b met in the shuffled arm (defectors take over). 2 (the ecology produces the benefit): Kanwal &
Gardner met (survival of patch-mates); rung 17b **missing** (b / c = 3 assumed). 3 (more food, not moved): Kanwal &
Gardner met; rung 17b missing (transfer). 4 (protection acts many times per life): rung 17b met (reputation per
encounter); not applicable to kin. 5 (strict at least as good as lenient): rung 17b met in 17a2 (unconditional share
fell to 0); n/a for kin. 6 (evolving traits, continuing mutation): both met in the original runs; **here mutation is
off in Kanwal & Gardner by design** (see below). 7 (recovery): not tested. 8 (control loses cooperation; tests
finish): met in both originals; the neutral-marker trials here end at a fixed horizon, so they finish by construction.

## Part A: Kanwal & Gardner, rare helper lineages against neutral markers

**Model and code.** `density_dependent_dispersal/kg_lineage.py` (runner `run_lineage_test.py`, tests
`tests/test_kg_lineage.py`, `tests/test_run_lineage_test.py`): `kg_model.step` (hash 0b0df2bb174d5bf8, the Stage M
code) with a fourth column on every row, the **founder id** (0 resident, 1..F helper founders, F+1..2F marker
founders), copied to offspring and moved with the row through shuffle, survival, dispersal and breeder selection.
Every random draw is made in the same order as `kg_model.step`; a test checks that the first three columns follow
`kg_model.step` exactly on the same seed, T and X paths, with and without mutation. b1 and b2 mutate at rate m, z at
a separate rate m_z. An empty-patch refill keeps its random draw but gives z = 0 and id 0, and is counted.

**Burn-in (R1, review finding 1).** One per cell: from b1 = b2 = z*(n, c), z = 0 and id 0 everywhere, 5,000
generations with b1 and b2 mutating at the authors' rate (0.01, steps of ±0.05) and z not mutating, under the authors'
density-dependent dispersal rule. Seeds 400 (n = 2) and 401 (n = 5). The final state is the resident population of
every run of the cell, both arms (with z = 0 everywhere, shuffling juveniles changes nothing, so one burn-in serves
both). Reported, not tested: mean b1 and b2 in the two halves of the last 1,000 generations, the dispersal rate,
refills and the spread of b1 and b2. Residents keep their individual b1 and b2 values.

**Start of a test run.** The cell's burn-in state, all mutation off. F helper founders (z = z_h) and F marker founders
(z = 0) take over the z and id of breeder slot 0 in 2F distinct patches drawn uniformly without replacement from a
separate generator (seed + 2,000,003); each keeps the b1 and b2 of the breeder it replaces. The first F drawn patches
get the helpers, the next F the markers. Founders of both kinds: same number, same placement rule, same age, same
dispersal-gene distribution. Placements are identical across arms and z values for the same seed.

**Cells.** (n, c) = (2, 0.8) and (5, 0.8). **Helper value z_h.** Primary: the cell's Stage M T-arm endpoint mean z
(equal-weight mean of the ten runs' zbar, three decimals, read from `data/stage_m_summary.json` by the runner): 0.384
at n = 2, 0.307 at n = 5. Secondary (reported, does not change the verdict): z_h = 0.1.

**Arms.** T (the authors' model) and X (juveniles permuted across patches before survival, Stage M's shuffle). X
removes relatedness among patch-mates and, because a helper's cost is (1 − z)·zbar with zbar near 0 when helpers are
rare and scattered, **it removes the cost and the benefit together**: rare helpers are close to neutral in X by
construction (review finding 2). X also changes kin competition and drift (finding 3).

**Stage 0, calibration of F (sees no helper values).** Two marker groups only (ids 1..500 and 501..1000, all z = 0),
**both arms**, both cells, seeds 200-229, 200 generations, F = 500. For each candidate F in {100, 250, 500} (the
first F ids of each group), the 95% run-bootstrap interval of ln(Σ group-1 breeders / Σ group-2 breeders) at
generation 100 (10,000 resamples, generator seed 0; resamples with an empty group dropped and counted). **Rule:** F
= the smallest candidate whose half-width is at most 0.20 in all four cell-arm combinations; if none, F = 500 and the
half-widths are reported. Whether each interval contains 0 and the number of runs with an empty group are reported
only (twelve nested intervals; the tagging is checked by unit tests).

**Stage 1 (the test).** For each cell, arm and z_h: 30 runs, seeds 300-329, 200 generations, F from Stage 0. Run in
two halves (seeds 300-314, then 315-329) around the interim check.

**Measures.** H_t and M_t = breeders descending from helper and marker founders at generation t. R = Σ_runs H_100 /
Σ_runs M_100. 95% intervals by run bootstrap (10,000 resamples, generator seed 0; resamples with Σ M = 0 dropped and
counted), for R in each arm and for R_T / R_X (arms resampled independently). Primary horizon t = 100 (unchanged
from the first draft); t = 25, 50 and 200 reported.

**Criteria, per cell (primary z_h):**
- (a) T: lower 95% bound of R_T above 1;
- (b) X: lower 95% bound of R_X at or below 1 (the framework's literal "they do not"; near-automatic here, see Arms);
- (c) lower 95% bound of R_T / R_X above 1 (the substantive control).

A cell **passes** if (a), (b) and (c) hold. **Arises: passed** if both cells pass, **passed at one setting** if one,
**failed** if neither. A cell with more than 5 of 30 runs ending with no marker breeders at t = 100 in either arm
is **inconclusive**.

**Dilemma (R1, review finding 2), measured with the mechanism off and helpers common.** Per cell, 10 runs (seeds
500-509, 100 generations) of the X arm from the burn-in state with half of all breeders, drawn uniformly (generator
seed + 3,000,017), turned into helpers (z = z_h primary), all mutation off. **Within-group disadvantage:** the
helper share of breeders at generation 100, averaged over the 10 runs, has a run-bootstrap upper 95% bound below 0.5.
**Group benefit:** from the survival rule, a patch of helpers survives at 0.5 + 0.5(1 − z_h)z_h > 0.5, the rate of a
patch without helping (holds for any z_h in (0, 1); recorded, not simulated). **Dilemma: yes** if both hold.
The earlier net-cost share (1.00 for any z_h above about 0.01, because of clonal siblings) is reported only.

**Interim and kill rule (R1, finding 9).** After seeds 300-314 of every combination: for each cell, if R_T (primary
z_h, pooled over those 15 runs, the same batch's markers as reference) is at or below 1.0, that cell stops (its
remaining runs are not made; it counts as not passing). If both cells stop, the part stops. The check reads only
pooled H_100 and M_100.

**Compute.** Measured here (one process): 0.46 s per generation in T, 0.75 s in X. Burn-in 2 × 5,000 generations,
about 1.3 CPU-hours; Stage 0 120 runs × 200 generations, about 4 CPU-hours; Stage 1 240 runs × 200 generations,
about 8 CPU-hours; dilemma 20 runs × 100 generations, under 1 CPU-hour. Hard stop: one attempt.

**Forecast (R1, made after the disclosed pilot, which ran fixed dispersal).** Burn-in leaves b1 ≠ b2 (density
dependence active): 90%. Stage 0 picks F = 500: 60% (X drifts more). (a) at n = 2: 85%; at n = 5: 35%. (c) given (a):
80%. Arises passed in both cells: 25%; in at least one: 70%. Dilemma yes in both cells: 85%.

## Part B: indirect reciprocity rung 17b, neutral markers and a single-change control

**Model and code.** `nowak_mechanisms/indirect_reciprocity/ladder/level3_markers/` (`model.py`, a copy of rung 17b's
model with two flags; runner `run.py`; tests in `tests/`). Rung 17b's setting with imitation off (`imit_p = 0`, which
is rung 17a2 exactly): grid 50 × 40, energy, food, starvation, heritable help genes (g, b) with μ = 0.001 and σ = 0.05,
offspring placed in random order, q = 0.8, b / c = 3. Founder labels are lineages, never mutated. Flag `markers`:
the ALLC label block starts with genes (0, 0). With both flags off, outputs equal rung 17b's model on the same seed
(test). **Labels are bookkeeping only** on this branch (review, item 14: behaviour from g and b; survival a binomial
per block; labels used for counters). Because individuals are indexed by label block, a run with markers and the same
run without them use the same random draws on different individuals from the second step on, so index order could
still favour a block; the calibration stage tests this.

**Start.** 40 discriminators (genes (1, 0), DISC label), 40 markers (genes (0, 0), ALLC label) and 1,920 defectors
(genes (0, 0), ALLD label), positions uniformly random as in 17b. The 40 discriminators interact with each other:
this is growth from a 2% group placed at random, not from single lineages (17b's screens found takeover in 0-2 of 4
runs from 0.5%).

**Stage 0, calibration (R1).** Flag `disc_defect`: the DISC block also starts as defectors, so both tagged groups
are neutral. Test arm, 100 runs, seeds 5900-5999, 1,000 states. **Rule:** a two-sided exact sign test of D against M
at state 1,000 (ties excluded) with p < 0.05 stops Part B (block position biases the comparison).

**Arms (both without imitation, so they differ only in the reputation information):** A (test, reputations intact)
and S (17b's shuffled arm: a discriminator consults the view of a uniformly random other individual instead of the
recipient's). 100 runs each, seeds 5800-5899, 1,000 states, in two halves (5800-5849, then 5850-5899) around the
interim check.

**Measures.** D_t and M_t = living DISC-label and ALLC-label individuals at state t; primary t = 1,000, t = 100 and
300 reported. Per run, D_1000 against M_1000; ties (including both 0, and extinct runs) excluded.

**Criteria:** (a) A: D > M in at least 60 of 100 runs and an exact one-sided sign test p < 0.01; (b) S: the same
test p ≥ 0.05 (non-significance; S is expected to favour markers); (c) runs with D > M more frequent in A than in S,
exact one-sided Fisher test p < 0.01 (the arms share seeds and starting layouts, which the test ignores; conservative).
**Arises: passed** if (a), (b) and (c) hold; otherwise **failed**.

**Dilemma.** **Yes** if in S markers out-grow discriminators (one-sided sign test M > D, p < 0.05: with the
mechanism off, defectors living among discriminators do better) **and** the mean population over the last 100 states
of A runs in which discriminators took over (17b's rule on the last 100 states: mean g ≥ 0.8 and discriminator share
≥ 0.8) exceeds that of S runs. The second part is measured with the mechanism on and is reported as such.

**Validation (R1, review finding 7): reduced, registered here.** Rung 17b's full validator is tied to its own run
records (its start check assumes ALLC = (1, 1)). Each run passes the model's own in-run checks (including the label
mutation check) and `validate_run`: shapes; label counts non-negative, ALLD + ALLC ≤ n ≤ capacity; after an
extinction all counts 0 and gene states NaN; live gene states in [0, 1] with class shares summing to 1; state 0
equal to the registered start (or the calibration start); gene audit consistent (mutants ≤ eligible births,
consultations ≤ encounters, helps + execution failures = intended helps).

**Interim and kill rule.** After seeds 5800-5849 in both arms: stop for futility if D > M in fewer than 25 of the
50 A runs. Any crash or failed validation stops the stage.

**Compute.** Measured here (one process, first 100 states): about 0.18 s per state in A, 0.03 s in S. About 5
CPU-hours for A, 1 for S, about 1 for the calibration. Hard stop: one attempt; no other starts, fractions or seeds.

**Forecast (before any Part B data).** Calibration passes: 85%. (a): 85%. (b): 90%. Arises passed: 75% (including the
calibration). Dilemma yes: 85%.

## How to run (user's machine, repo root; amended in A1)

1. `./.conda/bin/python -m pytest -n 8 ecological_models/density_dependent_dispersal/tests
   ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level3_markers/tests
   ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17b_imitation/tests` (exit code 0).
2. Part A: `./.conda/bin/python -m ecological_models.density_dependent_dispersal.run_lineage_test <stage>` for the
   stages `burnin`, `0`, `1a`, `interim`, `1b`, `dilemma`, `analyse` in this order (the stage is a command-line
   argument; no file is edited between stages). `1b` refuses to run if the interim check stopped both cells.
3. Part B: `./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level3_markers.run
   <stage>` for `0`, `1a`, `interim`, `1b`, `analyse`.
4. Commit the summaries in `data/` (raw output stays under `~/simulation_results/`); results go to `RESULTS.md` in
   this folder.

## Reporting

Each part reports arises as passed, failed or inconclusive, with "lasts" unchanged from the re-grade (Kanwal &
Gardner: not tested; rung 17b: not established) and the dilemma mark. Results go to `RESULTS.md` in this folder, the
two module RESULTS files get a pointer, the re-grade is updated in a dated addendum, and the site's Experiment Map
entry is changed only after the user agrees with the reading.

## What is not decided here

Lasts and level 1 for either model, other cells or starts, a port to PredPreyGrass. Each would need a separate
proposal and the user's approval.

## Disclosure and review findings (2026-12-20, after the draft and code, before any registered run)

**Helper outcomes for Part A have been seen.** The independent review (a fresh agent standing in for Codex, asked
only to review) wrote its own tagged copy of the model and ran about 30 runs with helper lineages (n = 2 and 5,
c = 0.8, F = 250, seeds 1-16, outside every registered range; script `kgtag.py` in the session scratchpad, not
committed). Reported to me and read: at t = 100, helpers / markers about 5-10 at n = 2 (e.g. 1,914 / 217), about
1.00 at n = 5 (2,612 / 2,601 over 10 runs; about 1.2 at t = 200 over 6 runs); X at n = 2 (4 runs) scattered around
1 (199/388, 172/138, 47/171, 387/46). Those runs used this draft's resident dispersal genes (b1 = b2 = z*), i.e.
fixed dispersal (finding 1 below), so they are runs of a different dispersal rule than the authors' model, but
they are informative about Part A. Any change of horizon, cells or bars for Part A made from now on is made after
seeing outcomes and must be reported as such. Part B: no outcome has been seen.

**Findings that change the design (to be resolved with the user before registration):**
1. b1 = b2 = z* with mutation off makes the dispersal rule D = (P − k/2)(b2 − b1)/(k/2) + b1 equal b1 at every
   density (`kg_model.py`, step 3): Part A as drafted tests fixed dispersal, not the authors' density-dependent
   model. Needs evolved resident b1, b2 (e.g. a burn-in at z = 0 with mutation on b1, b2 only) or relabelling.
2. In X the helper's cost (1 − z)·zbar vanishes with zbar near 0, so helpers are neutral by construction: criterion
   (b) passes almost automatically and dilemma part (ii) is close to a coin flip; dilemma part (i) is 1.00 for any
   z_h above about 0.01 (clonal siblings). The control's work is done by (c); the dilemma needs a separate measure
   with the mechanism off and helpers common.
3. Stage 0 calibrates F in T only; drift in X is several times larger. Calibrate in both arms.
4. The rationale "z rose to 0.355 in 1,000 generations, so selection is strong" is wrong: mutation alone pulls z
   towards 0.5. Forecasts for Part A to be restated (with the disclosure above).
5. This README is behind the code (commit c60e131): founder ids 1..2F, placement from a separate generator, the
   Stage 0 zero-interval check report-only, and Part B's block-position calibration (Stage 0, seeds 5900-5999).
6. Part B dilemma part 2 not implemented as written (mean population over all runs, no A vs S comparison), and it
   is a mechanism-on measure.
7. Part B's runner skips rung 17b's validator (its start check assumes ALLC = (1, 1)); port it with the start row
   changed for markers.
8. Part B shows growth from a 2% group of 40 interacting discriminators, not from single lineages; say so.
9. Part A's interim rule (stop only if R_T ≤ 1 in both cells) is nearly inert; needs a per-cell rule.
10-13 (minor): zero-marker rule folded into Stage 0; bootstrap resamples with zero markers dropped and counted;
   Part B (b) is a non-significance criterion, (c) is the control; the Fisher test ignores shared starting layouts
   (conservative).
Confirmed by the review: on the genes branch labels are bookkeeping only (behaviour from g, b; survival per block
binomial); the shuffled arm with imit_p = 0 differs from the test arm in one thing; the quoted numbers (z_h, refill
count, speeds, rung 17b and 17a2 figures, kg_model.py hash) are correct.

## Revision R1 (2026-12-20, the user chose option 1: keep Part A with full disclosure)

Changes from the first draft, all made after the disclosed Part A pilot: burn-in of the dispersal genes (finding 1);
X described as removing cost and benefit together, (c) named the substantive control, dilemma measured in a separate
common-helper X run (finding 2); Stage 0 in both arms (finding 3); forecasts restated and the wrong rationale removed
(finding 4); text synced with the code (finding 5); Part B dilemma implemented as written and labelled (finding 6);
reduced validation registered (finding 7); group start stated (finding 8); per-cell interim rule (finding 9); bootstrap
drops and counts empty-marker resamples (finding 11). **Unchanged:** cells, helper values, seeds, founder rule,
primary horizon t = 100 and the bars of (a)-(c) in both parts.

## Amendment A1 (2026-12-20, before any registered run): code fixes after the Codex review

Codex review of R1 (gpt-6.1-sol, medium), one full review and two targeted re-reviews. Findings and fixes, none of them
a change to the registered design:
1. Part B's provenance hash covered the whole runner, including the stage setting, so outputs of one stage were
   rejected by the next. Now: the model code, every registered setting (including rung 17b's parameters) and the
   source of the job function; not the stage, workers or paths. The stage is a command-line argument in both parts.
2. Part A's analysis could crash when every marker was lost, before reaching the registered "inconclusive"; now
   inconclusive is decided first, on marker loss only (as registered). R_X = 0 with R_T > 0 gives (c) passed.
3. Part B's Fisher test (criterion c) counted ties as non-wins; the registration excludes ties (as in the sign tests).
   Now the 2 × 2 table is wins and losses per arm. Codex's example where this changes the verdict is a unit test.
4. Both job queues kept launching after a failure. Now at most WORKERS jobs are in flight and a new one is submitted
   only after every finished job succeeded, so a failure stops all launching (running jobs finish).
Tests: 47 for the two parts and 594 of rung 17b pass on the pinned Python 3.11 (exit code 0).

**Order of the parts (the user's choice, 2026-12-20):** Part A is run first. Part B, whose outcomes are unseen, has not
been run; an earlier note that its summaries were committed was mistaken (no Part B run was made).
