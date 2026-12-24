# Rung 17f: how large a gain to the population does helping by reputation need? Pre-registration (2026-12-24)

**Status: APPROVED by the user on 2026-12-24 ("run the partial charge step in the grid model"); registered before any
registered run, after a disclosed calibration of gains only (no helping outcome measured).** One attempt, hard stop after it.
Proposed in PredPreyGrass `research_notes/targeted_produced_help/README.md` (section 4). It reopens the closed
indirect-reciprocity ladder for this one rung, as rungs 17d and 17e did.

## Why

- **Goal:** level 1 among predators in PredPreyGrass (cooperation starting rare arises and lasts while defectors keep
  arising), through a decision about one candidate design. The candidate (aimed help that lowers one receiver's upkeep,
  "grooming") gives the grid model's ratio of 3 between receiver and helper by a rule, but a gain to the population of only
  about +15 to 50% at plausible settings.
- **How:** stage 33 (rung 17e) kept the ratio at 3 and collected all the energy an act creates from bystanders: the gain in
  pure worlds fell to about 0, helping was established from none in 12 of 100 runs and established helping lasted in 56 of
  100. Without the charge (stage 31) the gain was +230% (grid full) and helping arose in 190 of 200. Nothing in between was
  tested. Collecting only a share f of the created energy gives gains in between; this rung records arising and lasting at
  each. If helping arises in most runs and lasts at a gain of about +50% or less, the candidate is worth a design note; if
  not, it is not.
- **Where:** this folder, `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17f_partial_charge/`:
  `model.py` (a copy of `../rung17e_moved_benefit/model.py` with one parameter, `cfrac`), `charge_run.py` (a copy of
  `../rung17e_moved_benefit/moved_run.py` passing `cfrac`), `run_charge.py` (registered runner, cloned from
  `../rung17e_moved_benefit/run_moved.py`), `calib_gain.py` (calibration), `tests/`. Cloned from rung 17e because this rung
  varies one setting of it. Inherited files are imported unedited and checked byte-identical to their versions at rung 17e's
  verdict commit (`64c578e`).
