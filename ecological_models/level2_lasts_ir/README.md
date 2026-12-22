# Indirect reciprocity: does helping last? Level 2 ("lasts") by the full test, pre-registration

**Result (2026-12-22): PASSED, level 2 at 320 cells against D0 and Dhalf** (in the intact world 0 invader fixations against 46 and 42 neutral-marker fixations; with reputations shuffled both spread); ALLC selected against in the intact world (partial test). Details and a four-panel figure: [`RESULTS.md`](RESULTS.md).

**Status: REGISTERED 2026-12-22, after the Codex review below and before any registered run.** Approved as a line by the user on 2026-12-22 ("go ahead with the
indirect reciprocity lasts test"), after the proposal that ranked it first among older entries to re-test under the
framework. Reopens the indirect-reciprocity ladder (closed 2026-12-02) for this one test (PredPreyGrass CLAUDE.md
section 3, point 8).

**Duration and chance first.** Expected about 100-150 CPU-hours (budget 250), about 4-6 hours of wall time on 30 workers.
Chance that lasts passes against unconditional defectors and half-helpers (the label): about 60%; that unconditional
cooperators are also selected against in the intact world (a partial test, see below): about 30%. Chance that this moves the project's target (level 1 among predators in PredPreyGrass):
about 3-5%: an ecological model outside PredPreyGrass, with the benefit of help assumed at 3 times its cost. What else
it is for: the indirect-reciprocity entry already reached level 3 ("arises", 2026-12-21); a pass here would make it the
first non-kin mechanism with both halves tested by the full protocol, and the next step would be its level-1 run. A
failure against unconditional cooperators would locate the known weak spot of indirect reciprocity in this model.

## Question

Framework (PredPreyGrass `RESEARCH_FRAMEWORK.md`, section 4, Evolution): *in a resident cooperative population, each
invader of the named set, introduced rare and repeatedly, (a) does not grow faster than neutral markers introduced the
same way and (b) fixes less often than they do; with the mechanism removed or shuffled, the same invaders grow and take
over.* Fixation is measured with mutation off. The re-grade of 2026-12-19 listed what the ladder lacked for lasts:
"no repeated rare introductions of named invaders against neutral markers (defectors start at 10% and arise by
small-step mutation)". This test adds exactly that.

## Model and size

Rung 17a2's model (`ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17a2_random_placement/`), the
model of the level-3 test's Part B with imitation off: a wrap-around grid, located food in catches of 8, foraging
movement, help paid from the store (b / c = 3), energy, starvation, background death 0.1 per state, births into free
cells near the parent in random order, local observation, private views, standing assessment, q = 0.8, heritable
help genes g (help to those seen as good, or when not consulting) and b (to those seen as bad).

**One change: the grid is 20 × 16 = 320 cells instead of 50 × 40 = 2,000**, with the same food per cell (320 units per
state) and every other setting unchanged. Reason: fixation of one lineage in 2,000 cells cannot be reached in time
(about 0.1 CPU-seconds per state and fixation times of tens of thousands of states); at 320 cells a state costs about
0.004 CPU-seconds and neutral fixations take 2,000-5,500 states (pilot below). **Every verdict is for 320 cells.**
The arises result (2,000 cells) is not combined with this one into level 1; that would need arises at 320 cells too.

## Code

`ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level2_lasts/`:
- `model.py`: a copy of `level3_markers/model.py` whose `run_sp` also takes a saved state (`init`) and `reseed`.
  Without them every path equals level3_markers' (test); a run continued from a returned state equals the
  uninterrupted run (test). With a saved state the first transition is not a first generation (no view reset).
- `lasts.py`: burn-ins, trial states, trials. `run_lasts.py`: stages and analysis. Tests in `tests/`.

Labels are lineages only (behaviour comes from g and b; level-3 test, review item 14). In a trial the invader founder
is the ALLD label block (one individual), the marker founder the ALLC label block (one individual), all residents the
DISC block. Mutation is off in trials (genes and labels), so the population is closed and loss and fixation of a
lineage are absorbing.

