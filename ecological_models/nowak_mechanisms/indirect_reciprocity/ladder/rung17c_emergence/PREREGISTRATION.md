# Rung 17c: helping by reputation arising from no helping at all, pre-registration (2026-12-22)

**Status: REGISTERED 2026-12-22, before any registered run.** Written at the user's request ("write the
pre-registration for the rung 17c emergence test") and revised after a Codex review (below). **Approved by the user on
2026-12-22 ("run")**, with the draft's defaults for the four open decisions: 600,000 states, an 80% bar, the crash
start, and a pass replacing "under the user's reading" in the level-1 label. This reopens the closed
indirect-reciprocity ladder for this one test (PredPreyGrass CLAUDE.md section 3, point 8). The code (`emergence.py`,
`run_emergence.py`, `run_all.sh`, `tests/`) was reviewed by Codex and its findings fixed before registration. The
experiment hash is in `RESULTS.md` and on every output file. One attempt, hard stop after it.

**Duration and chance first.**
- **Duration:** about 150-270 CPU-hours (budget threshold 350), about 6-9 hours of wall time on 30 workers. That is
  more than 6 hours, so a first look at 10% of the run is registered (below).
- **Chance that the test passes:** about 35%.
- **Chance that it moves the project's target** (level 1 among predators in PredPreyGrass): about 1-2%. The model lies
  outside PredPreyGrass, the benefit of help (3 times its cost) is assumed, and the model already carries a level-1
  label under the user's reading.
- **What else it is for:**
  - It tests the strict reading of "starting rare". In the level-1 test, helping rose within 5,000 states in only 15%
    of the runs that started from 6 scattered discriminators. This rung asks whether, given time, helping arises in
    most runs from **no helping at all**, by mutation alone, while defectors keep arising, and then holds without a
    break.
  - It is the ladder's open item 17c ("emergence from zero", not pursued at closing).
  - It is also the framework's initiation question in evolution, where genes shape a policy: is the cooperative act
    reachable by mutation?

- **Goal:** level 1, strict reading. Level 1 means that cooperation starting rare rises and stays above a floor while
  defectors keep arising, and that arising and lasting both pass in the same setting against the same invaders.
- **How:**
  - Arising (Part A of the level-1 test) and lasting passed at 320 cells against D0 and Dhalf.
  - The run with invaders arising (Part C) passed only under the user's reading: helping that had risen held (30 of
    30), but it rose in only 30 of 200 runs.
  - Here every run starts with no helping, runs six times as long, and helping must become established and then hold
    without a break in most runs.
  - This test is a supplementary run with invaders arising. It does not repeat arising or lasting; those two results
    are inherited (section "Inherited results").
- **Where:**
  - Documents in this folder,
    `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17c_emergence/`
    (`PREREGISTRATION.md`, `README.md`, later `RESULTS.md`).
  - Code, after approval, in the same folder (`emergence.py`, `run_emergence.py`, `tests/`), cloned from
    `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/level1/`. That folder holds Part C
    of the level-1 test, which is this run's setting except for the start, the length and the reseeding in blocks.
  - It imports `.../ladder/level2_lasts/model.py`, `.../ladder/level2_lasts/lasts.py` and `.../ladder/level1/level1.py`
    (`immigrate`, `window_means`) without editing them, so their hashes still fix the earlier results.

## Inherited results (registered dependencies)

The label consequence below combines this test with two earlier registered results in the same model and settings.
They are reported separately, as the framework asks:
- **Lasts at 320 cells, passed:** `ecological_models/level2_lasts_ir/RESULTS.md`, commit `328ff63`, experiment hash
  `2ba6eed774b4d1a9`. D0 fixed 0 times against 46 neutral markers, Dhalf 0 times against 42.
- **Arises at 320 cells (Part A), dilemma (Part B) and the run with invaders arising under the user's reading
  (Part C), passed:** `ecological_models/level1_ir/RESULTS.md`, commit `1d69f92`, experiment hash `06c919103f196149`.