- **Chance (my judgement):** GO (below) ~20%. If GO, a design note on aimed upkeep-saving help would follow (needs the
  user's approval), and level 1 in PPG from there ~4%. If NO-GO, the candidate is dropped.

## Setting

Rung 17e's setting (`../rung17e_moved_benefit/PREREGISTRATION.md`, "Setting") unchanged except for the share:
- rung 17a2's model, 20 × 16 = 320 cells, b / c = 3, q = 0.8, local observation, private views, standing, help paid from the
  store, background death, mutation, one D0 or Dhalf immigrant every 200 states, reseeding in blocks of 20,000 states;
- **the charge:** after each act of help, d = **f** × (b − c) / k is collected from bystanders, exactly as in rung 17e
  (pool: everyone alive other than helper and receiver; drawn uniformly without replacement; each pays min(its store, what
  remains); the rest unpaid). f = 1 is rung 17e; f = 0 is rung 17c / 17d at b / c = 3 (both tested).
- **Shares:** f = 0.8, 0.7, 0.6 (the **GO shares**) and f = 0.5 (reported, not part of GO).

**Tests before the run** (pytest exit code 0, 22 tests): f = 1 reproduces rung 17e's saved Part 1 (T 6000) and Part 2 (M 0)
checkpoints at block 0; the flag off reproduces rung 17c; f = 0 equals no charge; at f = 0.25, 0.5, 0.75 the amount due is
acts × f × (b − c) / k and is fully accounted for; the payment check uses f; f outside [0, 1] or NaN is refused; the
runner's job lists, verdict rules, census, inherited-file check, and save and resume.

## Calibration before registration (disclosed)

`calib_gain.py`, output `data/calib_gain.json`, 2026-12-24 09:41 CET, 3 CPU-minutes. Pure worlds only (all discriminators,
5 runs per share, seeds 9600-9604; all defectors, seeds 9610-9614; mutation off, 1,000 states, mean population over states
501-1,000), no runs from none and no runs from established helping. All defectors: 96.6.

| f | 0 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 |
|---|---|---|---|---|---|---|---|---|---|---|
| All discriminators | 320 | 320 | 320 | 259 | 181 | 146 | 126 | 112 | 103 | 96 |
| Gain | +231% | +231% | +231% | +168% | +87% | +51% | +30% | +16% | +6% | −1% |

**What it chose:** the shares. 0.8, 0.7 and 0.6 span gains of about +15 to +50%, the range the candidate design could give;
0.6's calibrated gain is +51%, so "a gain of about +50% or less" is read here as "at share 0.6 or above". 0.5 (+87%) shows
whether arising sets in above that range. Nothing else was chosen from it.

## Part B per share (reported; validity of the charge only)

As in rung 17e: 20 mixed shuffled runs (seeds 8000-8019; mutation off) and 10 pure discriminator runs (seeds 8020-8029) per
share; 10 pure defector runs (seeds 8030-8039), shared by all shares (no act of help occurs in them, so the share does not
enter). Reported per share: the gain (all discriminators minus all defectors, 95% interval by resampling runs within each
arm, 10,000 resamples) and the within-group disadvantage (upper 95% bound of the discriminators' mean share at state 200 in
the mixed runs below 0.5, as in rung 17d). **Validity:** the unpaid share pooled over a share's Part B runs is at most 1%;
otherwise that share is invalid (both parts). The gain is not a gate: the registered shares are fixed, and the measured gain is
reported next to the calibration.

## Part 2 per share: does established helping last?

As rung 17e's arm M at share f: the same 100 starts (the first 100 rung 17c T runs that held, rung 17d's `p2_sources`),
seeds 4000-4099, 200,000 states, reputations intact. **Lasts** by rung 17d's rule (lives to the end, w ≥ 0.5 for every s
from 1,000 on, mean g of the last 100 states ≥ 0.5). **Classification:** lasts (at least 80 of 100), fails to last (at most
20), undecided (otherwise). **Valid** if at most 5 of 100 runs died out and the unpaid share is at most 1%. A run that died out
counts as not lasting.

## Part 1 per share: does helping arise from none?

