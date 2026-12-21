# Kanwal & Gardner: does helping last? Level 2 ("lasts") by the full test, pre-registration

**Status: lasts PASSED at the second attempt (registration R2, run 2026-12-21): level 2 at 1,000 breeders in the
primary cell (n = 2, c = 0.8), against unconditional defectors (D0) and half-helpers (Dhalf); details in
[RESULTS.md](RESULTS.md).** Attempt 1 (registration D2, same day) was inconclusive: stopped at its budget check. In R2,
in the authors' model both invaders fixed less often and grew more slowly than neutral markers (D0: 0 against 64
fixations, growth 0.26 of the markers'; Dhalf: 12 against 60, growth 0.90), and with juveniles shuffled across patches
both spread. Secondary cell (n = 5): passed against D0, failed against Dhalf on growth (R 1.05). Not level 1: arises
passed at 50,000 breeders ([`../level3_arises/`](../level3_arises/RESULTS.md), 2026-12-20, with a dilemma), lasts at
1,000, and no run had defectors arising by mutation. Approved under PredPreyGrass CLAUDE.md section 3, point 8 (the
Kanwal & Gardner line is past its hard stop). **Follow-up (2026-12-22):** the level-1 test at 1,000 breeders
([`../level1_kg/`](../level1_kg/RESULTS.md)) passed in the primary cell, so the model's grade is now level 1, dilemma.

## Registration R2: second attempt (drafted 2026-12-21, after attempt 1)

**Status: REGISTERED (approved by the user 2026-12-21); run the same day: PASSED in the primary cell ([RESULTS.md](RESULTS.md)).** The user asked for a fresh run with a larger budget (2026-12-21), after
attempt 1 (registration D2 below) stopped at its budget check with every criterion inconclusive ([RESULTS.md](RESULTS.md)).