The runner checks, before it starts, that `level2_lasts/model.py`, `level2_lasts/lasts.py`, the rung-17b runner and
`level1/level1.py` are byte-identical to their versions at commit `1d69f92`. If any differs, it refuses to run.

## Setting

Part C of the level-1 test exactly (`ecological_models/level1_ir/README.md`, section "Part C"), with three changes:
the start, the length, and the reseeding in blocks.

The unchanged part:
- **Model:** rung 17a2's model on a 20 × 16 = 320-cell grid with 320 food units per state. It has local observation,
  private views, standing assessment, q = 0.8, b / c = 3, catches of 8, foraging, help from the store, background death
  0.1 per state, offspring placed in random order, and heritable genes g and b.
- **Arms:** **T** (reputations intact) and **X** (shuffled: a consulting individual reads a random other individual's
  view).
- **Mutation:** rung 17a2's rule. Each offspring mutates with probability 0.001, with normal steps of 0.05 in g, then
  in b, each clipped to [0, 1].
- **Immigration of the named invaders:** every 200 states from state 200 on, one individual drawn uniformly is
  replaced by an exact immigrant. Immigrants alternate D0 (genes (0, 0)) and Dhalf (half the replaced individual's g
  and b), D0 first. The immigrant keeps the replaced individual's cell, energy and views. The immigrant at state t is
  number t / 200, and its kind follows from that number. Tagging and recording are as in Part C, including rows taken
  just before a replacement.

**Change 1, the start:** all 320 cells hold defectors (genes (0, 0)), positions uniformly random, views all good,
energy zero.
- This is Part C's start without its 6 discriminator founders.
- No individual helps at the start. Helping can only appear by mutation of g.
- The start crashes, as in Part C: zero stored energy brings the population down to about 50, and it then settles at
  about 70-180 while helping is low.

**Change 2, the length:** 600,000 states per run, about 60,000 mean lifetimes. Immigrants arrive at states 200, 400,
…, 599,800: 2,999 per run (1,500 D0 and 1,499 Dhalf), none at the last state.

**Change 3, reseeding in blocks (so that a run can stop at the interim and resume in a fresh process):**
- A run is simulated in **blocks of 20,000 states**, at absolute boundaries 20,000, 40,000, …, 600,000. The stage
  boundaries 60,000, 300,000 and 600,000 are block boundaries.
- At the start of block j (j = 0, 1, …, 29), the model is called with the saved state, `reseed=True` and the seed
  `seed × 1,000 + j`, so its compiled generator restarts from a seed that depends only on the run's seed and the block.
  Within a block, the 200-state chunks continue the generator, as in Part C. Block 0 starts from the start described
  above.
- The immigration generator is likewise restarted at each block, as `numpy.random.default_rng((seed, j, 17))`.
- **A checkpoint at a block boundary t** holds the biological state at state t **after** the immigrant of state t has
  been applied, together with all observations up to state t (mean g, the rows, the immigrant log) and the CPU time
  so far. Nothing else carries over between blocks.
- Hence a run's result depends only on its seed, whether it runs in one process or is resumed in another. A test runs
  one short run (3 blocks of a reduced length) both ways, across a fresh-process restart, and requires identical
  output.
- This differs from Part C, where one generator ran through the whole run. The difference changes only which random
  numbers are drawn, not the model.

**Runs:** 200 per arm, seeds 2000-2199. T and X share seeds, so they share the start and the immigration draws until
the arms diverge.

**Recorded:**
- mean g at every state;
- every 100 states, the gene-state row (mean g, mean b, shares of discriminators, unconditional cooperators,
  defectors and others), the sizes of the D0 and Dhalf immigrant lineages, and the population;
- the immigrant log, the extinction state, and the CPU time of every block (kept in the checkpoint).

## Measures

- **Smoothed helping:** w(s) = mean of mean g over states s − 999 .. s, defined for s from 1,000 to the run's last
  living state (Part C's measure). **Floor 0.5** (Part C's floor).
