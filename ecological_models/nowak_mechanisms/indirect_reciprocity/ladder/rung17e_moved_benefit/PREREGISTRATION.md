# Rung 17e: does helping by reputation need a gain to the population? Pre-registration (2026-12-23)

**Status: DRAFT, not registered, not approved.** Written at the user's request ("write the pre-registration for the moved
benefit test", 2026-12-23), after the paper comparison `PredPreyGrass/research_notes/benefit_needed_vs_found/README.md`.
No code has been written and nothing has been run. It would reopen the closed indirect-reciprocity ladder for this one
test (PredPreyGrass CLAUDE.md section 3, point 8), so running it needs the user's approval. Open decisions for the user are
listed at the end. Revised after a Codex review of the first draft (section "Review").

## Why

- **Goal:** explain why cooperation by reputation did not arise in predator-prey-grass (PPG) (PredPreyGrass CLAUDE.md
  section 1: "does this help cooperation emerge, *or explain why it does not*"), and decide whether any PPG giving design
  found so far is worth a test with reputation.
- **How:**
  - Stage 32 (rung 17d) found that in the grid model helping by reputation arose from none only with help worth about 3
    times its cost, and lasted only at about 2.5 or more.
  - In that model a helping act creates energy: the helper loses c / k, the receiver gains b / k. Lowering b / c lowers
    two things at once: **(i)** the ratio between receiver and helper and **(ii)** the gain to the population (a world of
    helpers held 320 individuals at b / c = 3, 98 at 1.25, against 97 for a world of defectors).
  - In PPG gifts mostly move energy. Two designs reach the bar on (i) when giving is common (rescue gifts 4.4-5.1 in a
    simulation, rotting meat at least 3 in a calculation); on (ii) the measured gains were small (rescue gifts +1%
    predators; rotting meat +25% foragers per carcass on paper, a different measure from the grid model's census).
  - This test keeps (i) at 3 and removes (ii): the energy an act creates, (b − c) / k, is taken from a bystander.
- **Where:**
  - Documents and code in this folder,
    `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17e_moved_benefit/`.
  - Code, after approval: `model.py`, a copy of
    `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level2_lasts/model.py` with one
    flag, `moved` (default False: identical to the original, tested); `moved_run.py` and `run_moved.py` (runner), cloned
    from `.../ladder/rung17d_benefit_threshold/` (`threshold.py`, `run_threshold.py`), because that is the run being
    varied and its stages, checks and analysis are already tested.
  - Inherited files are imported unedited and checked byte-identical to their versions at the commit of rung 17d's
    verdict (`0a96fda`).
- **Chance:**
  - The test gives a clear answer (Part 2 valid and not undecided): about 65%.
  - Established helping lasts with the moved benefit, without a gain to the population: about 35%. If so, a reputation test in a PPG
    design with a high ratio (rescue gifts or rotting meat) becomes worth proposing; level 1 for predators in PPG from
    there about 5%.
  - Chance that this test itself moves the project's target (level 1 among predators in PPG: cooperation starting rare
    arises and lasts while defectors keep arising): about 0-1%. It lies outside PPG.

## Setting

Rung 17d's setting (`../rung17d_benefit_threshold/PREREGISTRATION.md`, section "Setting") at b / c = 3, unchanged except
for the moved benefit:
- rung 17a2's model on a 20 × 16 = 320-cell grid, 320 food units per state, local observation, private views, standing
  assessment, q = 0.8, catches of 8, foraging, help paid from the store, background death 0.1 per state, offspring placed
  in random order, heritable genes g and b;
- arms T (reputations intact) and X (shuffled);
- mutation at rung 17a2's rule; one D0 or Dhalf immigrant (alternately, D0 first) every 200 states;
- reseeding in blocks of 20,000 states as in rungs 17c and 17d.