## Arms

**T** (reputations intact) and **X** (rung 17a2's shuffled arm: a consulting individual reads the view of a uniformly
random other individual instead of its own view of the recipient). Both start from the same resident states (evolved
in T). X removes the information the mechanism uses and changes nothing else; residents keep their genes. X therefore
tests invasion while the resident's helping no longer tracks reputation (as in the Kanwal & Gardner test, invasion
during the collapse of a helping population).

## Resident populations

**Five burn-ins** at 320 cells (seeds 7100-7104): rung 17a2 exactly (start 10% ALLC, 80% DISC, 10% ALLD, μ = 0.001,
σ = 0.05), 4,000 states. Trial i uses burn-in i mod 5. Saved: the whole state (views, energy, cells, food stock, genes).

- **Gate:** every burn-in meets rung 17b's takeover rule on its last 1,000 states (mean g ≥ 0.8 and discriminator
  share ≥ 0.8). Otherwise stop and report (the small world does not keep the helping the claim is about).
- **Stationarity reference:** from each final state, a run with mutation off and no tags over the trial horizon
  (G_MAX = 100,000 states). Floor: every 1,000-state window of mean g stays at least the starting mean g minus 0.05.
  If any breaches it, the T verdicts are **inconclusive (resident not stationary)**.

## Named invader set and neutral markers

Each trial draws two distinct residents uniformly (generator seed = trial seed + 2,000,003): the first becomes the
invader founder, the second the marker founder. Both keep the replaced resident's cell, stored energy, the views they
hold and the views others hold of them; only the genes of the invader change.
- **D0, unconditional defector:** (g, b) = (0, 0).
- **Dhalf, partial cheater:** (g/2, b/2) of the replaced resident.
- **ALLC, unconditional cooperator** (a cheater of the mechanism: helps those seen as bad, so it does not enforce
  reputations and could let defectors back in by drift): (1, 1).
- **M, neutral marker:** the replaced resident's own genes; only the label changes.

**Not in the set.** Fake signals or tags: there are none in this model (views are private, formed by observation).
**ALLC is not part of the label (changed after the Codex review, before any invader outcome).** ALLC is tested on
(a) and (b) in T like the others, but the control criteria (c1, c2) cannot apply to it: with the information shuffled,
ALLC still pays for helping more often than residents, so no control is expected to make it spread. The framework
requires the mechanism-off comparison for each invader in a lasts claim, so a pass of (a) and (b) for ALLC is reported
as a **partial test** ("selected against in the intact world, no control"), never as lasts. X runs for ALLC are
reported descriptively. Whether ALLC lets defectors back in by drift is the question of a later level-1 run with
mutation.

## Trials and measures

One **trial** = a copy of a burn-in state with one invader founder and one marker founder, mutation off, run until
both tagged lineages are lost, one holds the whole population (fixed), the population dies out (fewer than 3), or
G_MAX = 100,000 states (censored). Every launched trial stays in the accounting.

- **Growth (a, c1):** R = Σ invader-lineage individuals / Σ marker-lineage individuals at **state 200**, over all
  trials of the combination (after a trial resolves, its counts at resolution are kept); 95% interval by bootstrap
  over trials (10,000 resamples, generator seed 0; a resample with no marker individuals counts against a pass).
  State 200 is about 20 mean lifetimes (background death 0.1 per state) and 5-10% of the neutral fixation times seen
  in the pilot; states 50, 100 and 400 are reported.
- **Fixation (b, c2):** f_I, f_M = trials in which the invader or the marker fixed, u = censored. Exact binomial on
  f_I out of f_I + f_M against 1/2, one-sided.
- **Censoring bounds:** a fixation criterion **passes** if it holds with every censored trial counted against it (T:
  as invader fixations; X: as marker fixations), **fails** if it misses even with every censored trial counted for it,
  and is otherwise **inconclusive**. In T a pass also needs at least 10 marker fixations; with fewer and no clear miss,
  (b) is inconclusive.
