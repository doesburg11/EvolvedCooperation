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

How a corrected screen would end is not known. Givers becoming stingy, the main change seen, concerns another trait, so it may well happen there too; that is a guess. `world.py` is unchanged, so that the runs can be reproduced. A corrected run needs
the user: the line is at its hard stop. Below, *limit 0* is the type that pays back but never gives first, and *cheaters* are those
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
