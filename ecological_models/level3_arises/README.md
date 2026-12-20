# Level 3 ("arises") by the full test: Kanwal & Gardner and indirect-reciprocity rung 17b, pre-registration

**Status: DRAFT (2026-12-20), not agreed. No code written, no run made, nothing new seen.** Needs the user's
approval (CLAUDE.md section 3, point 8: both lines are at a hard stop) and a Codex review before it is called
done (section 4). It reopens two finished tests for one purpose only: adding the comparisons the research framework
(PredPreyGrass `RESEARCH_FRAMEWORK.md`, section 4, "Evolution") requires for **arises** that the original
registrations lacked. It changes no earlier verdict.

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

**Model.** `density_dependent_dispersal/kg_model.py` at the Stage M commit (0ec0c0f), the authors' life cycle: 50,000
breeders, n per patch, k = 100 clonal offspring each, survival 0.5 + 0.5(1 − z)·zbar times a patch factor
U(0.5, 1), density-dependent dispersal with cost c, breeders drawn from residents and immigrants.

**Changes (one flag, `lineage = True`; with it off the code must stay byte-identical to 0ec0c0f on the Stage M
paths, checked by test):**
1. A fourth juvenile and breeder column, the founder tag (0 resident, 1 helper founder, 2 marker founder), copied to
   offspring unchanged and moved with the row through the X shuffle, dispersal and breeder selection.
2. Mutation off (m = 0 for z, b1 and b2), so a lineage's z is its founder's z and later mutants cannot feed either
   class. The original runs had mutation on; this is the framework's "later mutation switched off" for invasion
   measures.
3. Empty-patch refill (the authors' rule draws a random z) gives z = 0 and tag 0 under this flag, and is counted.
   Expected about none (one refill in the 60 Stage M runs).
4. Per generation, record the number of breeders with tag 1 and with tag 2, and the net-cost share (Stage M's
   rec[5] / rec[6]) restricted to tag-1 juveniles.

**Start.** All residents z = 0, b1 = b2 = the authors' z*(n, c), tag 0. Then F helper founders (tag 1, z = z_h) and
F marker founders (tag 2, z = 0) replace breeder slot 0 in 2F distinct patches drawn uniformly at random without
replacement (seeded, first draws of the run), so every founder is alone in its patch among resident breeders.
Founders of both kinds are introduced at generation 0, the same number, the same placement rule, the same age.

**Cells.** (n, c) = (2, 0.8) and (5, 0.8), as Stage M.

**Helper value z_h.** Primary: the cell's Stage M T-arm endpoint mean z (equal-weight mean of the ten runs' zbar):
0.384 at n = 2 and 0.307 at n = 5 (computed from `data/stage_m_summary.json` when the code is written; the numbers
here are rounded and will be frozen to three decimals in the amendment that registers the code). Secondary (reported,
does not change the verdict): z_h = 0.1, a small step from no helping.

**Arms.** T (authors' model) and X (juveniles permuted across patches before survival, Stage M's shuffle). X removes
relatedness among patch-mates; as recorded for Stage M it also changes local genotype mix, competition and dispersal
evolution, here with dispersal genes frozen (no mutation), so the last of these does not apply.

**Stage 0, calibration of F (before Stage 1, sees no helper values).** Runs with two marker groups only (tags 1 and 2
both z = 0; no helpers), T arm, both cells, seeds 200-229, 200 generations, F = 500. For each candidate F in {100,
250, 500} (using the first F founders of each group, in draw order), compute the 95% run-bootstrap interval of
ln(Σ tag-1 breeders / Σ tag-2 breeders) at generation 100 (10,000 resamples, seed 0). **Rule:** F = the smallest
candidate whose interval half-width is at most 0.20 in both cells; if none, F = 500 and the half-width is reported.
The interval must contain 0 (a check of the tagging code; if it does not, stop and report).

**Stage 1 (the test).** For each cell, arm and z_h: 30 runs, seeds 300-329 (shared across arms and z values by label;
not paired draw by draw), 200 generations, F from Stage 0.

**Measures.** H_t and M_t = number of breeders with tag 1 and tag 2 at generation t. R = Σ_runs H_100 / Σ_runs M_100
(pooled over the 30 runs). 95% intervals by bootstrap over runs (10,000 resamples, seed 0), for R and for
R_T / R_X (runs resampled independently within each arm). Primary horizon t = 100; t = 25, 50 and 200 reported.

**Criteria, per cell (primary z_h):**
- (a) T: lower 95% bound of R_T above 1 (helper lineages grew faster than markers);
- (b) X: lower 95% bound of R_X at or below 1 (not shown to grow faster than markers);
- (c) lower 95% bound of R_T / R_X above 1.

A cell **passes** if (a), (b) and (c) hold. **Arises: passed** if both cells pass; **passed at one setting** if one
does; **failed** if neither. If a T or X run's marker total is 0 at t = 100 in more than 5 of 30 runs, the cell is
**inconclusive** (markers lost; the measure is unstable), whatever the ratio.

