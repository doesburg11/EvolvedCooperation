# Sharing meat that rots: results

## Correction (2026-12-17, after the verdict): the screen had no true never-givers

**The fault.** [PREREG.md](PREREG.md) says that a forager with limit 0 never gives. In `world.py` a forager gives while its partner's debt is below its limit, and that debt drops below 0 once the forager has received more
gifts than it gave. So the type registered as "never-giver" never gives *first*, but it does pay back. Codex found this while reviewing a follow-up; it was then confirmed in the code and measured
(`limit0_check.py`, output in `data/limit0_check.txt`). The tests had tried limit 0 only where the forager had not received a gift before, so paying back was never tested.

**What it means**

- **The registered question is not answered as registered:** a registered cheater, the one that never gives, was missing. "0 of 24, both levels" is correct for the model as run, whose limit-0 type was milder than planned.
- **Level 1 is affected most.** Births in a lifetime of rare givers (limits 1 to 3, fixed types, residents = 1):

  | Residents | as run (they pay back) | true never-givers |
  | --- | --- | --- |
  | 8 ecologies with the best prospects | 1.13 to 1.67 | 0.86 to 0.98 |
  | the other 16 | 1.00 to 1.62 | 0.67 to 0.97 |

  With true never-givers rare givers thus had fewer births in all 24 ecologies. That giving started from rare in the screen says nothing about starting among true never-givers.
