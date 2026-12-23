# Rung 17e: does helping by reputation need a gain to the population? Pre-registration (2026-12-23)

**Status: APPROVED 2026-12-23 ("run the registered design"); registered after a disclosed pilot; runner built and reviewed before the launch.** Written at the user's request ("write
the pre-registration for the moved benefit test", 2026-12-23), after the paper comparison
`PredPreyGrass/research_notes/benefit_needed_vs_found/README.md`; revised after a Codex review of the draft (section
"Review"); then, at the user's request ("run the pilot first, then register"), a pilot was run (section "Pilot") and the
claims were set from it, as for rung 17d. Running it would reopen the closed indirect-reciprocity ladder for this one test
(PredPreyGrass CLAUDE.md section 3, point 8) and needs the user's approval. The model copy and its run_block are built and
tested (11 tests, pytest exit code 0); the registered runner is built after approval. One attempt, hard stop after it.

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
  - Code: `model.py`, a copy of
    `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level2_lasts/model.py` with one
    flag, `moved` (default False: identical to the original, tested); `moved_run.py` (built, tested) and `run_moved.py`
    (registered runner, after approval), cloned
    from `.../ladder/rung17d_benefit_threshold/` (`threshold.py`, `run_threshold.py`), because that is the run being
    varied and its stages, checks and analysis are already tested.
  - Inherited files are imported unedited and checked byte-identical to their versions at the commit of rung 17d's
    verdict (`0a96fda`).
- **Chance (after the pilot):**
  - Both registered claims supported (under the bystander charge, helping is established from none in at most 20 of 100
    runs; the charge lowers how often established helping lasts, paired by start): about 80%.
  - If so, a reputation test in a PPG design that only moves energy (rescue gifts) is not proposed on the strength of its
    ratio alone; the next step would be a design whose cooperation brings in more food. Level 1 for predators in PPG from
    there: about 3%.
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
- **Order:** bystanders are drawn uniformly without replacement from the pool, only as far as needed (as built: repeated
  draws of an index that is neither helper, receiver nor already drawn; after 4n rejected draws (n: the population in this state), the remaining candidates
  in an order drawn by one Fisher-Yates pass; both give the same distribution); each gives min(its store, what remains of
  d). Collection stops when d is paid or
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
  state, encounters and decisions per life, in M and R) and reported. A local bystander was an alternative, not chosen (section "Decisions").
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

## Part 2: does established helping last when the benefit is moved?

- **Start:** the same 100 end states as rung 17d's Part 2 (the first 100 rung-17c T runs that held, in seed order).
- **Arms:** **M** (moved benefit, b / c = 3) and **R** (reference: b / c = 3, not moved; rung 17d's run at 3, rerun with
  this code). Both use run seeds 4000-4099 (run i continues source run i), so R repeats rung 17d's reference run by run,
  and M differs from R only by the moved benefit. Reputations intact, mutation and immigrants as above, 200,000 states.
- **A run lasts** as in rung 17d: it lives to state 200,000, w(s) ≥ 0.5 for every s from 1,000 to 200,000, and mean g of
  the last 100 states ≥ 0.5.
- **Registered claim C2 (paired by start):** removing the gain lowers how often established helping lasts.
  - **Supported** if R lasts in at least 20 more runs than M, and the exact one-sided sign test on the discordant pairs
    (starts where R lasts and M does not, against starts where M lasts and R does not) gives p below 0.01.
  - **Contradicted** if R lasts in at most 5 more runs than M (or in fewer).
  - **Undecided** otherwise.
  - Ties: starts where both last or neither lasts do not enter the test. A run that died out counts as not lasting and
    enters the test if its partner lasted. With R lasting in at least 90 and a gap of at least 20, the p-value is at
    most about 0.001, so the gap of 20 is the binding bar; the p-value is kept as registered.
- **Classification of M**, reported, not a criterion: **lasts** (at least 80 of 100), **fails to last** (at most 20 of
  100), **undecided** (otherwise).
- **Valid** if: R lasts in at least 90 of 100 runs (during a run, this rule is breached only once 90 can no longer be
  reached); at most 5 of 100 runs died out in M and in R; the unpaid share of M
  is at most 1%. A run that died out counts as not lasting.
- **Reported, not criteria:** the first fall below 0.5, whether w came back, the mean population, decisions to help per
  life, the unpaid share, payments by payers with g ≥ 0.5 and g < 0.5, and M against R run by run.

## Part 1: does helping become established from none?

Rung 17d's Part 1 with the moved benefit at b / c = 3: from 320 defectors, 600,000 states, arms T and X, 100 runs each,
seeds 6000-6099 (T and X share seeds).
- **Classification by establishment**, as in rung 17d: **arises** (at least 80 of 100 T runs established, and at least 90
  of 100 X runs never), **fails to arise** (at most 20 of 100 T runs established), **undecided** (otherwise). Holds by rung
  17c's rule are reported.