**Dilemma (reported with the level).** Registered as **yes** in a cell if (i) the net-cost share among helper
juveniles in T is at least 0.95 over generations 1-100 (inside a mixed patch a helper's own survival is lower than a
non-helper's), and (ii) in the X arm, R_X point estimate is at most 1 (with the mechanism off, helping does not pay);
the group benefit is built into the survival rule (a patch of helpers has higher survival). Otherwise "not shown".
Part (ii) does not establish a within-group disadvantage over the whole life cycle; (i) is the direct measure.

**Interim and kill rule.** After seeds 300-314 of every arm-cell-z combination: stop for futility if R_T (primary
z_h) is at or below 1.0 in both cells (pooled over those 15 runs; the reference is the same batch's markers). Stop for
error if any run crashed, or marker or helper totals are 0 at generation 0 (placement bug). The interim reads only
pooled H_100 and M_100 of the 15 runs.

**Compute.** About 0.35 s per generation for T and 0.75 s for X under load (Stage M): Stage 0 about 1 CPU-hour,
Stage 1 (240 runs × 200 generations) about 8 CPU-hours. Hard stop: one attempt.

**Forecast (before any data).** Stage 0 picks F = 250 or 500: 70%. (a) in both cells: 70% (the mean z rose from 0 to
0.355 within 1,000 generations in Stage M, so selection is strong; the risk is that a lone founder in its patch
gains less than the mutation-fed population did, through kin competition). (b) in both cells: 90%. Arises passed in
both cells: 60%. Dilemma yes in both cells: 85%.

## Part B: indirect reciprocity rung 17b, neutral markers and a single-change control

**Model.** `rung17b_imitation/model.py` at the 17b commit (eb3ea16), imitation off (`imit_p = 0`), which reproduces
rung 17a2 exactly: grid, energy, food, starvation, heritable help genes (g, b) with μ = 0.001 and σ = 0.05, offspring
placed in random order, q = 0.8, b / c = 3. Founder labels are lineages, never mutated.

**Change (one flag; with it off the outputs must equal 17b's on the same seeds, checked by test):** 17b's start has no
ALLC-labelled individuals. Under the flag, the ALLC label block is used as the **marker lineage**: 40 individuals with
genes (0, 0), identical to the resident defectors except for the label. The start is 40 discriminators (genes (1, 0),
DISC label), 40 markers (genes (0, 0), ALLC label) and 1,920 defectors (genes (0, 0), ALLD label), positions uniformly
random as in 17b. **Before coding, verify that on the genes branch the label affects nothing but the lineage
bookkeeping** (behaviour from genes only; a first read found labels used in audit counters, e.g. unable helps by
former-ALLD donors, and inability set by the energy store); start-consistency checks that tie the ALLC label to genes (1, 1) are
changed for this flag only and tested.

**Arms (both without imitation, so they differ only in the reputation information):**
- **A (test):** reputations intact.
- **S (shuffled):** 17b's shuffled arm (a discriminator consults the view of a uniformly random other individual
  instead of the recipient's), with imit_p = 0.

100 runs each, **seeds 5800-5899** (fresh), 1,000 states (17b's takeover was complete by state 1,000 in every run
that took over; median first state with mean g ≥ 0.8 was 45).

**Measures.** D_t and M_t = numbers of living DISC-label and ALLC-label (marker) individuals at state t. Primary
t = 1,000; t = 100 and 300 reported. Per run, the comparison is D_1000 against M_1000 (equal founder numbers, so
counts compare growth directly); ties (including both 0) are excluded.

**Criteria:**
- (a) A: D > M in at least 60 of 100 runs and an exact one-sided sign test (D > M against D < M, ties excluded)
  gives p < 0.01;
- (b) S: the same sign test gives p ≥ 0.05 (not shown to grow faster than markers);
- (c) the number of runs with D > M is larger in A than in S, exact one-sided Fisher test p < 0.01.

**Arises: passed** if (a), (b) and (c) hold; otherwise **failed**. An extinct run (population below 3) counts as a
tie. Runs that end early by error invalidate the arm (one repair, as 17a2).

**Dilemma (reported with the level).** Registered as **yes** if in S markers out-grow discriminators (sign test
M > D, p < 0.05; with the mechanism off, defectors living among discriminators do better), and the late mean
population in runs where discriminators took over in A exceeds that of S runs (all-defector groups smaller; 17b:
1,621 against 625). Otherwise "not shown".

**Interim and kill rule.** After seeds 5800-5849 in both arms: stop for futility if D > M in fewer than 25 of the 50
A runs; stop for error on any crash or a start that does not hold 40 / 40 / 1,920.

**Compute.** Rung 17a2's test runs took about 760 s per 4,000 states (17b: 38.1 CPU-hours for 300 runs); 1,000 states
about 190 s, so A about 5 CPU-hours and S less. Hard stop: one attempt; no other starts, fractions or seeds.

**Forecast (before any data).** (a): 85% (17b A took over in 73/100 from the same start, and markers are defectors,
which lose in those runs). (b): 90% (17b's shuffled arm: 0/100 takeovers). Arises passed: 80%. Dilemma yes: 85%.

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