**Duration and chance first.** Expected about 170 CPU-hours; the new budget threshold is 250 (as in D2 it is checked
as a projection at each T combination's half-K point, not a hard cap: jobs already running finish, and costs after the
last check are not capped); about 6-8 hours of wall time on 30 workers, most of it in one control combination (n = 2, shuffled, D0) whose slowest trials run up to
200,000 generations. Chance that lasts passes against D0 and Dhalf in the primary cell: about 55%; against D0: about
65%. Chance that this moves the project's target (level 1 among predators in PredPreyGrass): about 5%; what else it is
for is as in D2 (the project's first lasts test by the full protocol).

**What is the same.** Everything in D2 and its implementation notes: model, 1,000 breeders, cells, arms, invaders
(D0, Dhalf), markers, closed refills (refills a note), gates (size, stationarity, Stage 0), K rule (40 expected marker
fixations at Stage 0's lower bound, multiples of 1,000), G_max 200,000, criteria (a), (b), (c1), (c2) with censoring
bounds, verdict words, primary cell (n = 2) for the label, futility rule at half K, budget check at half K, first look
at 10%. Code: `run_lasts_test.py` with attempt 2 (`... run_lasts_test <stage> 2`); attempt 1's settings and code hash
are unchanged. Codex reviewed this draft and the code change (gpt-6.1-sol, medium, 2026-12-21): no blocking error; the
budget wording, an explicit fork start method for workers and a restorable attempt 1 were fixed, with tests.

**What changes (only these).**
1. **Budget 250 CPU-hours** (was 150), set from attempt 1's measured cost per trial per combination, not from neutral
   trials: with K as in attempt 1 (73,000 / 55,000 / 61,000 / 58,000), Part 2 is projected at about 157 CPU-hours
   (n = 2, X, D0 alone about 113, at 7.4 CPU-seconds per trial), plus about 8 for burn-ins, references and Stage 0. The
   margin covers the heavy tail of that combination's trial lengths (63 censored trials in 27,900 at attempt 1).
2. **New seeds throughout:** burn-ins 630-634 (n = 2) and 640-644 (n = 5); Stage 0 trials from 3,000,000; Part 2 trials
   from 4,000,000; launch-order generator seed 1. New residents, new Stage 0, new K.
3. **Own output:** raw `~/simulation_results/kg_lasts_r2/`, summaries `density_dependent_dispersal/data/lasts_r2/`.

**What was seen before this registration (disclosed).** Attempt 1's first look, its futility check and all its
partial counts (RESULTS.md); they point the registered way in the primary cell. The decision to run again was made
after seeing them. Attempt 2 is independent (new residents and trials), but because a second attempt was chosen after
favourable partial data, both attempts are reported together: attempt 1 stays "inconclusive (budget stop)", and a pass
of attempt 2 is reported as "passed at the second attempt".

**Hard stop.** This is the last attempt. A stop at the new budget check, a failed or an inconclusive verdict ends the
Kanwal & Gardner line; no further attempt, budget, seed, cell or invader.

**Forecast (before any attempt-2 data; informed by attempt 1; subjective judgements, not calibrated).** Size gate 95% (10/10 passed in attempt 1);
stationarity in the primary cell 80% (one attempt-1 reference passed with a margin of 0.002); Stage 0 resolves 95%;
no budget stop at 250 CPU-hours 85% (a judgement: attempt 1's launch-order prefix estimate for its costliest combination ran about 19% above its overall cost, which would still give about 186 CPU-hours at attempt-1 K). In the primary cell, given the gates: D0 (a) 98%, (b) 95%, (c1) and (c2) 98%;
Dhalf (a) 90%, (b) 90%, (c1) and (c2) 95%. Lasts passed against D0 and Dhalf in the primary cell: about 55%;
against D0: about 65%.

---

# Registration D2 (attempt 1)

**Duration and chance first.** Compute at most 150 CPU-hours, expected 60-100; about 2-5 hours wall time on 30
workers. Chance that lasts passes against both named invaders in the primary cell about 25%; against unconditional
defectors there about 40%. A pass gives the model **level 2 at 1,000 breeders** (lasts), next to "arises: passed" at
50,000 breeders; not level 1 (different sizes; no continuing-mutation run). Chance that this moves the project's target
(level 1 among predators in PredPreyGrass) about 5%: an island model with a fixed number of breeders, no energy and no
movement. What else it is for: the project's first lasts test by the full protocol, and a check of whether the kin
structure behind the level-3 result also keeps cheaters out.

## Question

Framework (PredPreyGrass `RESEARCH_FRAMEWORK.md`, section 4, Evolution): *in a resident cooperative population, each
invader of the named set, introduced rare and repeatedly, (a) does not grow faster than neutral markers introduced the
same way and (b) fixes less often than they do; with the mechanism removed or shuffled, the same invaders grow and take
over.* Fixation is measured with mutation off.

## One population size: 1,000 breeders

Fixation of one lineage among the model's 50,000 breeders cannot be reached, so **every criterion is tested in the same
model with 1,000 breeders** (500 patches at n = 2, 200 at n = 5; k = 100 offspring per breeder, c = 0.8, all other
rules unchanged). The verdict is for that size. It is not combined with the arises result at 50,000 breeders into
level 1; arises at 1,000 breeders is not tested here.

**Cells.** **Primary: (n, c) = (2, 0.8)**, the cell with the larger arises effect; the label comes from this cell only.
Secondary, reported, does not change the label: (5, 0.8).

## Code

`density_dependent_dispersal/kg_lasts.py` and `run_lasts_test.py`, with tests, built on `kg_lineage.py` (founder ids
travel with their rows; mutation rates set separately for b1, b2 and z). Two changes, both registered here:
- **Closed refill rule in test runs.** An empty patch at breeder selection (no candidates) is refilled with n breeders
  each copied (genes and founder id) from a breeder drawn uniformly from the previous generation. So no genotype or
  untagged breeder enters from outside, and fixation (all 1,000 breeders carry one founder id) is absorbing. Burn-ins
  keep the authors' refill rule (b1 = b2 = z*, z drawn at random). Refills are counted in every run and reported per
  combination; if refills occur in more than 1% of trials of a combination, its verdict carries that count.
- **Per-trial records:** invader and marker breeder counts every generation up to 100, then at fixation or loss; the
  mean z of untagged residents every 100 generations.

## Arms

**T** (the authors' model) and **X** (all juveniles permuted across patches before survival, as in Stage M and the
level-3 test). X removes relatedness among patch-mates and with it kin competition, and changes drift; it is not a
single-change control. With helping common, X gives a non-helper the help of random patch-mates without the cost, so
invaders are expected to gain; and X residents themselves lose helping over time (mutation off, polymorphic residents).
X therefore tests invasion during the collapse of a helping population, not into a stationary helping X population;
this is the comparison the framework asks for ("with the mechanism removed or shuffled, the same invaders grow and take
over").

## Resident populations

Per cell, **five burn-ins** at 1,000 breeders (seeds 610-614 at n = 2, 620-624 at n = 5): the authors' model, all
genes mutating (m = 0.01), from the authors' random start, 20,000 generations. Trial i uses burn-in i mod 5. Saved: the
final state, the distributions of z, b1 and b2, and relatedness among patch-mates (share of patch-mate pairs with the
same z value, which under clonal reproduction marks common descent).

- **Size gate:** in every burn-in, mean z over the last 5,000 generations within 0.05 of the Stage M T-arm mean at
  50,000 breeders (0.384 at n = 2, 0.306 at n = 5). Otherwise stop and report (the small model does not keep the
  helping level the claim is about).
- **Stationarity reference:** from each burn-in's final state, one T run with mutation off and no tags, over the full
  trial horizon of 200,000 generations. **Floor:** the mean z of every 1,000-generation window stays at least the
  starting mean z minus 0.05. If any of the five breaches it, the T verdict of that cell is **inconclusive (resident
  not stationary)**: a cheater could then be "resisted" by a population that is itself losing helping.

## Named invader set and neutral markers

Each founder replaces one resident breeder: a patch drawn uniformly, then a breeder slot drawn uniformly within it
(founders of one trial in distinct patches). It keeps the replaced breeder's dispersal genes (b1, b2).
- **D0, unconditional defector:** z = 0.
- **Dhalf, partial cheater:** z = half the replaced breeder's z.
- **M, neutral marker:** the replaced breeder's own genes; only the id changes. The marker is neutral relative to the
  breeder it replaces, so its fate is that of a random resident lineage; its genetic background can still be selected.

**No cheater of the mechanism itself.** Help here is given to all juveniles of the patch before dispersal, with no
recognition, tag or signal that could be faked, so the framework's "where relevant" does not apply; dispersal acts after
help and cannot avoid it (D1's dispersing defector was dropped for this reason, before any data). **Milder cheaters**
(z slightly below the residents') are expected to be close to neutral at an evolved interior optimum and could not show
slower growth; they are not in the set, and the verdict names D0 and Dhalf only.

## Trials and measures

One **trial** = one copy of a burn-in state, all mutation off, one invader founder and one marker founder. It runs until
both tagged lineages are lost, one of them holds all 1,000 breeders (fixed), or **G_max = 200,000 generations
(censored)**. Every launched trial stays in the accounting.

- **Growth (criterion a, c1).** R = Σ invader-descended breeders / Σ marker-descended breeders at **generation 50**,
  over all trials of the combination; 95% interval by bootstrap over trials (10,000 resamples, generator seed 0).
- **Fixation (criterion b, c2).** Per combination: f_I = trials where the invader fixed, f_M = trials where the marker
  fixed, u = censored, K = trials. Because the two outcomes of a trial are paired and exclusive, the test is **exact
  binomial on the trials where either fixed**: f_I out of f_I + f_M against probability 1/2, one-sided.
- **Censoring bounds.** A T pass must still hold when every censored trial is counted as an invader fixation; an X pass
  must still hold when every censored trial is counted as a marker fixation. Otherwise that criterion is
  **inconclusive**.

## Stage order and sample size

1. **Burn-ins and stationarity references** (gates above).
2. **Stage 0, neutral calibration (sees no invader outcome).** Per cell and arm, trials with two marker founders (seeds
   from 1,000,000), until 40 fixations or 8 CPU-hours per cell-arm. Gives the per-founder rate ρ_M with a 95% interval,
   the distribution of trial lengths and the censored share.
3. **K is then fixed** per cell and arm: the smallest multiple of 1,000 for which the expected number of marker
   fixations, at Stage 0's **lower** 95% bound of ρ_M, is at least 40 (power about 80% to detect invaders fixing at
   half the marker rate with the paired test; about 100% if invaders never fix). If the total projected time exceeds
   the remaining budget, K is reduced equally for all combinations and the achieved power is reported ("feasible to
   run" is reported separately from "powered to decide"). If Stage 0 has more than 1% censored trials in a cell-arm, or
   fewer than 10 fixations within its budget, Part 2 is not run there and (b) is **inconclusive (neutral trials do not
   finish)**.
4. **Part 2:** per cell, arm and invader, K trials (seeds from 2,000,000), launched in random order across
   combinations.

## Criteria (per cell and invader)

- **(a) T:** upper 95% bound of R_T below 1 (invaders shown to grow more slowly than markers; stronger than "not
  faster": a near-neutral invader stays undecided here).
- **(b) T:** f_I fewer than expected: one-sided exact binomial p < 0.05 (f_I out of f_I + f_M, against 1/2), with at
  least 10 marker fixations, holding under the censoring bound.
- **(c1) X:** lower 95% bound of R_X above 1.
- **(c2) X:** f_I more than expected: one-sided exact binomial p < 0.05, holding under the censoring bound.

**Per cell and invader:** lasts **passed** if (a), (b), (c1), (c2) hold; **failed** if a criterion was tested and missed
(naming which; a missed (c1) or (c2) is "failed: the control did not separate"); **inconclusive** under the censoring,
fixation-count, refill or stationarity rules; **not tested** if a gate stopped it first. **Stopped for futility** (below)
counts as failed and is reported as stopped, not as evidence that the invader is favoured.

**Label (primary cell only):** "level 2 at 1,000 breeders" if lasts passed against D0 and Dhalf; otherwise the parts
are reported with their values. Every verdict names the invaders, the size and the cell.

## Interim checks

- **Futility (registered kill rule):** when half of K trials of a T combination have finished, stop it if f_I ≥ f_M
  and the pooled R_T at generation 50 is at or above 1.
- **Budget:** at the same point, if the projected total exceeds 150 CPU-hours, stop and report.
- **First look at about 10%:** after 10% of Part 2's trials, I report pooled R_T, R_X and fixation counts per
  combination to the user with a new prediction and continue/stop advice. It informs the user's decision only; no test,
  bar or setting changes.

## Entry checks (CLAUDE.md section 3, point 2)

1 (cheating pays at the level reached): met (helpers lost from 50% with the shuffle, level-3 test). 2 (ecology produces
the benefit): met. 3 (more food, not moved): met. 4 (protection acts many times per life): not applicable to kin
structure. 5 (strict at least as good as lenient): partly, through Dhalf. 6 (evolving traits, continuing mutation):
residents evolved with mutation; test runs have mutation off by the framework's rule; continuing mutation is a later
level-1 run. 7 (recovery): not tested. 8 (control loses cooperation; tests finish): the control is expected to favour
invaders; whether neutral trials finish is Stage 0's gate.

## Compute and hard stop

Measured 2026-12-21 at 1,000 breeders: about 0.004 s per generation in T, 0.006 in X. Burn-ins: under 0.5 CPU-hour;
stationarity references (10 runs × 200,000 generations): about 2.2 CPU-hours. Stage 0: at most 32 CPU-hours. Part 2: the rest of a 150 CPU-hour total. Raw output under
`~/simulation_results/kg_lasts/`; summaries in `density_dependent_dispersal/data/lasts/`. **Hard stop:** one attempt; no
other cells, sizes, invaders or seeds. A failed or inconclusive result ends the Kanwal & Gardner line unless the user
decides otherwise.

## Forecast (before any data)

Size gate passes: 80%. Residents stationary in T: 75%. Stage 0 resolves (at most 1% censored, at least 10 fixations):
75%. In the primary cell: (a) for D0 85%, for Dhalf 75%; (b) given resolution, D0 80%, Dhalf 60%; (c1) and (c2) 85%.
Lasts passed against D0 and Dhalf in the primary cell: 25%; against D0: 40%.

## Implementation notes (2026-12-21, at coding, before any registered run)

Choices the registration left open, fixed in code before any data. Codex reviewed the code (gpt-6.1-sol, medium)
and found 8 issues; all were fixed with tests before any registered run (items 3-9 below come from that review). A
targeted re-review found a chunk-size bug introduced by the fixes and a remaining completion-order bias in the budget
projection; both fixed.
1. **Seeds.** Burn-ins: the registered seeds. Stationarity references: burn-in seed + 5,000,011. Stage 0 trial i of every
   cell-arm: seed 1,000,000 + i. Part 2 trial i of every combination: seed 2,000,000 + i. Founder placement: seed +
   2,000,003. Trial i uses burn-in i mod 5.
2. **Refill rule.** Refills above 1% of a combination's trials are a note with the verdict (as in "Code" above), not
   an inconclusive verdict. The criteria section's word "refill" in the list of reasons for inconclusive is read this way. Confirmed by the user before launch (2026-12-21).
3. **Stationarity floor** on every sliding 1,000-generation window (not only disjoint blocks).
4. **Stage 0** runs in jobs of 20 trials, at most WORKERS/4 jobs in flight per cell-arm. The stop rule is applied to
   finished jobs; jobs in flight at the stop are finished and kept (every launched trial stays in the accounting).
   ρ_M: exact (Clopper-Pearson) 95% interval for the share of trials in which either marker fixed (the two
   fixations exclude each other), halved per founder. Stage 0 stops on a fixation count, so this coverage is approximate.
5. **K and budget.** The remaining budget is 150 CPU-hours minus the CPU time of the burn-ins, references and Stage 0.
   If Part 2 is projected to exceed it, every K is multiplied by the same factor and rounded down to whole jobs of 100
   trials; a combination left with K = 0 is not run (verdict "not tested").
6. **Futility and budget check at half K** use a set fixed before any outcome: the first half, in the registered
   random launch order, of the T combination's jobs. The check fires when every job of that set has finished. The
   budget projection there estimates each combination's CPU per trial from its finished jobs that form an unbroken
   start of its launch order (Stage 0's neutral rate while there are none), not from whichever jobs finished first.
   The first look likewise uses the first 10% of jobs in launch order.
7. **Bootstrap.** A resample with no invader and no marker breeders at generation 50 (0/0) is kept and counted against
   a pass: as +∞ for the upper bound (criterion a), as 0 for the lower bound (criterion c1).
8. **Budget stop.** An arm stopped at the budget check has fewer than K trials. Its criteria are inconclusive, never failed.
9. **Restart.** Every job is written to a launch ledger before it starts; on restart, launched jobs without output are
   run first (same seeds, same trials), whatever the stop rules say.

## Changes from D1 after the Codex review (2026-12-21)

1. Growth at 50,000 and fixation at 1,000 breeders were to be combined; now every criterion is at 1,000 breeders and
   the verdict is size-specific. The full-size growth part was dropped.
2. The 2% censoring allowance could swamp fixation rates near 0.1%: now every trial is kept and a pass must survive the
   adverse assignment of censored trials; G_max raised to 200,000 generations; Stage 0 gate at 1%.
3. The 2 × 2 independent-samples test ignored that a trial's two outcomes are paired and exclusive: now an exact
   binomial on trials where either lineage fixed.
4. Refills brought untagged z = 0 breeders in from outside: now a closed refill rule in test runs, counted.
5. "At least one cell" could pick the better cell: now a primary cell (n = 2) decides the label.
6. Ddisp dropped (help acts before dispersal; its cost of 80% dispersal mortality is not removed by X); the reason for
   no mechanism cheater stated.
7. Resident state: five burn-ins per cell, saved trait distributions and patch-mate relatedness, a stationarity
   reference, and X described as invasion during collapse.
8. Sample size from a power calculation (40 expected marker fixations at Stage 0's lower bound: about 80% power for
   half the marker rate).
9. Stage order, budget (one 150 CPU-hour total) and the first-look trigger defined; verdict words aligned with the
   framework (passed, failed, inconclusive, not tested).
10. (Targeted re-review of D2.) The stationarity reference ran 20,000 generations while trials may run 200,000: now it
   covers the full horizon with a floor on every 1,000-generation window.

## Decisions for the user before approval

1. **All tests at 1,000 breeders** (the label is then "level 2 at 1,000 breeders", not combined with arises at 50,000
   into level 1). The alternative is growth only at 50,000 breeders, as the user decided for the PredPreyGrass kin line
   on 2026-12-15 ("takeovers take too long"); by the framework that would be a partial test of lasts.
2. **The invader set:** D0 and Dhalf, with no mechanism cheater (reason above).