- **Established** (rung 17d's rule): w ≥ 0.9 at some state within the 600,000 states.
- **Registered claim C1:** under the bystander charge, helping is established from none in at most 20 of 100 T runs. **Supported** if Part 1 is
  classified **fails to arise**; **contradicted** if it is classified **arises**; **undecided** otherwise.
- **Valid** if at most 5 of 100 runs died out in T and in X, and the unpaid share of T and of X is at most 1%. A T run
  that died out before becoming established counts as not established; an X run "never established" is one whose w never
  reached 0.9 while alive, whether or not it died out.
- **Reference:** rung 17c's runs at b / c = 3 (190 of 200 established; an earlier batch, compared but not paired), as in
  rung 17d. Note: while helpers are rare, few acts occur and the bystander payments are small, so the moved benefit
  differs from rung 17c mainly once helping is common.

## Registered outcomes and what each means

**Verdict of each claim, in this order of precedence:** invalid (Part B's check failed, or a breach of the part's own
validity rule already present in the data at the time of a stop or at the end) → incomplete (user stop) → inconclusive
(budget stop before the part finished) → supported, contradicted or undecided as defined above. A part stopped before
its validity can be judged is incomplete or inconclusive, not invalid. The unpaid share counts as it stands at the end of
the part, or at a stop if the part was stopped; a share above 1% then makes the part invalid. C1 and C2 stand on their
own: a stop or invalid verdict in one does not change the other, and a part that has finished keeps its verdict if the
user later stops the other part. The words below are fixed beforehand; each is about this
model and this way of moving the benefit only.

| Claim | Verdict | Reading |
|---|---|---|
| C1 (T arm) | supported | Under the bystander charge, helping became established from none in few runs (the count is reported; at most 20 of 100), against 190 of 200 in rung 17c without the charge (an earlier batch; pilot on the same seeds: 0 of 10 against 6 of 10). The charge removes the gain to the population within Part B's bound of ±15 individuals, but also changes donors' stores and encounters. Consistent with arising needing the gain in this model; not shown. |
| C1 (T arm) | contradicted | Helping arose from none under the charge, with a ratio of 3 between helper and receiver; the census against X is reported with it (population rule above). |
| C2 | supported | Under the charge, established helping lasted in fewer runs than without it, paired by start (the gap is reported). Consistent with persistence depending partly on the gain in this model, with the same caution. |
| C2 | contradicted | The gap was at most 5 runs, below the registered threshold; this does not show that the charge has no effect. |
| either | undecided, invalid, incomplete or inconclusive | No reading. |

**If C1 and C2 are both supported:** a reputation test in a PPG design that only moves energy (rescue gifts) is not
proposed on the strength of its ratio between giver and receiver; designs whose cooperation brings in more food remain
open. It says nothing about other ways of moving a benefit (for example, payment by neighbours).

The population rule against X (Part B section) still decides whether a "lasts" classification of M, or a contradicted C1,
is read as "with no gain above about 15 individuals".

## Budget and order

- **Expected cost** (from the pilot and rung 17d): Part 2 R about 39 CPU-hours (rung 17d's run at 3); M about 6 (pilot:
  about 110 CPU-seconds per 100,000 states); Part 1 about 31 (pilot: about 150 per 160,000); Part B under 1. About 76 in
  all; about 3 hours on 28-30 workers. Below 6 hours, so no first look is required; none is planned.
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
- **6 (evolving traits, mutation, half-hearted cheaters):** met; the pilot below is this check.
- **7 (recovery):** Part 2 reports falls and whether w came back.
- **8 (control loses cooperation; tests finish):** Part 1's X arm; Part 2 has no shuffled arm (as in rung 17d).

## Pilot before registration (disclosed, 2026-12-23)

`pilot_moved.py`, output `data/pilot.json`. All with the moved benefit at b / c = 3; seeds, starts and lengths those of
rung 17d's pilots, whose runs without the charge are the reference (the model copy reproduces them with the flag off).
Run 21:48-21:51 CET, 68 CPU-minutes.

| | With the charge (this pilot) | Without it (rung 17d's pilots, same seeds) |
|---|---|---|
| Established helping, 100,000 states (rung 17c end states 2000-2009, seeds 9100-9109): lasted | **6 of 10** (lowest w 0.83-0.90 in those 6; the other 4 first fell below 0.5 at states 39,815-81,282, three to w 0.10-0.19 at the end) | 10 of 10 (lowest w 0.986-0.994) |
| Mean population in those runs | 93-96 | 320 |
| From none, 160,000 states (seeds 9000-9009): T established | **0 of 10** (highest w 0.22-0.49; no run reached 0.5) | 6 of 10 |
| From none: X established | 0 of 10 (highest w 0.15-0.42) | - |
| Population from none, states 100,001-160,000 | T 92-94, X 93-95 | - |
| Part B: all discriminators against all defectors (mean population) | 95.9 against 96.8 | (rung 17d: 320 against 97) |
| Part B: discriminators' mean share at state 200 in mixed shuffled runs | 0.30 | - |
| Unpaid share | 0 in every run | - |

**What the pilot chose:** the claims. The draft asked whether helping lasts or arises with bars at 80 and 20 of 100;
with 6 of 10 lasting, Part 2 would most likely end "undecided" by those bars. The claims were therefore turned, as in
rung 17d, into what the pilot points to and the registered run can decide. C1 keeps the draft's own failure bar for
Part 1 (at most 20 of 100 established). C2 replaces the draft's question for Part 2 (does M last?) by a paired
comparison with R; its cutoffs (a gap of at least 20, at most 5 for "contradicted", p below 0.01) were chosen after
seeing the pilot. The classification of M is still reported. Settings, seeds, lengths, the charge and the gain checks are
unchanged from the reviewed draft. **Overlap:** the pilot's ten starts (rung 17c runs 2000-2009) are the first ten of the
registered Part 2 starts; the registered runs use other seeds (4000-4009) and twice the length.

## Forecast (subjective; based on the pilot)

| Event | Chance |
|---|---|
| Part B valid (interval within ±15; pilot difference −0.9) | 97% |
| Part 2 valid (R lasts in at least 90 of 100; rung 17d: 99) | 97% |
| C1 supported (at most 20 of 100 T established; pilot 0 of 10 in 160,000 states, here 600,000) | 85% |
| C2 supported (R − M at least 20, p below 0.01; pilot 10 against 6 over 100,000 states, here 200,000) | 92% |
| Classification of M: lasts / undecided / fails to last | 5% / 70% / 25% |
| **C1 and C2 both supported** | **about 80%** |

The chances of "supported" include the validity rules.

## Decisions for the user

**Decided by the user on 2026-12-23:** a pilot first (decision 3 of the draft: "run the pilot first, then register").
Kept as drafted, since the user chose no alternative: bystanders from the whole population, and the reference R rerun in
this batch. Open: **approval to run** this registered design (about 3 hours), or no run.

## Review (Codex, gpt-6.2-sol, medium, 2026-12-23, of the first draft)

Five material findings, all addressed in this draft:
1. **Type-blind is not neutral:** helpers and receivers are exempt, exposure depends on encounters, payers can become
   unable to help. The claim that the charge does not favour either type was removed; these effects are now measured and
   reported, and the readings say "under this charge".
2. **Readings too strong:** "the ratio is enough" was replaced by readings limited to persistence or arising under this
   charge (the registered readings after the pilot keep that limit); Part 2's lack of a shuffled arm is stated; the rotting-meat comparison (a different scale) was removed from the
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

**Review of the registration after the pilot (Codex, gpt-6.2-sol, medium, 2026-12-23):** five material points, all on
wording or precision, fixed: C1 stated as a count (at most 20 of 100), not as "did not arise"; a contradicted C2 stated
as a gap below the threshold, not as no effect; ties and runs that died out in the sign test, and the note that the gap of
20 is the binding bar; when R's validity rule counts as breached during a run, and that a finished part keeps its verdict;
the readings attributed to the bystander charge, with Part B's bound; which cutoffs the pilot chose, and the overlap of
the pilot's starts with the registered ones. Minor: arms labelled, the forecast's inclusion of the validity rules, n in
4n, a stale cross-reference. No further review (the review limit in the user's instructions).

**Code review (Codex, gpt-6.2-sol, medium, 2026-12-23, of `model.py` and `moved_run.py` against this specification):**
sampling, exclusions, bookkeeping and the flag-off path confirmed. Fixed: the mixed Part B runs now return their payment
totals (needed for Part B's pooled unpaid share); `play_sp` refuses a charge without share or with a scratch array
shorter than n; unpaid remainders are no longer rounded to 0 below 1e-15; the payment check also rejects NaN and any
negative store. The pilot ran before these fixes; none of them changes its runs (no amount was unpaid, no direct calls,
Part B's mixed runs were only used for the share). Tests after the fixes: 11 passed, pytest exit code 0.

**Approval and runner (2026-12-23).** The user approved the run ("run the registered design"). The registered runner
`run_moved.py` and `run_all.sh` were then built (inherited files checked byte-identical at rung 17d's verdict commit
`0a96fda`; checkpoints also keep the payment sums). Two clarifications made before the launch, without any result of the
registered runs: (1) a run's **census** is the mean of the saved rows (every 100th state, the population measure of rung
17d) in the window while it is alive, not of every state; with about 1,000 rows per run the difference is small against
the ±15 bound; (2) **decisions to help per life** (listed as reported) are not computed by this runner; the charged acts per
arm are reported instead. **Runner review (Codex, gpt-6.2-sol, medium):** four material points, fixed: the analysis after
a user stop no longer needs every checkpoint; an R run that finished without lasting now counts toward R's 90 rule during
a run; census rows at or after extinction are left out; a user stop during Part B now suppresses the gate result. A fifth
(two invocations racing on files) does not apply to one systemd unit that runs the stages in order. Targeted re-review:
fixes confirmed; two test gaps closed (payment sums must grow across blocks; the census test has rows after extinction).
Tests: 28 passed, pytest exit code 0.