**The moved benefit (flag `moved`).** At each act of help, as now, the helper's store loses c / k and the receiver's gains
b / k (b = 3, c = 1). Immediately after, the amount d = (b − c) / k is collected from bystanders:
- **Pool:** every individual alive in this state other than the helper and the receiver of this act. If the pool is
  empty, all of d is unpaid.
- **Order:** bystanders are taken in a random order drawn without replacement from the pool (a partial Fisher-Yates
  shuffle, drawn only as far as needed); each gives min(its store, what remains of d). Collection stops when d is paid or
  the pool is exhausted; what remains is recorded as **unpaid**.
- **Bookkeeping:** a payer's store falls by its payment x at once, so a later encounter in the same state sees the lower
  store (a payer may become unable to help); its net falls by k × x, so the existing check that reproduction energy equals
  net / k + food + λ × carried stays exact and stays on.
- **Random numbers:** the draws come from the model's single random stream. M and R therefore share starts and seeds, but
  their random draws part after the first payment: the pairing is by start, not by draw (disclosed; a separate stream
  would need deeper changes to the compiled model).

So each act leaves the population's total stored energy unchanged apart from unpaid amounts, while helper and receiver see
the same ratio of 3 as before.

- **Why bystanders from the whole population:** who pays does not depend on type, and no local competition is added. This
  does **not** make the payment neutral between types: helpers and receivers are exempt from paying for their own act, how
  often an individual is a bystander depends on its encounters, payers can become unable to help, and the lower population
  means fewer encounters and observations. These effects are measured (payments per individual by type, unable donors per
  state, encounters and decisions per life, in M and R) and reported. A local bystander is an alternative (decision 2).
- **What this does not do:** it does not copy any PPG design. It asks whether helping by reputation persists, or arises,
  in the grid model with a ratio of 3 between helper and receiver when the energy an act creates is taken from others in
  this way.

**Tests before any run** (pytest exit code 0):
- with `moved` False, the copy reproduces rung 17d's saved checkpoints exactly: block 0 of the Part 2 reference run
  (b / c = 3, source run 0, seed 4000) and block 0 of a Part 1 run (whole checkpoint);
- with `moved` True: total stored energy before and after every act differs only by the unpaid amount (to 1e-9), no store
  goes below 0, helper and receiver change by exactly −c / k and +b / k, the existing pairwise and reproduction-energy
  checks pass, including a partial payment, an empty pool and a payer who is the next donor;
- the inherited-file check; a restart with `moved` True in a fresh process equals the uninterrupted run; the user stop.

## Part B first: is the gain to the population removed? (validity check)

Rung 17d's Part B, with the moved benefit: 20 mixed runs (seeds 8000-8019; shuffled arm, mutation off) and 10 + 10 pure
runs (all discriminators: seeds 8020-8029; all defectors: seeds 8030-8039, so that the two pure arms are independent).
- **Gain removed in pure worlds (validity, registered):** the 95% interval of D = (all-discriminator minus all-defector mean population
  over states 501-1,000) lies within **−15 to +15 individuals**. Interval by resampling runs within each pure arm
  separately (10,000 resamples, unpaired), percentile limits. Fifteen is rung 17d's point estimate of the gain at
  b / c = 1.5 (112 against 97), where established helping lasted in 0 of 100 runs; it is a ceiling chosen by hand, not a
  test that the gain is zero. The lower limit guards against a charge that harms a world of helpers. If D's interval is
  not within these limits, or the unpaid share pooled over all Part B runs exceeds 1%, the test is **invalid** and stops;
  Parts 1 and 2 are not run.