- **Level 2 less, as far as measured.** Limit-0 foragers made 1% of all gifts in the memory runs of the 8 best ecologies and 5% in the other 16. With fixed types, true never-givers did on average a little worse than the type that was run among residents
  with limit 2 in those 8 (0.91 times the residents' births against 0.95), and a little better among residents with limit 4 in the other 16 (1.22 against 1.16); the ranges overlap.
- **The control kept more giving than it should:** there limit-0 foragers made 22% (8 best) and 33% (the other 16) of all gifts. This may be part of why the control missed its bar in 7 ecologies.
- **Not affected:** the population in which everybody has limit 0 (no gifts at all), and the calculation in `PredPreyGrass/research_notes/forager_nonlinear_food_value`, which is separate code.

How a corrected screen would end is not known. Givers becoming stingy, the main change seen, concerns another trait, so it may well happen there too; that is a guess. The runs of section 1 can be reproduced
at `3739da6`. The fault has since been repaired and the screen run again, with the user's approval: section 2, also not passed. In section 1, *limit 0* is the type that pays back but never gives first, and *cheaters* are those
with limit 0 or keeping at least six tenths of a carcass.

## 1. The registered screen (2026-12-17): NOT PASSED, level 1 and level 2, for the model as run

**Why this round:** the first screen of gifts of rotting meat in which giving and strictness both evolve, registered in [PREREG.md](PREREG.md) and approved as one screen with
a hard stop. Registered at `3739da6`, run at the same commit on 2026-12-17, 01:53 to 02:23 (1,774 seconds, 28 processes, unit `rotting-meat-screen`). No partial results were looked at.

```
./.conda/bin/python -m ecological_models.rotting_meat_exchange.screen --out ecological_models/rotting_meat_exchange/data/screen
```

**In short:** giving wore down almost everywhere, whether everybody started as a giver or with limit 0. Limit 0 did not take over in the better settings. Instead the
givers became stingy: most came to give only when they had most of a carcass to spare.

| Criterion (ecologies that met it, of 24) | Level 2 (start with givers) | Level 1 (start with limit 0) |
| --- | --- | --- |
| 1. Giving lasts in at least 16 of 20 runs | **0** | **0** |
| 2. At least 5% more foragers | 19 | 17 |
| 6. Control: giving is lost with shuffled memory | 17 | 17 |
| 3, 4, 5. Trials with single newcomers (cheaters selected out, giver spreads, dilemma) | not run | not run |
| All six | 0 | 0 |
| **Robust (5 needed)** | **0: NOT PASSED** | **0: NOT PASSED** |

- All 3,360 runs lasted to the end. An independent recount from the raw runs gave the same counts.
- The closest: giving held by the registered bar in 2 of 20 runs (one ecology, start with givers) and 1 of 20 (one ecology, from rare). No run in which traits could evolve kept cheaters at 25% or less.
- Criteria 3 to 5 were registered to run only where a level could still pass. So **whether cheating still paid at the level reached (the dilemma) was not measured.**

### What evolved (description after the verdict, `explore.py`)

Means over 20 runs, second half. *Giving*: share of chances to give that were taken, relative to a population where everybody is of the *start* type. *More foragers*: compared with a population where everybody has limit 0 (no gifts). *Keep*: tenths
of a carcass kept before giving (start 1; mutation alone gives 5). *Held*: runs in which giving held, started with givers / from rare. The last six columns are the memory runs that started with givers, except where stated.

| Carcass | Half-life (days) | Other deaths | Parting | Giving: memory | Giving: from rare | Giving: shuffled | More foragers | Cheaters | of which limit 0 | Keep | Held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | 1 | 0% | 1% | 0.35 | 0.37 | 0.06 | +8% | 81% | 16% | 7.6 | 0 / 0 |
| 10 | 1 | 0% | 5% | 0.22 | 0.21 | 0.05 | +5% | 89% | 39% | 7.7 | 0 / 0 |
| 10 | 1 | 1% | 1% | 0.31 | 0.32 | 0.08 | +7% | 84% | 20% | 7.7 | 0 / 0 |
| 10 | 1 | 1% | 5% | 0.25 | 0.24 | 0.05 | +6% | 86% | 32% | 7.5 | 0 / 0 |
| 10 | 2 | 0% | 1% | 0.15 | 0.15 | 0.05 | +3% | 96% | 45% | 8.2 | 0 / 0 |
| 10 | 2 | 0% | 5% | 0.11 | 0.10 | 0.05 | +2% | 96% | 66% | 7.0 | 0 / 0 |
| 10 | 2 | 1% | 1% | 0.17 | 0.17 | 0.07 | +3% | 96% | 42% | 8.1 | 0 / 0 |
| 10 | 2 | 1% | 5% | 0.11 | 0.11 | 0.05 | +2% | 96% | 66% | 6.7 | 0 / 0 |
| 20 | 1 | 0% | 1% | 0.37 | 0.40 | 0.15 | +11% | 84% | 7% | 8.0 | 0 / 0 |
| 20 | 1 | 0% | 5% | 0.27 | 0.27 | 0.11 | +8% | 90% | 13% | 8.4 | 0 / 0 |
| 20 | 1 | 1% | 1% | 0.41 | 0.39 | 0.18 | +12% | 81% | 6% | 7.7 | 0 / 0 |
| 20 | 1 | 1% | 5% | 0.31 | 0.31 | 0.13 | +9% | 87% | 12% | 8.1 | 0 / 0 |
| 20 | 2 | 0% | 1% | 0.23 | 0.23 | 0.13 | +5% | 94% | 22% | 8.6 | 0 / 0 |
| 20 | 2 | 0% | 5% | 0.17 | 0.17 | 0.10 | +4% | 94% | 43% | 7.8 | 0 / 0 |
| 20 | 2 | 1% | 1% | 0.24 | 0.25 | 0.14 | +6% | 95% | 20% | 8.7 | 0 / 0 |
| 20 | 2 | 1% | 5% | 0.20 | 0.19 | 0.11 | +5% | 94% | 36% | 7.9 | 0 / 0 |
| 40 | 1 | 0% | 1% | 0.59 | 0.59 | 0.32 | +17% | 69% | 3% | 6.7 | 2 / 0 |
| 40 | 1 | 0% | 5% | 0.44 | 0.43 | 0.25 | +13% | 84% | 7% | 7.8 | 0 / 0 |
| 40 | 1 | 1% | 1% | 0.58 | 0.58 | 0.34 | +16% | 73% | 4% | 6.9 | 0 / 1 |
| 40 | 1 | 1% | 5% | 0.47 | 0.48 | 0.28 | +14% | 80% | 6% | 7.5 | 0 / 0 |
| 40 | 2 | 0% | 1% | 0.39 | 0.40 | 0.26 | +9% | 89% | 11% | 8.3 | 0 / 0 |
| 40 | 2 | 0% | 5% | 0.31 | 0.31 | 0.20 | +8% | 92% | 21% | 8.1 | 0 / 0 |
| 40 | 2 | 1% | 1% | 0.43 | 0.44 | 0.28 | +10% | 88% | 12% | 8.0 | 0 / 0 |
| 40 | 2 | 1% | 5% | 0.35 | 0.34 | 0.24 | +9% | 89% | 21% | 7.8 | 0 / 0 |

- **Stinginess, not refusal.** In the 8 ecologies with the best prospects (half-life 1, carcass 20 or 40) only 3 to 13% had limit 0, about what mutation alone would give (10%). But *keep* rose from 1 to 6.7 to 8.4
  tenths of a carcass, above the 5 of mutation alone. It happened early: in those ecologies *keep* averaged 2.6 in the first 10,000 days and 7.2 in the fourth.
- **Strictness was hardly held.** The limit of those who had one rose from 2 to 3.5 to 4.2 in those ecologies (mutation alone: 4.0), and forgetting went to 0.20 to 0.23 a day (mutation alone: 0.24). That is what drift without clear selection
  would look like. The theory screen agrees: from a limit of 3 upward strictness hardly mattered, and at a limit of 4 half-hearted givers had 0.99 to 1.07 times the births of the residents, against 0.95 to 1.00 at a limit of 2.
- **One plausible reading, not tested:** the rule counts gifts, not refusals. A partner who gives seldom is noticed only once it is several gifts behind, and with 2 to 4 gifts per life (generous givers, `data/pilot.json`) that is late or never.
- **Memory went with more giving in all 24 ecologies** (by 0.06 to 0.29 of the start type's giving), and runs from rare ended where the runs with givers did (within 0.03). So some giving spread from rare and persisted (among foragers who pay back, see the correction), at
  10 to 59% of the start type's level, next to a majority of cheaters (limit 0, or keeping at least six tenths). That is below the registered bar for level 1 and is not counted as progress towards it.
- **The control missed its bar in 7 ecologies,** all with carcasses of 40, where shuffled populations kept up to 0.35 of the start type's giving. Consistent with giving being nearly free there right after a catch.
- **Mutation (reported arms, 10 runs each):** with 5% giving was higher than with 0.5% in 22 of 24 ecologies. One possible reason is that a steady supply of cheaters (as just defined) favours strict givers; more frequent
  mutation also pulls *keep* back towards 5 by itself. These runs cannot tell the two apart. No ecology met the giving criterion with either rate.
- Parent and child or siblings made up 0.5 to 0.9% of new pairs.

### Prediction and outcome

| | Predicted | Outcome |
| --- | --- | --- |
| Level 2 | ~15% (~20% when proposed) | no |
| Level 1 | ~35% | no; too optimistic. It leaned on the theory screen, where rare givers did well, but those givers were of one fixed, generous type, and the "never-givers" around them paid back (see the correction) |
| Likeliest way to fail: limits drift up, then never-givers return | the likeliest | half right: limits rose to about what mutation alone gives, but half-hearted givers replaced the generous ones, and limit 0 stayed rare in the better settings |

### What it shows, and what not

In this model gifts of rotting meat bring in more food, and memory of the partner went with more giving, but it did not protect generous giving against stingier givers. The theory screen had looked at one step of
stinginess (births 0.99 to 1.01 of the residents' at limits 1 to 3 in the 8 best ecologies) and at a jump of five steps, and did not follow further steps. Whether small steps or large jumps
(half of the mutations go to any level) brought *keep* up was not measured (wording corrected 2026-12-17). The screen does not show that no rule could protect such giving: a rule
that reacts to a refusal seen, or the choice to leave a stingy partner, was not tested. All limits named in [PREREG.md](PREREG.md) hold (no space, no hiding of food, a fixed supply of carcasses, settings far from PredPreyGrass).

**Decision (as registered):** the line is closed, no retuning of grid, rules or bars. Reopening, also with another response rule, needs the user.

**Raw output:** `data/screen/verdict.json`, `data/screen/runs.jsonl.gz` (all runs without their final populations). The full file of 60 MB is not in git; the seeds reproduce it.

## 2. The corrected screen, and entry check 6 put to the test (2026-12-17): NOT PASSED, level 1 and level 2; the check did not hold up

**Why this round:** the first screen had no true never-givers (correction above), and the sentence added to entry check 6 after it had never been tested. Registered in [PREREG2.md](PREREG2.md) at `d88f1bb` and run at
that commit on 2026-12-17, 07:20 to 08:27 (unit `rotting-meat-corrected`, 28 processes): the check 1,980 seconds, the screen 1,723, the single newcomers 269. No partial results were looked at.
**This verdict replaces the one of section 1.**

**In short:** with true never-givers giving wears down further than before, to 2 to 53% of the generous start, and never-givers come back. Following small steps in the traits did not foresee it: that check said
*go on* for level 2, in 18 of 24 settings, and giving lasted in none.

### The screen

| Criterion (ecologies that met it, of 24) | Level 2 (start with givers) | Level 1 (start with never-givers) |
| --- | --- | --- |
| 1. Giving lasts in at least 16 of 20 runs | **0** | **0** |
| 2. At least 5% more foragers | 8 | 7 |
| 6. Control: giving is lost with shuffled memory | 22 | 23 |
| 3, 4, 5. Trials with single newcomers | not needed for the verdict; for level 2 run afterwards, below | not run |
| All six | 0 | 0 |
| **Robust (5 needed)** | **0: NOT PASSED** | **0: NOT PASSED** |

- All 3,360 runs lasted to the end. Giving held by the registered bar in none of the 480 runs from givers and none of the 480 from rare; no run in which traits could evolve kept cheaters at 25% or less.
- An independent recount from the raw runs gave the same result for every criterion in every ecology, and none hangs on the rounding to four decimals.

Means over 20 runs, second half; *giving* relative to a population of the *start* type, *more foragers* compared with never-givers. The last five columns are the memory runs that started with givers. *End of path*: giving where the check ended, in its two independent sets.

| Carcass | Half-life (days) | Other deaths | Parting | Giving: end of path | Giving: memory | Giving: from rare | Giving: shuffled | More foragers | Cheaters | of which never-givers | Keep |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | 1 | 0% | 1% | 0.84, 0.93 | 0.12 | 0.14 | 0.02 | +3% | 89% | 78% | 5.1 |
| 10 | 1 | 0% | 5% | 0.70, 0.70 | 0.02 | 0.02 | 0.02 | +1% | 99% | 94% | 5.0 |
| 10 | 1 | 1% | 1% | 0.84, 0.81 | 0.10 | 0.08 | 0.03 | +2% | 92% | 80% | 5.3 |
| 10 | 1 | 1% | 5% | 0.75, 0.75 | 0.03 | 0.03 | 0.03 | +1% | 98% | 91% | 4.9 |
| 10 | 2 | 0% | 1% | 0.00, 0.00 | 0.02 | 0.02 | 0.02 | +0% | 99% | 94% | 5.2 |
| 10 | 2 | 0% | 5% | 0.00, 0.00 | 0.02 | 0.02 | 0.02 | +0% | 99% | 95% | 5.2 |
| 10 | 2 | 1% | 1% | 0.00, 0.00 | 0.02 | 0.03 | 0.03 | +0% | 99% | 94% | 5.0 |
| 10 | 2 | 1% | 5% | 0.00, 0.00 | 0.02 | 0.02 | 0.02 | +0% | 99% | 93% | 5.0 |
| 20 | 1 | 0% | 1% | 1.16, 1.15 | 0.33 | 0.34 | 0.07 | +9% | 79% | 33% | 6.5 |
| 20 | 1 | 0% | 5% | 1.00, 0.99 | 0.13 | 0.12 | 0.05 | +4% | 91% | 67% | 6.0 |
| 20 | 1 | 1% | 1% | 1.16, 1.15 | 0.29 | 0.29 | 0.07 | +8% | 82% | 43% | 6.2 |
| 20 | 1 | 1% | 5% | 0.99, 0.99 | 0.14 | 0.13 | 0.07 | +4% | 91% | 65% | 6.0 |
| 20 | 2 | 0% | 1% | 0.75, 0.75 | 0.06 | 0.06 | 0.05 | +1% | 97% | 80% | 5.8 |
| 20 | 2 | 0% | 5% | 0.00, 0.00 | 0.05 | 0.04 | 0.04 | +1% | 98% | 85% | 5.4 |
| 20 | 2 | 1% | 1% | 0.75, 0.75 | 0.07 | 0.07 | 0.06 | +2% | 97% | 78% | 5.6 |
| 20 | 2 | 1% | 5% | 0.00, 0.00 | 0.06 | 0.06 | 0.06 | +2% | 97% | 80% | 5.6 |
| 40 | 1 | 0% | 1% | 1.15, 1.15 | 0.53 | 0.52 | 0.25 | +15% | 70% | 14% | 6.5 |
| 40 | 1 | 0% | 5% | 1.00, 1.00 | 0.31 | 0.31 | 0.16 | +9% | 83% | 34% | 6.8 |
| 40 | 1 | 1% | 1% | 1.15, 1.15 | 0.48 | 0.49 | 0.24 | +14% | 74% | 19% | 6.5 |
| 40 | 1 | 1% | 5% | 1.00, 1.00 | 0.31 | 0.34 | 0.22 | +9% | 84% | 36% | 6.6 |
| 40 | 2 | 0% | 1% | 0.89, 0.89 | 0.23 | 0.22 | 0.14 | +5% | 90% | 49% | 6.6 |
| 40 | 2 | 0% | 5% | 0.55, 0.55 | 0.17 | 0.16 | 0.12 | +4% | 94% | 58% | 6.5 |
| 40 | 2 | 1% | 1% | 0.89, 0.89 | 0.26 | 0.26 | 0.18 | +6% | 90% | 47% | 6.4 |
| 40 | 2 | 1% | 5% | 0.56, 0.56 | 0.18 | 0.17 | 0.17 | +5% | 94% | 56% | 6.6 |

- **Never-givers came back.** In the 8 ecologies with the best prospects (half-life 1, carcass 20 or 40) 14 to 67% never gave, in the other 16 47 to 95% (in section 1, with repayers in their place: 3 to 13% in those 8).
  Givers were stingy as well: of the foragers with a limit above 0, 52 to 87% kept at least six tenths of a carcass (mutation alone: 45%).
- **Strictness:** the limit averaged 1.0 to 3.6 in the 8 best ecologies and 0.1 to 1.9 in the others (never-givers count as 0, always-givers left out; mutation alone: 4.0), forgetting 0.20 to 0.24 a day (mutation alone: 0.24). Always-givers made up 0.4 to
  7.5% (mutation alone: 10%). Parent and child or siblings made up 0.5 to 0.9% of new pairs.
- **Some giving persisted from rare in the better settings,** up to 52% of the start type's, next to a majority of cheaters. Runs from rare ended where the runs from givers did (within 0.03). That is below the registered bar
  and is not counted as progress towards level 1.
- **Memory went with more giving than shuffled memory in 22 of 24 ecologies,** by up to 0.28 of the start type's giving; in the other two (carcass 10, half-life 2) almost nobody gave in either.
- **Mutation (reported arms, 10 runs each):** giving was higher with 5% than with 0.5% in all 24 ecologies. No ecology met the giving criterion with either.

### Single cheaters in the populations that evolved (described, no bar)

| Ecologies, of 24 | |
| --- | --- |
| Criterion 3: never-giver selected out | 0 |
| Criterion 4: half-hearted giver selected out | 0 |
| Criterion 5: both gain without memory (the dilemma) | 6 |

- **With memory** a single never-giver took over more often than a neutral newcomer in 19 ecologies and less often in none (in the 8 best ecologies 1.3 to 2.4 times as often). So at the level of giving that was reached, memory did not keep never-givers out.
- **Without memory** it did so in 20, and in the 8 best ecologies 2.1 to 5.8 times as often. Memory thus went with a smaller advantage of never-givers there, not with a disadvantage.
- **The dilemma as registered** (both kinds of cheater gain in both measures) was found in 6 ecologies, all with parting at 1% a day: carcass 20 or 40 with half-life 1, and carcass 40 with half-life 2. Elsewhere the half-hearted giver mostly missed
  it. Most residents there were cheaters already, so a further cheater differs little from them.
- All trials were decided.

### Entry check 6

| | Said before the screen | Giving lasted in (of 24) | The check was |
| --- | --- | --- | --- |
| Level 2 | *go on*: cooperation left in 18 and 18 ecologies | 0 | **wrong** |
| Level 1 | *stop*: 0 and 0 | 0 | right |

**The rule does not hold up** (it had to be right at both levels). Level 1 was close to known beforehand (PREREG2.md). Per ecology it was right for level 2 in 6 of 24: those where the path led to never-givers. Changing one trait at a time did
no better: cooperation left in 19 (keep), 18 (limit) and 24 (forget) ecologies.

**What it leaves out.** Three things, of which these runs cannot say which mattered:

1. **Steps that hardly matter.** The path stops where no step pays more than chance. But 34 of the 48 steps away from its end types in the 8 best ecologies (65 of 114 in the others) were within that threshold either way, so traits can wander there. In
   those 8, *keep* and the limit rose first and never-givers followed: with 0.5% mutation *keep* averaged 1.3, 2.1 and 3.3 tenths in the first three stretches of 10,000 days, and never-givers 0, 3 and 8%. At residents with a limit of 4 never-givers did
   about as well as the residents there (0.95 to 1.08, fixed types, `data/limit0_check.txt`), against 0.86 to 0.96 at the limit of 2 where the path starts.
2. **Jumps.** Half of the mutations go to any level. In the other 16 ecologies a true never-giver among residents with limit 2 had 0.96 to 1.28 times their births; the path only tried limit 1 from there.
3. **Mixed populations.** The check gives everybody one type. At the end of the runs the commonest type made up 36 to 50% (means per ecology; 62 to 87% with 0.5% mutation, where giving did not last either).

It was also no cheaper: as run here, with the paths walked twice, it took longer than the screen itself.

**Proposed instead** (adopted by the user the same day): drop the sentence on small steps, and let the traits evolve in a few settings, with the screen's own mutation, before registering the full screen. In this model that would have shown the loss within minutes. That is hindsight, not a
test: whether such a pilot lets a design pass in which cooperation does last is not known.

### Prediction and outcome

| | Predicted | Outcome |
| --- | --- | --- |
| Level 2 passes | ~7% | no |
| Level 1 passes | ~2% | no |
| The rule says stop for level 2 / level 1 | ~60% / ~97% | **go on** / stop |
| The rule is right at both levels | ~60% | no |
| Cheating pays without memory (criterion 5) in at least 12 of 24 ecologies | ~50% | no, 6 |
| True never-givers are selected out with memory in at least 6 of the 8 best ecologies | ~60% | no, 0. Too optimistic: it leaned on fixed types with a limit of 2, and the populations did not stay there |
| Most likely course: givers stingy again; the control loses giving in more ecologies | | both happened (control: 22 and 23 ecologies against 17 and 17). Not foreseen: never-givers came back as well |

### What it shows, and what not

In this model counting gifts with a partner goes with more giving, but was not shown to protect it: giving lasted in no setting, and at the level that was reached neither the cheater that never gives nor the one that gives seldom was selected out. With true never-givers the outcome is thus the same as in the first screen: not passed.
Not shown: that no rule could protect such giving (a reaction to a refusal seen, or leaving a stingy partner, was not tested), and whether small steps or large jumps wore it down. All limits named in [PREREG.md](PREREG.md) hold.

**Decision (as registered):** hard stop. The line is closed; anything further needs the user.

**Raw output:** `data/rule/`, `data/screen_corrected/` (`runs.jsonl.gz`: all runs without their final populations; the full file is not in git, the seeds reproduce it), `data/newcomers/`, `data/corrected_run.log`. Figures of this section: `explore_corrected.py`, output in
`data/corrected_explore.txt`, and `explore.py --data`.

## 3. A short evolving trial with longer lives (2026-12-17): STOP by the registered criteria, though giving held up far better

**Why this round:** a life in the screens held only 2 to 4 gifts, the weak point named before the first one and never tested. Registered in [PREREG3.md](PREREG3.md) at `0b373ab` and run at that commit on 2026-12-17, 10:36 to 10:52 (931 seconds, 28 processes,
unit `rotting-meat-long-lives`). No partial results were looked at. Body stores four times as large; everything per day as before; 8 ecologies, 10 runs per arm.

**In short:** with longer lives and partnerships of about two months, giving averaged about as much as among generous givers (0.94 to 1.05 of the *start* type), with shuffled memory next to nothing (0.01 to 0.06). But it came and went, and about a third of the foragers
were cheaters, against the 25% allowed. Giving lasted by the registered bar in none of the 8 ecologies.

| Criterion (ecologies that met it, of 8) | |
| --- | --- |
| 1. Giving lasts in at least 6 of 10 memory runs | **0** |
| 2. At least 5% more foragers | 8 |
| 3. Control: giving is lost with shuffled memory in at least 6 of 10 runs | 8 (in all 80 runs) |
| All three (4 needed) | **0: STOP** |

All 320 runs lasted to the end; an independent recount gave the same counts. Means over 10 runs, second half; giving relative to the *start* type; *screen*: the same ecology in section 2 (normal lives, other deaths ten times as frequent).

| Carcass | Other deaths | Parting | Giving: memory (screen) | Giving: shuffled (screen) | More foragers | Cheaters (screen) | of which never-givers | Stingy among givers | Gifts per life | Runs: giving bar / few cheaters / both |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | 0% | 1% | 1.05 (0.33) | 0.01 (0.07) | +27% | 32% (79%) | 5% | 28% | 44 | 5 / 4 / 2 |
| 20 | 0.1% | 1% | 1.01 (0.29) | 0.02 (0.07) | +26% | 35% (82%) | 7% | 30% | 35 | 5 / 2 / 2 |
| 40 | 0% | 1% | 0.94 (0.53) | 0.05 (0.25) | +25% | 37% (70%) | 4% | 35% | 30 | 5 / 2 / 2 |
| 40 | 0.1% | 1% | 0.94 (0.48) | 0.06 (0.24) | +24% | 35% (74%) | 6% | 31% | 26 | 4 / 1 / 0 |
| 20 | 0% | 5% | 0.29 (0.13) | 0.01 (0.05) | +8% | 80% (91%) | 58% | 51% | 13 | 0 / 0 / 0 |
| 20 | 0.1% | 5% | 0.34 (0.14) | 0.02 (0.07) | +9% | 73% (91%) | 52% | 45% | 13 | 0 / 0 / 0 |
| 40 | 0% | 5% | 0.53 (0.31) | 0.04 (0.16) | +15% | 62% (83%) | 23% | 51% | 18 | 0 / 0 / 0 |
| 40 | 0.1% | 5% | 0.54 (0.31) | 0.05 (0.22) | +15% | 62% (84%) | 22% | 51% | 16 | 0 / 0 / 0 |

- **Parting made the difference within the trial.** Among generous givers a life holds about as many gifts at both values (25 to 38 at 1% a day, 28 to 43 at 5%), but a partnership lasts 58 to 66 days at 1% and 18 at 5% (measured with fixed types, `data/long_lives_pilot.txt`). Only parting differs between these
  ecologies, so how long partners stay together matters here, not only the number of gifts in a life. The screens showed the same order.
- **Giving came and went.** In the four ecologies with parting at 1% it was above the bar in 90% of the judged stretches. Each of the 40 runs fell below it in at least one, and 33 of 40 were above it in the last.
- **How near was it?** In those four the giving bar was held in 4 or 5 of 10 runs, close to the 6 needed. The bar on cheaters was not close: 1 to 4 of 10, and both together 6 of 40 runs where 24 were needed. Bad luck is an unlikely explanation.
- **Both kinds of cheater stayed.** At 1% mostly stingy givers, with 4 to 7% never-givers. Mutation alone would make 51% of foragers cheaters (10% never-givers).
- **Givers were not strict.** The limit rose from 2 to 4.7 to 5.0 in those four; forgetting was 0.12 to 0.20 a day (mutation alone: 0.24); always-givers 4 to 9%. Close kin: 0.6 to 0.9% of new pairs in all arms.
- **Not reported, though registered:** gifts per life of the evolved populations in the corrected screen, because that screen did not save them. With fixed generous types it was 2.5 to 3.6, against 25 to 43 here.

### Prediction and outcome

| | Predicted | Outcome |
| --- | --- | --- |
| GO ON | ~17% | no |
| Giving lasts (criterion 1) in at least one ecology | ~35% | no |
| Giving with memory is higher than in the corrected screen in at least 6 of the 8 | ~75% | yes, in 8 |
| The control loses giving in at least 6 of the 8 | ~70% | yes, in 8 |
| If GO ON: a full screen reaches level 2 in this model | ~40% | not tested |
| Most likely course: more giving and fewer never-givers, but stingy givers stay the majority | | more giving and fewer never-givers in all 8; stingy givers were not the majority with parting at 1% (28 to 35% of givers), about half at 5% |

### What it shows, and what not

- In this model, memory of the partner went with much more giving when lives and partnerships were long, and giving that had run down often came back (in number of gifts; cheaters were not driven out). That corrects the impression left by sections 1 and 2 that counting gifts hardly helps: there lives were short.
- **It is not level 2** (once giving is common, rare cheaters are selected out): cheaters stayed at about a third or more. Single cheaters were not tried, and neither was giving that starts rare (level 1).
- **Why** longer lives helped is not separated: more gifts per life, longer partnerships, and larger stores that average out luck came together. With shuffled memory giving was lost more completely than in the screens; which of these changes did that is not separated either.
- Lives of about 300 days with partnerships of about 60 are assumptions, and all limits named in [PREREG.md](PREREG.md) hold.

**Decision (as registered):** STOP. The line closes, with no retuning of bars or settings after seeing this, and protection by counting gifts between partners is not proposed again. Overruling that is the user's choice alone. The user confirmed the closing the same day.

**Raw output:** `data/long_lives/` (`runs.json` rounded to 5 decimals after judging, `verdict.json`), `data/long_lives_run.log`, `data/long_lives_pilot.txt`. Description: `long_lives.py describe`, made after the verdict, output in `data/long_lives_describe.txt`.