- **Extinctions:** counted separately, excluded from the tests; more than 1% of a combination's trials makes its
  verdict inconclusive.

## Stage order and sample size

1. **Burn-ins and stationarity references** (gate above).
2. **Stage 0, neutral calibration (sees no invader outcome).** Per arm, trials with two marker founders (one in each
   tagged label block) in jobs of 100 (seeds 7,000,000 + i in T, 7,500,000 + i in X), in rounds of 30 jobs until at
   least 40 fixations or 30,000 trials, or until burn-ins, references and Stage 0 together have used 40 CPU-hours (then
   that arm does not resolve). Gives ρ_M per founder (Clopper-Pearson interval for the share of trials in which either
   marker fixed, halved; approximate, because Stage 0 stops on a fixation count), trial costs, censored and extinct
   shares. **Block-position check:** a two-sided exact binomial test of fixations by the ALLD-block marker against the
   ALLC-block marker; p < 0.05 stops the test. A non-significant result means no bias was detected, not that none
   exists; growth by block is reported.
3. **K per arm:** the smallest multiple of 100 for which the expected number of marker fixations at Stage 0's lower
   bound of ρ_M is at least 40, at most 40,000. If Stage 0 has more than 1% censored trials or fewer than 10 fixations in
   an arm, that arm's combinations are not run and their criteria are **inconclusive (neutral trials do not finish)**.
   If the projected total (at Stage 0's neutral cost per trial) exceeds the budget, all K are scaled down by one factor
   (whole jobs). The 250 CPU-hour budget is checked here and at the interim; it is not a hard cap on stage 2a.
4. **Part 2:** per arm and invader, K trials (seeds 8,000,000 + 100,000 × combination index + i), jobs launched in one
   random order (generator seed 1). Stage 2a runs the first half of each combination's jobs in that order; then the
   interim check; then stage 2b the rest.

## Criteria (per invader)

- **(a) T:** upper 95% bound of R_T below 1.
- **(b) T:** f_I below f_M: one-sided exact binomial p < 0.05, at least 10 marker fixations, holding under the
  censoring bound.
- **(c1) X:** lower 95% bound of R_X above 1 (D0 and Dhalf).
- **(c2) X:** f_I above f_M: one-sided exact binomial p < 0.05, holding under the censoring bound (D0 and Dhalf).

**Per invader**, in this order: **inconclusive** if the interim budget check stopped Part 2, an applicable arm could not
run because its neutral trials do not finish, the resident is not stationary (T), or more than 1% of an applicable
arm's trials died out; otherwise **failed (stopped for futility)** if the futility rule stopped it; otherwise **failed**
if a criterion missed (a missed (c1) or (c2) is "failed: the control did not separate"); otherwise **inconclusive** if a
fixation criterion is undecided under the censoring bounds or too few marker fixations; otherwise **passed**. **Label:**
"level 2 at 320 cells, against D0 and Dhalf" if lasts passed against both; ALLC's result is reported beside it as a
partial test. The dilemma mark stays "yes" (from rung 17a2's shuffled arm, re-grade of 2026-12-19); the X results for D0
are reported as a further, descriptive dilemma measure.

## Interim checks

- **Futility (registered kill rule):** after stage 2a, a T combination is stopped if f_I ≥ f_M and R_T ≥ 1 on its
  first half; it counts as failed (stopped for futility).
- **Budget:** at the same point, if the projected total exceeds 250 CPU-hours, stop and report (criteria inconclusive).
- **First look at about 10%** of Part 2: the first 10% of jobs in the registered launch order (a set fixed in advance,
  stage `firstlook`, which reports only once all of them have finished): pooled R and fixation counts per combination,
  reported to the user with a new prediction and continue/stop advice. It informs the user only.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

1 (cheating pays at the level reached): met in rung 17a2's shuffled arm (defectors take over 100/100). 2 (ecology
produces the benefit): **missing**, b / c = 3 assumed (as a plain transfer cooperation collapsed, rung 16b). 3 (more food,
not moved): missing for the same reason. 4 (protection acts many times per life): met (reputation per encounter).
5 (strict at least as good as lenient): tested here through ALLC. 6 (evolving traits, continuing mutation): residents
evolved with mutation; trials have mutation off by the framework's rule; continuing mutation is the later level-1 run.
7 (recovery): not tested. 8 (control loses cooperation; tests finish): the control loses helping (rung 17a2); whether
neutral trials finish is Stage 0's gate.

## Review (Codex, gpt-6.1-sol, medium, 2026-12-22, before registration)

Nine findings, all fixed before any registered run, with tests: growth counts after a fixation depended on chunk size
(now the counts at resolution are kept, as registered); the analysis could not report a budget stop; an all-censored
fixation comparison was scored as failed (now pass / fail / inconclusive under both censoring assignments); futility
overrode inconclusive conditions (order now as above); ALLC's exemption from the control conflicted with a full
lasts claim (ALLC now a partial test outside the label); ALLC depended on the X arm; burn-in CPU and a Stage 0 budget
were missing, and K could go negative; the experiment hash omitted imported settings and was not checked on restart;
the first look was not fixed in advance. A targeted re-review confirmed six of these fixed and found three loose ends,
also fixed with tests: the hash now covers every verdict setting (test levels, bootstrap, the ALLC rule) and the
interim file is checked; Stage 0 checks its budget before every launch, so the second arm does not start once it is
spent; the first-look jobs are taken from stage 2a's own list.

## Pilot before registration (disclosed)

Run 2026-12-22 to choose the size and the horizon; **no invader was placed in any pilot run.** (1) Rung 17a2 at 20 × 15
(food 296) and 25 × 20, 4 seeds, 4,000 states: in T mean g stayed at 1.0 with the grid full; in X helping collapsed
(g about 0.01) and the population fell to about 50-100. (2) At 20 × 16, two burn-ins (seeds 90001, 90002: g 1.0, b 0.0,
320 individuals; about 11% of help decisions were refusals) and 300 neutral marker-pair trials per arm (seeds from 80,000):
fixations 3 of 300 in T and 4 of 300 in X, at 1,800-5,500 states; median trial length about 20 states; about 2.2
CPU-seconds per trial. All pilot seeds lie outside the registered ranges.

## Compute and hard stop

Burn-ins and references: about 2 CPU-hours. Stage 0: about 5-15. Part 2: the rest of a 250 CPU-hour budget (expected
100-150). Raw output `~/simulation_results/ir_lasts/`; summaries in `level2_lasts/data/`. **Hard stop:** one attempt;
no other sizes, invaders, horizons or seeds. A failed or inconclusive result ends this test; a level-1 run needs a new
proposal and the user's approval.

## Forecast (before any registered data)

Burn-in gate 95%; stationary 95%; Stage 0 resolves 95%; block check passes 90%. D0: (a) 97%, (b) 95%, (c1) 90%,
(c2) 85%. Dhalf: (a) 90%, (b) 85%, (c1) 75%, (c2) 70%. ALLC: (a) 35%, (b) 30% (it pays about 10% more help costs but
avoids the bad standing that justified refusals sometimes earn). Lasts against D0 and Dhalf (the label) about 60%.

## How to run (repo root)

1. `./.conda/bin/python -m pytest -n 8 ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level2_lasts/tests`
   (exit code 0).
2. `./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level2_lasts.run_lasts <stage>`
   for `burnin`, `0`, `2a`, `interim`, `2b`, `analyse` in this order (`firstlook` read-only, during `2a`). Every stage
   checks that saved states, summaries and job files carry the same code and settings hash (model, trial code, the
   job function, every registered setting including the imported rung-17b constants). CPU of a job interrupted before
   it wrote its file is not counted.
3. Results go to `RESULTS.md` in this folder; the re-grade gets a dated addendum; the site's Experiment Map changes only
   after the user agrees with the reading.