- **First rise:** the first s with w(s) ≥ 0.5. **Established:** the first s with w(s) ≥ 0.9, written s_E.
  **False start:** a rise followed by a fall below 0.5 before establishment.
- **A run holds** if all of these are true:
  1. it lives to state 600,000;
  2. it is established by state 450,000 (s_E ≤ 450,000), so it is above the floor for at least the final quarter;
  3. w(s) ≥ 0.5 for **every** s from s_E to 600,000, without a break;
  4. mean g over the last 100 states is ≥ 0.5.
- A run that dies out does not hold. False starts before establishment are allowed: they are attempts that failed
  before helping took hold, and they are reported. A fall below the floor after establishment is not allowed, even if
  helping recovers.

## Criteria

- **(E1) T, helping arises from none and holds:** at least 160 of the 200 T runs (80%) hold.
- **(E2) X, the control does not gain helping:** in at least 180 of the 200 X runs (90%), the run lives to state
  600,000 and its mean g over the last 5,000 states is below 0.5. An X run that dies out stays in the 200 but does not
  count towards the 180 (as in Part C).
- **(E3) T against X:** T runs that hold are more frequent than X runs that hold, by a one-sided Fisher exact test
  with p < 0.01. Kept for continuity with Part C. Once (E1) and (E2) pass it passes too (at the weakest counts, 160
  against at most 20, p is about 10⁻⁴⁹), so it adds no hurdle.

**Rung 17c passed** if (E1), (E2) and (E3) all hold.

**Verdict order:**
1. **Incomplete, no verdict** if the user stops the run (allowed after the first look, or at any time). What was
   seen is reported, with no claim.
2. **Inconclusive** if the budget stop applies, or if more than 5% of the X runs die out. In the second case, E2 cannot
   tell "helping lost" from "population lost".
3. Otherwise **failed** if a kill rule stopped the run at the interim.
4. Otherwise **failed** if a criterion was missed.
5. Otherwise **passed**.

**Label consequence:**
- **If passed**, the indirect-reciprocity grid model's level-1 label at 320 cells (against D0 and Dhalf, dilemma)
  holds under the **strict reading as well**. This rests on three results:
  - arising and lasting, inherited (see "Inherited results");
  - this test: from no helping at all, helping became established and held without a break to the end, in at least
    80% of runs, while D0 and Dhalf kept arriving.

  The wording names the start (no helping), the length (600,000 states) and the share. Resistance to unconditional
  cooperators and to other mutants is not part of the label (see "Named invaders").
- **If failed**, the label stays as it is: level 1 under the user's reading, with the strict share of 15% stated. The
  failure is recorded with its cause:
  - helping did not become established in time;
  - helping was established but fell below the floor;
  - or the control gained helping.
- In every case the result is a fact about this model with b / c = 3 assumed, not about PredPreyGrass.

**Reported, not criteria:**
- the distribution of first-rise and establishment times. Runs that never rose are shown as censored: at their
  extinction state (marked as extinct), at 600,000, or at the state where the run was stopped (marked as stopped);
- false starts per run;
- falls below 0.5 after establishment, the lowest w after establishment, and whether helping recovered (recovery,
  entry check 7);
- the largest D0 and Dhalf lineages;
- the share of T runs established by 150,000, 300,000 and 450,000;
- the population while helping is low and once it is established;
- the X arm's highest w;
- the share of runs that hold if (2) of the hold definition is relaxed to s_E ≤ 600,000 − 1,000 (descriptive).

## First look at 10% (state 60,000; informs the user, not a kill rule)

After every run has reached state 60,000, report to the user:
- T and X counts of runs with a first rise, with w ≥ 0.5 at state 60,000, and established;
- the established T runs' populations;
- the CPU time spent, and the projected total;
- a new prediction for (E1), and advice to continue or stop.

What the pilot (below) implies for this point, if rises from no helping follow Part C's late risers:
- **first rise:** about 20-25% of T runs;
- **w ≥ 0.5 at state 60,000:** about 20%;
- **established:** only about 2-5%.