As rung 17e's Part 1 at share f: from 320 defectors, 600,000 states; arm T (reputations intact) 100 runs, seeds 6000-6099;
arm X (shuffled reputations) **50 runs**, seeds 6000-6049 (half of rung 17e's, to save time; its bar is scaled: 90%).
**Established:** w ≥ 0.9 at some state while alive (rung 17d's rule). **Classification:** arises (T established in at least
80 of 100 and X never established in at least 45 of 50), fails to arise (T at most 20 of 100), undecided (otherwise). Holds
by rung 17c's rule are reported. **Valid** if at most 5 runs died out in T and at most 5 in X, and the unpaid share of each arm
is at most 1%. A T run that died out before becoming established counts as not established.

## The registered decision: GO or NO-GO

- **GO** if, at some GO share (0.8, 0.7 or 0.6), all three hold: T established in **at least 51 of 100** runs (most), X never
  established in at least 45 of 50, and M lasts in at least 80 of 100; both parts valid and complete at that share.
- **NO-GO** if every GO share is valid and complete and none meets all three.
- **Inconclusive** otherwise (some GO share invalid, stopped by the user, or Part 1 stopped by the budget, and no GO share
  passed).
- Share 0.5 is classified and reported, never counted toward GO.

**Readings, fixed beforehand (about this model and this charge only):**

| Outcome | Reading | What follows |
|---|---|---|
| GO at share f | In the grid model, with a ratio of 3, helping by reputation arose from none in most runs and lasted at a gain to the population of about (the calibrated gain at f), under a charge that also changes stores and encounters. | A design note on aimed help that lowers upkeep may be proposed (the user's approval needed); it would have to give at least that gain. |
| NO-GO | At gains up to about +50%, helping did not both arise in most runs and last (counts reported per share). Consistent with reputation in this model needing a gain larger than the candidate plausibly gives; not shown, since the charge also changes stores and encounters. | The candidate is dropped; the search stays closed. |
| inconclusive | No reading. | The user decides. |

The 0.5 share's classification is reported with the reading "at a gain of about +87%".

## Budget, order, first look

- **Expected cost** (from rung 17e's CPU times, scaled with population): Part 2 about 45 CPU-hours, Part 1 about 140 (T up to
  about 130, X about 35), Part B under 1; **about 190 CPU-hours, about 6.5 hours on 30 workers**. More than 6 hours, so a
  first look is registered.
- **Order:** tests; Part B; Part 2 (all shares) and Part 1 to state 300,000 in one queue, Part 2 first; the budget check;
  Part 1 to 600,000; analysis.
- **First look (at about 10% of the CPU time):** run by hand (`run_charge.py look`, read only) once the CPU time in the
  checkpoints reaches about 19 CPU-hours (10% of 190; the look records the CPU time it saw). It reads the checkpoints that
  exist (Part 2 runs fallen below 0.5 so far; Part 1 runs established so far, per share) and writes
  `data/first_look.json`. It is reported to the user with a new prediction and advice to continue or stop, and recorded in
  RESULTS.md. It only informs the user's decision; it is not a kill rule and changes nothing registered.
- **Budget check:** once Part 2 has finished and every Part 1 run has reached state 300,000 or died out, project Part 1's
  remainder at each run's own rate so far and add the CPU time spent; above **400 CPU-hours**, Part 1 stops at 300,000
  (Part 1 inconclusive at every share; Part 2 stands). Made once.
- **User stop:** `data/user_stop.json`; Parts 1 and 2 halt at their next block. Part B (under a minute, not resumable) is not
  interrupted: a stop during it takes effect when it ends, and nothing of Part B is written. Parts not finished are
  "incomplete".
- **Precedence of a part's verdict:** invalid (a validity rule already breached in the data: died out, unpaid, or Part B's
  unpaid share) → incomplete (user stop) → inconclusive (budget stop) → the classification. As in rung 17e.
- Raw output: `~/simulation_results/ir_rung17f/`; summaries in `data/`; code hash on every output.
- **Hard stop:** one attempt; no other shares, bars, seeds or settings without a new approval.

## Entry checks (PredPreyGrass CLAUDE.md section 3)

A test of a mechanism's requirement in the grid model, not a design that could pass a level.
- 1 (cheating pays): Part B's within-group disadvantage per share.
- 2 and 3 (benefit from the ecology, more food): varied on purpose; the gain is the quantity tested.
- 4 (many acts per life): met in this model (about 70 decisions per life without the charge).
- 5 (strict as good as lenient): partial, as in rung 17c.
- 6 (evolving traits, mutation, half-hearted cheaters): met (genes g and b evolve; D0 and Dhalf immigrants).
- 7 (recovery): Part 2 reports falls and recoveries.
- 8 (control loses cooperation): Part 1's X arm per share.

## Forecast (subjective, before any registered run)

| Share (calibrated gain) | T established, of 100 | M lasts, of 100 |
|---|---|---|
| 0.8 (+16%) | 20 | 75 |
| 0.7 (+30%) | 35 | 85 |
| 0.6 (+51%) | 50 | 90 |
| 0.5 (+87%) | 70 | 95 |

Reference points: f = 1 (rung 17e): 12 of 100 established, 56 of 100 lasted; f = 0 (rung 17c, 17e's R): 190 of 200, 99 of
100. **GO: about 20%**; NO-GO about 75%; inconclusive about 5%.

## Review

Codex (gpt-reserve, medium, 2026-12-24), of this registration, `run_charge.py`, the diffs of `model.py` and
`charge_run.py` against rung 17e, and the runner tests. It confirmed that the share is passed to every model call, that
f = 1.0 is the previous charge and that the charge is f × (b − c) / k otherwise, and found no overstated reading. Fixed: the
first look's timing is now defined (by the CPU time in the checkpoints, recorded by the look); a user stop during Part B
is described as it works (takes effect when Part B ends); the precedence of invalid over incomplete is stated; a test of the
budget rule was added. Its point that identity of f = 1.0 with rung 17e is not tested referred to the runner tests only:
`tests/test_charge.py` tests it against rung 17e's saved checkpoints.
