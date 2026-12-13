# Food calls: pre-registration (rebuilt after Torney, Berdahl & Couzin 2011)

**Status: registered 2026-12-13; nothing run.** Approved by the user on 2026-12-13 ("proceed with your
suggestions"; PredPreyGrass/CLAUDE.md section 6, commit 021d4664). One pre-registration, one round, hard stop
after it. A first draft was rewritten after a Codex review (gpt-6.1-sol, medium) before any run; what changed is
listed at the end of this file.

Paper: Torney CJ, Berdahl A, Couzin ID (2011) Signalling and the evolution of cooperative foraging in dynamic
environments. PLoS Comput Biol 7(9): e1002194.

## Question

When a forager that finds short-lived rich food calls others to it, does calling last, although a listener that
never calls pays no cost? Does cheating pay, and is calling lost in a control?

## Goal, how, chance, where

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 2 (once calling is common, rare cheaters are selected out
  although cheating pays). Level 1 (a rare caller takes over more often than a neutral mutant, and more often than
  cheaters take over) is **not tested**: see "What is not tested". All earlier food-gift lines moved food instead
  of adding it. A call can add food that would otherwise be missed.
- **How:** rebuild the paper's reduced model (Part A), then test it with the project's own tests (Part B): a calling
  rate that evolves by degrees, never-callers and half-callers that keep arising, a control, and a check whether
  not calling pays.
- **Where:** `EvolvedCooperation/ecological_models/food_calls/`. The layout (parameters in the script, runner,
  raw rows as JSON lines, verdict file, tests) follows `EvolvedCooperation/ecological_models/restrained_grazing/`;
  the model itself is new, because the paper's foragers move in open space and cannot stay on food.
- **Chance (estimate record):**
  - Part A, all four patterns met: about 35% (first draft: 45%, before the bars were made stricter).
  - Screen passes (Part A patterns, calling kept in Part B, control loses calling in both placements): about 28%.
  - Calling kept in Part B, as a minority (if Part B runs): about 70%.
  - Level 2 (once calling is common, rare cheaters are selected out): about 3% with newborns placed at random,
    about 6% with newborns at the parent's place. Level 2 with a dilemma: about 2%.
  - Calling rises from a start without callers: about 25%. A single caller's line survives more often than a
    neutral one: about 3%.
  - Not calling pays when all call: about 90%. Not calling pays at the level the population reaches: about 15%.
  - More food at the level reached, after the cost: about 75%.
  - If the screen passes, level 2 in PredPreyGrass: about 5%.
  - Reasons: the paper itself reports a stable mixture with a fixed number of callers, not a population of callers
    that keeps cheaters out; at such a mixture both types do equally well, so cheating should neither pay nor cost.
    Its callers are kept by a direct return (callers they recruit call them back), which needs foragers that
    cannot stay on food. PredPreyGrass predators can stay on grass.

## What the paper shows, and what it does not give

The paper's evolution runs (its Figures 2 and 3) use a turbulent food field. Its **reduced model** (Figure 4) has
one round food patch that jumps to a random place every T time units, and foragers that move at constant speed and
cannot stop. The paper states for both models:

1. Above a threshold number of callers, callers take up more food than non-callers; with many callers both take up
   about the same (Figures 3a, 3b, 4; Video S1).
2. Evolution leads to a stable mixture with a fixed number of callers, which non-callers cannot replace (Figure 2,
   Figure 3d).
3. Calling is supported in part of the range only: the food must be localised and must be lost now and then
   (Figure 2; text on the reduced model).
4. Mean uptake rises with the number of callers (Figure 3c).

Reproduction in the paper is well mixed (roulette wheel on fitness), so its callers are not kept by living near
relatives. The paper's summary names the mechanism: a caller is more likely to benefit from a call by another
caller later, because calling raises the number of foragers around it.

**Not given in the paper's text** (the values are in figures or absent), and therefore chosen here before any run:
forager speed, hearing range, turning noise, time step, length of a generation and the population size of the
reduced model. The paper's cost is a fixed amount (5% or 10% of the mean food value) in the turbulent model; the
reduced model has no cost or evolution in the paper. This is why the work is called **rebuilt after** the paper,
not a replication.

## Model (rules R1-R10)

- **R1 World.** A square of side 1 with wrap-around. One round food patch of radius R. It stays T time units, then
  jumps to a uniformly random place. Food inside is uniform and is not used up.
- **R2 Foragers.** N = 512 points. Speed 1, constant; a forager cannot stop. Time step 0.01.
- **R3 Movement.** Each step the heading changes by a normal random angle with standard deviation 0.2 rad
  (2 per square root of time), then the forager moves 0.01.
- **R4 Uptake.** A forager inside the patch takes up food at rate 1, outside at rate 0.
- **R5 Calling.** Each forager has a calling rate q between 0 and 1. Each time it enters the patch it decides once,
  with probability q, to call during that visit; it then calls in every step until it leaves the patch or the patch
  jumps away. q = 1 is the paper's signaller, q = 0 its non-signaller.
- **R6 Hearing.** A forager outside the patch hears every calling forager within distance 3R (the outer ring of
  width 2R of the paper's analysis). If it hears at least one, it sets its heading to the sum of the unit vectors
  toward the callers it hears (paper, equation 8); the noise of R3 is then added. All foragers respond alike,
  whatever their own q. Foragers inside the patch ignore calls (paper, equation 7). For speed: when more than 32
  foragers call in one step, 32 of them are drawn at random for that step and only these are heard.
- **R7 Cost.** While calling, a forager takes up food at rate 1 - k instead of 1. k = 0.05 or 0.10. (Departure: the
  paper subtracts a fixed amount; here the cost is a share of the caller's own intake while it calls.)
- **R8 Fitness and reproduction.** A generation lasts 16 time units (1,600 steps). Fitness is the food taken up.
  Then N offspring are drawn; each picks a parent with probability proportional to fitness and inherits its q. All
  parents die. If nobody took up food, parents are picked uniformly.
- **R9 Start of a generation.** The patch is at a new random place. Foragers start at random places (as in the
  paper's well-mixed population) or, in the variant **newborns at the parent's place**, where their parent ended.
  Headings are random.
- **R10 Mutation (Part B only).** With probability 0.002 per birth. In 80% of mutations q changes by a normal step
  with standard deviation 0.05 (kept between 0 and 1); in 20% q becomes 0, 0.5 or 1 with equal chance. So
  never-callers, half-callers and full callers keep arising.
- **Control: calls that point to a random place.** As R6, but a forager that starts to hear a call heads for a
  uniformly random place in the square, for as long as it keeps hearing, instead of toward the callers. Callers pay
  the same cost. This removes the direction in the call. It is not the same as no call at all: a call is still
  heard only near food, and it still changes how listeners move (they leave in a straight line). So the comparison
  is a true direction against a random one. (A new random heading in every step would hold listeners near the
  callers; a fixed random place does not.)

Settings: the paper's eight (R = 0.05, 0.10; T = 1, 2, 4, 8) and two outside the range the paper describes:
**rarely lost** (R = 0.05, T = 16: one place per generation) and **not localised** (R = 0.30, T = 2).

Seeds are fixed in `run.py` by part, setting, arm and replicate (`seed_of`). Seeds from 900,000,000 are for
development only and are used in no registered run.

## Part A: the paper's patterns

**A1, uptake by number of callers (paper Figure 4).** For each of the eight paper settings and each
n = 2, 4, 8, 16, 32, 64, 128, 256: a population of n callers (q = 1) and 512 - n never-callers (q = 0), no cost
(k = 0), no selection, 200 independent generations. u_S and u_NS are the mean uptake of callers and never-callers
over those generations; the relative advantage is a(n) = (u_S - u_NS) / u_S (a ratio of means). Intervals:
percentile intervals from resampling the 200 generations 10,000 times (callers and never-callers of a generation
stay together), at 99.375% (0.05 divided over the eight caller numbers of a setting). The **peak** of a setting is
its largest a(n).

**A2, evolution with two types (paper Figures 2 and 3d, moved to the reduced model).** Callers (q = 1) and
never-callers (q = 0), no mutation, 300 generations, 20 seeds, in all ten settings, with k = 0.05 and k = 0.10, from
two starts: 8 callers (the paper's start) and 64 callers. Per seed: the mean number of callers over the last 60
generations (241 to 300). A setting and start **keeps** callers if that number is at least 8 in at least 15 of 20
seeds, **loses** them if it is below 1 in at least 15 of 20 seeds, and holds a **stable mixture** if (i) the number
is between 8 and 460 in at least 15 of 20 seeds, and (ii) the median over seeds for generations 241 to 300 differs
by less than 20% from the median for generations 181 to 240.

| Pattern | Test | Met if |
| --- | --- | --- |
| P1 callers ahead only above a threshold number (claim 1) | A1 | In at least 6 of 8 settings: the peak is at least 0.05, is not at n = 2, its interval lies above 0, and the upper end of the interval of a(2) lies below the peak |
| P2 the lead shrinks with many callers (claim 1) | A1 | In at least 6 of 8 settings: the peak is above 0 and the upper end of the interval of a(256) lies below half the peak |
| P3 stable mixture (claim 2) | A2, k = 0.10 | At least one paper setting holds a stable mixture from the start of 8 or of 64; and where both starts keep callers in that setting, their medians differ by less than a factor 1.5 |
| P4 part of the range (claim 3) | A2, k = 0.10 | Callers are lost in both outside settings, from the start of 8 and from the start of 64 |

**Patterns rebuilt** = P1 to P4 all met. If runs are missing, the patterns count as not rebuilt. Reported without a
bar: a(n) at each n with its interval; whether the peak is smaller at T = 8 than at T = 1 (paper, equation 17);
the number of callers kept at k = 0.05 against k = 0.10 (paper: cost changes it little); whether the number kept
lies where a(n) falls to k; the start of 64 against 8 (a threshold would show as loss from 8 and a mixture from
64); mean uptake of never-callers by n (claim 4: what callers give to others, when rare and when common).

**Setting for Part B (rule fixed here).** Among the eight paper settings that keep callers at k = 0.10 from the
start of 8: the one with the highest median number of callers. Ties: smaller T, then smaller R. If none keeps
callers from 8, the same rule on the start of 64. **Kill rule:** if no paper setting keeps callers from either
start, Part B is not run and the line stops.

## Part B: the project's tests, in the chosen setting

N = 512, k = 0.10, mutation R10.

**Evolution arms**, 20 seeds each, 600 generations, measured over the last 100: the mean calling rate (mean q) and
the share of low callers (q below 0.5).

| Arm | Calls | Newborns | Start |
| --- | --- | --- | --- |
| E1 | real | at random | all q = 1 |
| E2 | to a random place (control) | at random | all q = 1 |
| E3 | real | at the parent's place | all q = 1 |
| E4 | to a random place (control) | at the parent's place | all q = 1 |
| E5 | real | at random | all q = 0 |
| E6 | to a random place (control) | at random | all q = 0 |

**Single-mutant trials**, 2,000 per row and placement (newborns at random; at the parent's place), no mutation,
at most 100 generations, stopped when the mutant's line is lost or has taken over. Outcome: **survives** (taken
over, or still present at generation 100).

| Trial | Calls | Residents (511) | Mutant (1) |
| --- | --- | --- | --- |
| never-caller | real | q = 1 | q = 0 |
| half-caller | real | q = 1 | q = 0.5 |
| marked caller (neutral) | real | q = 1 | q = 1, marked |
| never-caller, control | to a random place | q = 1 | q = 0 |
| half-caller, control | to a random place | q = 1 | q = 0.5 |
| marked caller, control (neutral) | to a random place | q = 1 | q = 1, marked |
| caller | real | q = 0 | q = 1 |
| marked never-caller (neutral) | real | q = 0 | q = 0, marked |

Earlier lines tested takeover. Here takeover cannot be resolved within the budget (a neutral line of one in 512
takes over in about 4 of 2,000 trials, after about a thousand generations), and in a stable mixture a cheater can
spread without ever taking over. So these trials test survival of the line to generation 100 against a neutral
line, which is a weaker test than takeover; takeovers are reported. Whether calling stays common is decided by the
mutation arms.

**Gain from not calling.** Four probes with q = 0 and four with q = 1 replace eight random foragers of a
population; one generation of foraging, no selection; repeated 100 times with new probes. In each generation a
probe's food is divided by the mean food of all foragers in that generation (reproduction depends on food relative
to the others); a generation in which nobody took up food is skipped and counted. w0 and w1 are the means of that
relative food for the q = 0 and the q = 1 probes; g = (w0 - w1) / w1. So g compares the two extremes: it is
positive where calling less pays. Measured in:

- the final populations of E1, foragers placed at random in each generation ("the level reached", 20
  populations);
- the final populations of E3, with all foragers at the places where they would start the next generation (so who
  lives next to whom is kept; 20 populations);
- a population of all q = 1 ("when all call"; 20 seeds);
- a population of all q = 0, so that the four q = 1 probes are the only callers ("when calling is rare"; 20
  seeds; reported, no bar).

Interval: 95% percentile interval of the mean of g over the 20 populations or seeds, 10,000 resamples. A
population in which g is undefined (w1 = 0) is left out and counted. For every interval in this file the runs are
put in a fixed order first and the resampling uses one fixed seed, so a verdict does not depend on which run
finished first. An arm with a missing seed or a value that is not a number is not evaluated.

**Food.** Mean food per forager over 20 generations, 20 seeds or populations each: (a) all q = 1 with k = 0 (what
calling can bring in, before the cost), (b) all q = 0, (c) the final populations of E1 with k = 0.10 (after the
cost). Ratios of means; 95% percentile intervals from resampling both groups 10,000 times.

| Criterion | Met if |
| --- | --- |
| **Kept** (not level 2 by itself) | In at least 15 of 20 seeds of E1, mean q is at least 0.05 and at least three times the median of E2 |
| **Control loses calling** (also check 8) | Mean q below 0.05 in at least 15 of 20 seeds of E2, and of E4 |
| **Cheating pays when all call** | g at least 0.01 with an interval above 0, in the all-call population |
| **Cheating pays at the level reached** (check 1) | g at least 0.01 with an interval above 0, in the final populations of E1 (for E3: in its final populations) |
| **More food** (check 3) | Food in the final populations of E1 (c) at least 1.10 times that with none calling (b), interval above 1. (a) against (b) is reported |
| **Level 2a, single cheaters selected out** (per placement) | Never-caller and half-caller each survive less often than the marked caller (one-sided Fisher exact test, p below 0.0125 each) |
| **Level 2b, calling stays common** (per placement) | In at least 15 of 20 seeds (E1; E3): mean q at least 0.90 and share of low callers at most 0.10 |
| **Control, the same cheaters spread** (per placement) | With calls to a random place, never-caller and half-caller each survive more often than the marked caller (one-sided Fisher exact test, p below 0.0125 each) |
| **Rises from zero** (descriptive, no level) | E5 meets the "kept" rule against E6, and E6 has mean q below 0.05 in at least 15 of 20 seeds |
| **Single caller** (descriptive, no level) | Whether the caller's line survives more often, or less often, than the marked never-caller's (one-sided Fisher exact tests, p below 0.025), per placement |

Level 2b asks for a population of callers (mean q of at least 0.90, at most one in ten a low caller), so that the
single-mutant trials, which use residents with q = 1, challenge about the population that was reached. A small
difference remains (up to a tenth of the residents may call less). If 2b is not met, level 2 is not met, whatever
the trials show.

**Validity.** V1: a test that asks whether a line survives less often than the neutral line needs at least 8
neutral survivors among the 2,000 trials (with fewer, even no surviving cheater cannot reach p below 0.0125);
otherwise that test is invalid, and level 2 in that placement is "cannot tell" (unless level 2b or a control
already fails it: then it is "not met"). The share of neutral trials resolved by generation 100 is reported. V2: all registered runs present; a criterion with missing runs is not evaluated, and the screen
and the levels that need it count as not met.

**Expected level of the control.** Mutation alone keeps some calling: with R10 and a cost of 0.10, a rough
calculation gives a mean q near 0.02 once selection and mutation balance, reached within about 300 generations.
The bar of 0.05 lies above that. If the control stays above 0.05, slow decline is one possible reason next to a
remaining benefit; the series are stored and reported.

**Verdicts.**

- **Screen passes** = patterns rebuilt (Part A) and "kept" and "control loses calling".
- **Level 2** (once calling is common, rare cheaters are selected out), per placement = level 2a (valid) and level
  2b and "control loses calling" in that placement and "control, the same cheaters spread" in that placement.
  **With a dilemma** = also "cheating pays at the level reached" in that placement.
- Everything else is reported descriptively, among it the mixture itself (how many callers are kept), whether
  newborns at the parent's place change the outcome, and the two "rare caller" rows.

**What is not tested.** Level 1 as the project defines it (a rare caller takes over more often than a neutral
mutant, and more often than cheaters take over): takeover cannot be resolved at this population size within the
budget, and the paper's own result is a mixture in which neither type takes over. "Rises from zero" and "single
caller" describe the first step only and give no level-1 verdict. Also not tested: food that runs out, foragers
that can stay on food, and any world with energy stores, births and starvation.

## The eight entry checks (PredPreyGrass/CLAUDE.md section 3)

| Check | State | Note |
| --- | --- | --- |
| 1. Cheating pays at the level really reached | Unknown, expected missing | At a stable mixture both types should do equally well; measured by g |
| 2. The ecology produces the benefit, rare and common | Partly | The benefit comes from finding and holding the patch; a lone caller gains nothing; the cost is set by hand |
| 3. More food, not moved | Expected met | Food is not used up here, so "more food" means more food taken up, measured after the cost at the level reached; a world where food runs out is not tested |
| 4. Protection acts many times per life | Met by design | Every patch visit |
| 5. Strict do as well as lenient | Missing | No recognition: everybody hears every call, callers cannot leave out never-callers |
| 6. Evolving traits, half-hearted cheaters, mutation in the first screen | Met in Part B | R10, half-callers. Part A, which comes first, has the paper's two fixed types |
| 7. Protection that has run down can recover | Unknown | E5 starts without callers; that tests a rise from zero under mutation, not every run-down state |
| 8. Control loses cooperation, also with newborns next to the parent; tests can finish | Tested | E2, E4, control trials; the trials end at generation 100 by design (survival, not takeover) |

## Budget, interim check, hard stop

- **Budget:** this one pre-registration. Expected computing time about one to two hours on 10 cores.
- **Interim check with kill rule:** Part A runs first. Part B runs only if the kill rule above does not apply. The
  job is stopped if it runs longer than 6 hours; then only parts that are complete are judged, and the screen
  counts as not passed.
- **Hard stop:** after the results, whatever they are. No second round, no tuning. Unregistered checks only if
  small, and labelled as such. Anything further needs the user's approval.
- **Looking at partial results:** the Part B setting follows from Part A by the rule above; no other choice
  depends on results.

## Development before registration

Before this registration the simulator, the runner and their tests were written and timed: mechanics (wrap, patch,
call decision per visit, hearing, cost, reproduction, mutation), the verdict rules on made-up rows, an end-to-end
run of a toy plan (24 foragers, generations of 40 steps, a handful of runs; its outcomes mean nothing and were not
looked at) and speed (45 to 120 ms per generation). Tests of the model use development seeds. No registered
quantity (uptake curves, evolution outcomes, trials, gain, food) was computed or looked at with the registered
model. Any change of a model value or a bar after the registration commit and before the first run is an amendment
and is marked here.

## Review before the first run

Codex (gpt-6.1-sol, medium) reviewed the first draft and the model code on 2026-12-13, before any run. Changed
after its findings:

1. Level 1 is no longer given a verdict: survival of a line to generation 100 does not test takeover.
2. The control now has its own single-mutant trials, so that the same cheaters can be shown to spread with the
   mechanism off.
3. Level 2b asks for a mean calling rate of at least 0.75; before, a population of half-callers could have passed.
4. The gain from not calling in E3's populations is measured with the foragers at their own places; before, they
   were placed at random, which removed who lives next to whom.
5. The gain uses food relative to the mean of the same generation; "when nobody calls" is now called "when calling
   is rare".
6. The control is described as a random direction against a true one, not as "no information".
7. P1 to P4 were made stricter (threshold, clear decline, stable mixture in single seeds and over time, loss in
   both outside settings from both starts); A1 has 200 generations per point and intervals corrected for the eight
   caller numbers.
8. The trials are named for what they test (survival of a line), with a power condition instead of a resolution
   condition.
9. "More food" is judged after the cost at the level reached.
10. A bug in the trial code (a mutant rate of 0.5 could be cut to 0 when the resident rate was given as a whole
    number) was fixed and is tested.

Not changed: one control only (no "no call at all" arm), and the bars of 15 of 20 seeds, which are counts, not
tests of an underlying rate.

A second Codex pass (same day, before any run) checked these changes and reviewed the code. It found the fixes
adequate except one, and four defects in the runner. Changed after it:

11. Level 2b was raised from a mean calling rate of 0.75 to 0.90 with at most one low caller in ten: three callers
    in four with one never-caller in four could have passed, while the trials use residents who all call.
12. The 6-hour rule now also stops a run that hangs, and writes a verdict ("screen not passed", complete parts
    only); before, the run would only have ended with an error.
13. Runs are put in a fixed order before resampling; before, an interval could differ slightly with the order in
    which runs finished.
14. An arm with a value that is not a number is not evaluated; before, such a value in the control could have
    removed the "three times the control" bar.
15. "Cannot tell" is now written out for level 2 when the trials lack power, and the runner checks that every
    registered run is present exactly once.

A last Codex pass on these changes only (same day, before any run) found one more defect and no other material
issue:

16. Level 2 with missing trial runs is now reported as "not met", as V2 says; the code wrote "cannot tell".