A low count of established runs at this point is therefore expected and is no reason to stop by itself. The look
replaces neither the interim check nor the registered tests.

## Interim check (state 300,000; kill rules)

After every run has reached state 300,000:
- **Futility (T):** count the T runs that are alive, established by 300,000, and have stayed at w ≥ 0.5 since. If
  there are fewer than 110 of 200, stop. The verdict is failed (stopped for futility).
  - Reason: with a constant rate of establishment from state 40,000 on, 110 established by 300,000 implies about 72%
    by 450,000. The bar is 80%. Even if no established run falls, the chance of reaching 160 is then far below 20%
    (Codex: about 0.03%).
- **Control (X), a heuristic:** if more than 20 of the 200 X runs have w(300,000) ≥ 0.5, stop. The verdict is failed
  (stopped: the control gained helping). (E2) allows at most 20 X runs above the floor at the end. Such runs could
  still fall later, so this rule judges early, which is why it is called a heuristic.
- **Budget:** project the cost of the second half. Count every living T run, and every established X run, at
  **6.8 CPU-seconds per 1,000 states** (the early risers of Part C, established for most of their runs: 684 s per
  100,000 states). Count the other living X runs at the X arm's first-half cost per state. If the CPU
  time spent plus this projection exceeds 350 CPU-hours, stop. The verdict is inconclusive.
- **Reference:** the interim uses only this run's own T and X arms (same batch, same code version).

## Order and files

1. Tests, with pytest's exit code 0, including the fresh-process restart test and the check of inherited files.
2. Blocks 0-2 for all runs (to 60,000), then the first look, reported to the user.
3. Blocks 3-14 (to 300,000), then the interim check.
4. Blocks 15-29 (to 600,000), then the analysis.

- Each stage refuses to start until the stages before it are complete. It checks the summaries and also the
  checkpoints of every run.
- The user may stop the run after the first look, or at any time; the run continues only if they do not.
  - A stop is recorded as `data/user_stop.json`. Every run then halts at its next block boundary, and no later stage
    starts except the analysis.
  - After a stop, each run is analysed to the state it reached.
- The first look's numbers are written by the runner (`data/look.json`). The new prediction and the advice are given
  to the user by the assistant, who watches the run.
- Raw output goes to `~/simulation_results/ir_rung17c/`, summaries to `rung17c_emergence/data/`.
- **Experiment hash:** the model, the lasts settings, the rung-17b runner whose constants the model is called with,
  `level1.py`, `emergence.py` and the whole runner. Every output file and summary carries it and is checked.
- **Hard stop:** one attempt. No other lengths, starts, floors, bars, schedules, seeds or mutation rates. A failure
  does not lead to a longer rerun without a new approval.

## Entry checks (PredPreyGrass CLAUDE.md section 3, point 2)

As in the level-1 test:
- **1 (cheating pays at the level reached):** met. D0 fixed in 51% of the lasts test's shuffled trials.
- **2 (the ecology produces the benefit):** **missing**, b / c = 3 is assumed.
- **3 (more food, not moved):** **missing**, for the same reason.
- **4 (protection acts many times per life):** met.
- **5 (strict at least as good as lenient):** partial. Unconditional cooperators lost against markers in the lasts
  test, as a partial test only.
- **6 (evolving traits, continuing mutation, half-hearted cheaters):** met. g and b evolve from zero, mutation
  continues, and Dhalf immigrants are partial cheaters.
- **7 (recovery):** reported (falls after establishment, lowest w, recovery).
- **8 (control loses cooperation; tests finish):** (E2). This test uses no neutral trials.

**Neutral baseline:** this test has none of its own. It is a supplementary run with invaders arising, and arising
against neutral markers is inherited from Part A of the level-1 test. Its comparison is with the shuffled control,
which has the same mutation and immigrants. E1-E3 alone are not the framework's full test of level 1.

**Named invaders:**
- **D0 and Dhalf immigrants** (2,999 per run, each kind every 400 states, over 200 seeds per arm): the named set, as in
  the inherited lasts and level-1 tests.