- **Gain in the evolving runs (registered, decides the wording of a "lasts" or "arises"):** Part B measures pure worlds
  without mutation. The comparator for evolving runs is **Part 1's X arm** (same charge, shuffled reputations, mutation and
  immigrants): its runs' mean population over states 200,001-300,000. For Part 1's T arm the same window is used (a
  same-experiment comparison); for Part 2's M arm, states 100,001-200,000 of its own runs (a cross-experiment comparison:
  M starts from established helping, X from none). A run's census is its mean population over the states of the window
  in which it is alive; runs that died before the window starts are left out and counted. The difference (arm minus X)
  gets a 95% interval (runs resampled within each arm, unpaired, 10,000 resamples, percentile limits).
  - **Upper limit at most +15:** a "lasts" or "arises" is read as "with no gain to the population above about 15
    individuals (against X)".
  - **Upper limit above +15:** read as "a gain not ruled out"; no reading about the gain.
  - **No comparison:** if fewer than 90 X runs reached state 300,000 alive (whatever Part 1's own verdict), or Part 1 was
    not run; no reading about the gain.
- **Within-group disadvantage:** reported as in rung 17d (upper 95% bound of the discriminators' share at state 200 below
  0.5).
- **Dilemma label:** with the gain removed, the group-benefit half of the framework's dilemma test is expected to fail,
  so this setting is expected to be "no dilemma". That is intended: the test asks what reputation needs, not whether this
  setting reaches a level. No level label changes.
- **Unpaid share of an arm:** all unpaid amounts of its runs over all amounts due, pooled (0 if nothing was due).

## Part 2 (primary): does established helping last when the benefit is moved?

- **Start:** the same 100 end states as rung 17d's Part 2 (the first 100 rung-17c T runs that held, in seed order).
- **Arms:** **M** (moved benefit, b / c = 3) and **R** (reference: b / c = 3, not moved; rung 17d's run at 3, rerun with
  this code). Both use run seeds 4000-4099 (run i continues source run i), so R repeats rung 17d's reference run by run,
  and M differs from R only by the moved benefit. Reputations intact, mutation and immigrants as above, 200,000 states.
- **A run lasts** as in rung 17d: it lives to state 200,000, w(s) ≥ 0.5 for every s from 1,000 to 200,000, and mean g of
  the last 100 states ≥ 0.5.
- **Classification of M:** **lasts** (at least 80 of 100), **fails to last** (at most 20 of 100), **undecided** (otherwise).
- **Valid** if: R lasts in at least 90 of 100 runs; at most 5 of 100 runs died out in M and in R; the unpaid share of M
  is at most 1%. A run that died out counts as not lasting.
- **Reported, not criteria:** the first fall below 0.5, whether w came back, the mean population, decisions to help per
  life, the unpaid share, and M against R run by run (runs where R lasts and M does not).

## Part 1 (secondary): does helping become established from none?

Rung 17d's Part 1 with the moved benefit at b / c = 3: from 320 defectors, 600,000 states, arms T and X, 100 runs each,
seeds 6000-6099 (T and X share seeds).
- **Classification by establishment**, as in rung 17d: **arises** (at least 80 of 100 T runs established, and at least 90
  of 100 X runs never), **fails to arise** (at most 20 of 100 T runs established), **undecided** (otherwise). Holds by rung
  17c's rule are reported.
- **Valid** if at most 5 of 100 runs died out in T and in X, and the unpaid share of T and of X is at most 1%. A T run
  that died out before becoming established counts as not established; an X run "never established" is one whose w never
  reached 0.9 while alive, whether or not it died out.
- **Reference:** rung 17c's runs at b / c = 3 (190 of 200 established; an earlier batch, compared but not paired), as in
  rung 17d. Note: while helpers are rare, few acts occur and the bystander payments are small, so the moved benefit
  differs from rung 17c mainly once helping is common.

## Registered outcomes and what each means

**Verdict of each part, in this order of precedence:** invalid (Part B's check failed, or a breach of the part's own
validity rule already present in the data at the time of a stop or at the end) → incomplete (user stop) → inconclusive
(budget stop before the part finished) → its classification. A part stopped before its validity can be judged is
incomplete or inconclusive, not invalid. The unpaid share counts as it stands at the end of the part, or at a stop if the
part was stopped; a share above 1% then makes the part invalid. Part 2 is the
primary result and stands on its own: a stop or invalid Part 1 does not change it. Each part is read separately; the
words below are fixed beforehand.

| Part 2 (M) verdict | Reading (this model, this way of moving the benefit) |
|---|---|
| lasts, no gain above about 15 against X (rule above) | Established helping persisted with a ratio of 3 between helper and receiver, with no gain to the population above about 15 individuals, under this charge. A reputation test in a PPG design with a high ratio when giving is common (rescue gifts) becomes worth proposing. Part 2 has no shuffled arm, so it does not show that reputations are needed for this persistence. |
| lasts, gain not ruled out or no comparison | Helping persisted; no reading about the gain. |
| fails to last | Established helping did not persist under this charge, although the ratio was 3. Consistent with a gain to the population being needed in this model, but not shown: the charge also changes who can help, how often individuals meet, and the population. PPG designs that only move energy are then not proposed for a reputation test on the strength of their ratio alone. It says nothing about other ways of moving a benefit. |
| undecided, invalid, incomplete or inconclusive | No reading. |

| Part 1 (T, X) verdict | Reading |
|---|---|
| arises, no gain above about 15 against X | Helping arose from none with intact reputations (and in at most 10 of 100 shuffled runs) under this charge, with no gain to the population above about 15 individuals. |
| arises, gain not ruled out or no comparison | Helping arose; no reading about the gain. |
| fails to arise | Helping did not become established from none under this charge (rung 17c at b / c = 3 without the charge: 190 of 200, an earlier batch). |
| undecided, invalid, incomplete or inconclusive | No reading. |

The two parts can disagree (for example, helping arises in Part 1 but established helping does not last in Part 2): they
start from different states, and each is reported as found.

## Budget and order

- **Expected cost** (assumptions, not results): Part 2 R about 40 CPU-hours (rung 17d's run at 3); M about 10 (lower
  population); Part 1 about 35 (200 runs × 600,000 states at a low population); Part B under 1. About 85 in all; about
  3-4 hours on 28-30 workers. Below 6 hours, so no first look is required; none is planned.
- **Budget check:** once Part 2 has finished and every Part 1 run has reached state 300,000 or died out (Part 1 starts while Part 2
  runs, in one queue, Part 2 first), project Part 1's remainder at each run's own rate so far, add the CPU time spent;
  if the total exceeds **200 CPU-hours**, stop: Part 1 inconclusive (Part 2 stands). Made once.
- **Order:** tests; Part B (if its check fails, stop: invalid); Part 2 (M and R) and Part 1 in one queue; the budget
  check; Part 1 to 600,000; analysis.
- **User stop** as in rung 17d (`data/user_stop.json`; "incomplete", no classification).
- Raw output to `~/simulation_results/ir_rung17e/`, summaries to `data/`; experiment hash on every output.
- **Hard stop:** one attempt. No other bystander rules, benefits, starts, bars or seeds without a new approval.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

This is a test of a mechanism's requirement inside the closed ladder, not a design that could pass a level.
- **1 (cheating pays):** checked in Part B (within-group disadvantage).
- **2 and 3 (the ecology produces the benefit, more food instead of moved):** 3 is missing by design: the test removes the
  gain to the population on purpose.
- **4 (protection acts many times per life):** met (about 70 decisions per life in stage 29's model; reported here, may fall with
  the population).
- **5 (strict at least as good as lenient):** partial, as in rung 17c.
- **6 (evolving traits, mutation, half-hearted cheaters):** met; no pilot has been run (decision 3).
- **7 (recovery):** Part 2 reports falls and whether w came back.
- **8 (control loses cooperation; tests finish):** Part 1's X arm; Part 2 has no shuffled arm (as in rung 17d).

## Forecast (subjective; no pilot)

| Event | Chance |
|---|---|
| Part B: gain removed (valid, interval within ±15) | 80% |
| Part 2: R lasts in at least 90 of 100 (as rung 17d: 99) | 97% |
| Part 2, M: lasts / undecided / fails to last | 40% / 25% / 35% |
| Part 1, T: arises / undecided / fails to arise | 25% / 30% / 45% |
| A clear answer (Part 2 valid and not undecided) | about 65% |

Reasons, both guesses: while helpers are rare the charge is small, so the start of Part 1 resembles rung 17c; but at b / c = 1.25, with a population as low as expected here (about 98), established helping
fell in every run within about 7,500 states (rung 17d; mean population 94), and a lower population means fewer encounters and
observations.

## Decisions for the user before approval

1. **Run this design** (about 3-4 hours), or **Part B and Part 2 only** (about 2 hours; answers "lasts", not "arises",
   and has no comparator for the gain, so a "lasts" could not be read as "without a gain"), or **no run**.
2. **Who pays:** a random bystander from the whole population (this draft), or one near the receiver (local competition,
   closer to PPG, but it also adds a cost to the helper's neighbourhood, so a fail would be harder to read).
3. **A disclosed pilot first** (10 runs per arm, 100,000 states, about 30 minutes), as for rung 17d, where the pilot
   changed the design. Recommended, because the forecast above has no data behind it.
4. **The reference R:** rerun in this batch (this draft, about 40 CPU-hours), or reuse rung 17d's run at 3 if the test
   shows the copy reproduces it exactly (saves about 1.5 hours; the framework asks for same-batch controls, which an exact
   reproduction arguably meets).

## Review (Codex, gpt-6.2-sol, medium, 2026-12-23, of the first draft)

Five material findings, all addressed in this draft:
1. **Type-blind is not neutral:** helpers and receivers are exempt, exposure depends on encounters, payers can become
   unable to help. The claim that the charge does not favour either type was removed; these effects are now measured and
   reported, and the readings say "under this charge".
2. **Readings too strong:** "the ratio is enough" was replaced by readings limited to persistence or arising under this
   charge; Part 2's lack of a shuffled arm is stated; the rotting-meat comparison (a different scale) was removed from the
   readings.
3. **The gain check:** now two-sided (−15 to +15), its interval method stated, called a ceiling chosen by hand; a second
   check on the population of the evolving runs (at first: at most 112; replaced after the re-review, below) decides whether a "lasts" or "arises" is read as "without
   a gain".
4. **Incomplete verdict rules:** an order of precedence per part, Part 2 standing on its own, how extinct runs count,
   "never established" defined, the unpaid share pooled per arm, and Part B's own unpaid rule.
5. **Payment order and random numbers:** pool, draws without replacement, immediate debit, net bookkeeping and the empty
   pool specified; the shared random stream and its effect on pairing disclosed; tests extended.
Minor, also fixed: the bootstrap is stated; the budget check has a defined point; the low-population comparison uses 94.

**Targeted re-review (same model):** findings 1, 2 and 5 resolved; 3 and 4 partly. New problem: the first revision's
population rule (an evolving arm's mean at most 112, against a pure-defector world) had no matched baseline. Fixed: the
baseline is now Part 1's X arm under the same charge, with an interval of ±15; runs that died out are left out of the
census and counted; the pure arms of Part B have independent seeds; the unpaid rule of Part B is pooled over all its runs;
the precedence rule says a stop before validity can be judged gives incomplete or inconclusive; the budget check waits for
runs to reach 300,000 or die out; the restart test runs with the moved benefit.

**Final targeted check (same model):** the remaining points were precision: X named as the comparator in both tables (a
cross-experiment comparison for Part 2), a one-sided reading rule (upper limit at most +15) with a "no comparison" case,
the census of runs that die in the window, the shuffled-arm wording of Part 1, the unpaid share at a stop, and a forecast
sentence that still leaned on type-blind charging. All fixed; no further review (the review limit in the user's
instructions).