- **Mutants** of g and b arise continually but are not guaranteed to be exposed in any given form. Mutation does not
  produce exact unconditional cooperators (genes (1, 1)) in one step. Mutants are therefore not named invaders, and the
  label makes no claim about them. Unconditional cooperators remain a partial test, as in the lasts test.

## Pilot before registration (disclosed)

These are not new runs. The level-1 test's Part C output (`~/simulation_results/ir_level1/partC/`, 200 T and 200 X
runs of 100,000 states, seeds 1000-1199, experiment hash `06c919103f196149`, from 6 discriminators among 314
defectors) was looked at on 2026-12-22, after that test's verdict and before this draft. Its numbers chose the length,
the hold definition and the bars, so they are disclosed here. Script:
[`pilot_from_level1_partC.py`](pilot_from_level1_partC.py). It reads only, checks the file count and the experiment
hash, and reproduces every number below.

**T arm:**
- No run died out.
- **30 runs rose by state 5,000** (Part C's "risen").
- **63 runs rose later.** In all 63, recorded mean g was exactly 0 at some state before the rise, so helping
  reappeared by mutation after it had vanished. That is the case this rung starts from. (Whether the original founders'
  lineages had died out cannot be told: Part C relabels everyone at the first immigration.)
- First-rise times of the 63 late risers, at the 10th, 25th, 50th, 75th and 90th percentiles: 32,900, 42,700, 53,500,
  66,300 and 80,700 states.
- 25 of the 63 late risers fell below the floor again after their first rise (false starts).
- 67 runs became established (w ≥ 0.9), and **none of them fell below 0.5 afterwards**.
- 68 runs had w ≥ 0.5 over all of the last 25,000 states.

**The 170 T runs that did not rise by state 5,000, at state 60,000:**
- 39 had a first rise;
- 33 had w ≥ 0.5;
- 6 were established.

**Establishment of those 170 runs over time:** the number established by each state was

| State | 10,000-30,000 | 40,000 | 50,000 | 60,000 | 70,000 | 80,000 | 90,000 | 100,000 |
|---|---|---|---|---|---|---|---|---|
| Runs | 0 | 1 | 2 | 6 | 18 | 21 | 29 | 37 |

From 60,000 to 100,000, 31 of 164 remaining runs became established: about 5% per 10,000 states. Over 40,000 to
100,000 the rate is about 4%.

**X arm:** no run rose; none died out.

**Cost:** mean CPU time per 100,000-state run was:

| Runs | CPU seconds |
|---|---|
| All T runs | 248 |
| The 30 early risers, established for most of the run | 684 |
| All 67 runs established at some point (diluted by low-helping states before establishment) | 499 |
| T runs that never rose | 113 |
| X runs | 119 |

The whole Part C took 20.4 CPU-hours.

**Projections behind the bars and the duration (assumptions, not results):**
- **Establishment:** if the rate stays at 4-5% per 10,000 states from state 100,000 on, then about 80-86% of T runs
  are established by state 450,000. The pilot covers at most 100,000 states, and in it no established run fell back.
  The rate may fall if some runs stay stuck (for example at low population). It may rise, because no founder groups are
  lost here. The 80% bar therefore sits near the projected share, and (E1) is close to a coin flip.
- **Cost:** if T runs are established for about 60% of their length on average, T costs about 200 × 6 × (0.6 × 684 +
  0.4 × 113) s ≈ 150 CPU-hours, and X about 40 CPU-hours: about 190 in all (150-270 over plausible shares). Spread over
  30 workers, that is about 6-9 hours, with a tail from the slowest runs.

## Forecast (before any registered data; subjective)

| Event | Chance |
|---|---|
| Not stopped at the interim | 65% |
| (E1): at least 80% of T runs hold without a break | 38% |
| (E2) | 92% |
| (E3) | follows from (E1) and (E2) |
| No budget stop, X extinctions at most 5% | 95% |
| **Rung 17c passed (strict reading of level 1 shown)** | **about 35%** |

## Decisions for the user before approval

1. **Length:**
   - **600,000 states (this draft):** about 6-9 hours and 150-270 CPU-hours, pass about 35%.
   - **1,000,000 states:** establishment by 750,000, final quarter from 750,000. About 12-15 hours and up to about 400
     CPU-hours; pass about 50% by the same projection.
   - **400,000 states:** establishment by 300,000. About 4-5 hours, pass about 20%.
2. **Bar of (E1):** 80% (this draft), or 90%, the Kanwal & Gardner precedent of 18 of 20, which lowers the pass chance
   to about 15-20% at 600,000 states.
3. **Start:** all defectors with zero energy, which crashes (this draft and Part C), or a burn-in of 2,000 states
   without mutation and immigrants, to start from the settled low-helping population. The burn-in changes little, but
   it removes the crash from the run.
4. **Label:** whether a pass replaces "under the user's reading" in the level-1 label (this draft: yes, with the
   wording named above), or is reported beside it.

## Review (Codex, gpt-6.1-sol, medium, 2026-12-22, of the first draft)

Nine findings, all addressed in this revision.

1. **"Holds" allowed a collapse after establishment** if helping recovered before the final quarter. A run now holds
   only if it is established by 450,000 and stays at w ≥ 0.5 without a break from then on.
2. **Extinct X runs counted towards (E2).** They now stay in the denominator without counting towards it, as in
   Part C.
3. **The resume plan did not work with the model's compiled generator, or across the 60,000 boundary.** Replaced by
   reseeding in blocks of 20,000 states at absolute boundaries, with a defined checkpoint content and a fresh-process
   test.
4. **The established-run cost (428 s) was not supported.** Replaced by 684 s (early risers), and the duration and
   budget were raised accordingly.
5. **The first-look forecast confused a first rise with establishment.** Both are now given.
6. **The pilot script did not reproduce every number.** It now does, and it checks the files and the hash. "After the
   founders were lost" was replaced by "after mean g reached 0".
7. **The inherited results were not registered as dependencies.** They now are, with hashes and a byte-identity check.
   E1-E3 are stated not to be the full test by themselves.
8. **The named invaders went beyond what is repeatedly introduced.** They are now limited to D0 and Dhalf; mutants and
   unconditional cooperators are outside the label.
9. **A user stop and censoring were undefined.** A user stop now gives "incomplete, no verdict", censoring is split
   into extinct, end of run and stopped, and the domain of w is stated.

Codex also confirmed the T futility arithmetic (about 72% projected; chance of 160 about 0.03%). It noted that (E3) is
redundant once (E1) and (E2) pass, and that the X kill rule is a heuristic. Both are now stated.

**Code review (Codex, gpt-6.1-sol, medium, 2026-12-22, before registration).** Five findings, all fixed:
1. A user stop did not halt the workers. Now every run halts at its next block boundary and later stages refuse to
   start; tests cover this.
2. The budget used 6.84 instead of 6.8 and costed established X runs at the low X rate. Both now follow the rule
   above.
3. The stage gates trusted the summary files alone. They now also require the earlier segments' checkpoints, and a
   missing checkpoint is an error after the first segment.
4. Analysis after a user stop cut every run at the slowest run's state. Each run is now analysed to its own state.
5. Some registered descriptive outputs were missing: recovery, population at low and established helping, the
   relaxed hold, and the CPU time per block. They were added.

It also found a test assertion that was never evaluated (fixed) and coverage gaps: an X restart through the production
checkpoint files, rejection of a checkpoint from other code, the stage gates, and exact cases at 450,000 and at
350 CPU-hours. Tests for all of these were added (26 tests). A targeted re-review found two minor defects outside E1-E3, fixed before the run (`RESULTS.md`).

**Targeted re-review of the draft (same model and effort, same day):** all nine fixes addressed, no new material defect. It noted
that equality across a fresh-process restart still has to be shown by the promised test. A review of the code follows
before registration.
