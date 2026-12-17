# Sharing meat that rots, with giving and strictness both evolving: pre-registration

**Status: registered 2026-12-17, run the same day: NOT PASSED ([RESULTS.md](RESULTS.md)).** **Fault found afterwards:** limit 0 was run as "never gives first, but pays back", not as "never gives"; see the correction in RESULTS.md. The text below is unchanged since registration (`3739da6`). Seen before registering: a pilot and a theory screen with fixed types (below), unit tests,
and the running time of one evolving run whose outcome was not looked at. Approved by the user on 2026-12-17, this one screen only.

**Revised before the run** after a Codex review: cheaters must also decline while rare (a cheater that settles as a minority is not selected out), the half-hearted giver must also gain
when memory is shuffled, and an ecology whose references fail cannot pass.

## Goal, how, chance, where

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 2 (once giving is common, rare cheaters are selected out) and level 1 (giving that starts rare
  spreads and persists while cheaters keep arising), both with a dilemma. They are judged separately.
- **Why:** earlier gift lines in PredPreyGrass failed mostly because a unit of energy was worth about as much to the giver as to the receiver. A calculation
  (`PredPreyGrass/research_notes/forager_nonlinear_food_value`, section 9) found a way out: if a forager can eat only so much in a day and the meat it
  carries rots, part of a gift would have rotted anyway. Nothing evolved there, and nobody could cheat.
- **How:** a population in which carcasses feed the foragers, partners stay together for a while, and three traits mutate: how much to keep, how far a
  partner may fall behind, and how fast that is forgotten. Control: the same, with everybody looking at the debt of a random other pair.
- **Chance (estimate record):** level 2 ~15% (the user was told ~20%; lowered after the theory screen), level 1 ~35%. If either passes, the same level in
  PredPreyGrass ~12%. The likeliest failure: limits drift up to 3 or more, where strictness hardly matters, and never-givers return.
- **Where:** new module `EvolvedCooperation/ecological_models/rotting_meat_exchange`. The form of the screen (memory, shuffled memory, from rare)
  follows `EvolvedCooperation/ecological_models/joint_harvest_reciprocity`; the world is new, with the energy rules of the calculation.

## World

One unit of energy is one day of upkeep. Each day, in this order:

1. **Pairs:** whoever has no partner is paired with a random other one. With an odd number one waits.
2. **Catch:** each forager catches a carcass with chance (carcasses per day) / (number of foragers), so more foragers means less for each. It carries at
   most two carcasses and one gift.
3. **Gift:** a *chance to give* is a partner with empty hands, while the forager carries enough to eat today and to spare a gift. A gift is 2 units. It fails with
   chance 0.05 (nothing moves, nobody counts it). With chance 0.05 the receiver forgets a gift it did get.
4. **Eat** at most 2, **pay** 1; what is still carried **rots.** Death at 0. Birth at 12: the parent pays 5, the child starts with 5 and empty hands. The body holds at most 24.
5. **Other deaths.**
6. **Separation:** a pair parts with a fixed chance per day. The death of one also ends it.

**Inherited traits (880 types):**

| Trait | Levels | Meaning |
| --- | --- | --- |
| keep | 0 to 10 | tenths of a carcass it keeps, beyond today's meal, before it gives |
| limit | 0 to 8, none | it gives only while the partner is behind by fewer gifts than this; 0 never gives, "none" always |
| forget | 0, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1 | daily chance to strike one gift off the partner's debt |

Each forager counts for itself: gifts given minus gifts received, with this partner. The count starts at 0 with a new partner. It needs no
judgement of whether the partner could have given.

**Mutation:** 2% of newborns have one trait changed, half of the time by one level (a step beyond the last level changes nothing), otherwise to any other level.

**24 ecologies.** The number of carcasses per day is set so that 200 foragers who never give can live on them.

| Parameter | Values |
| --- | --- |
| carcass | 10, 20, 40 |
| half-life of carried meat | 1, 2 days |
| other deaths, per day | 0, 1% |
| separation, per day | 1%, 5% |

**Types with a name:** *start* (keep 1, limit 2, forget 0.02); *never-giver* (limit 0); *half-hearted giver* (keeps 5 levels more). A **cheater** is anybody who never gives or
keeps at least six tenths of a carcass. Mutation alone would make 51% of foragers cheaters.

## Runs (1,000,000 days each, about 25,000 to 50,000 lifetimes; 20 seeds per arm and ecology)

1. **memory:** all start as *start*.
2. **shuffled memory (mechanism-off control):** the same, but a forager looks at the count of a random member of another pair instead of its own.
3. **from rare:** memory, all start as never-givers. Giving comes in by mutation only.
4. **from rare, shuffled.**
5. **References:** everybody *start*, or everybody never-giver, without mutation.

**Single newcomers:** into each of 20 populations, 1,000 times, one random forager becomes the newcomer, keeping its body, food, partner and count. No mutation.
A neutral newcomer (only marked) starts in the same rows. Two measures:

- **while rare:** the mean share of foragers descended from it after 200 days (5 to 10 lifetimes);
- **takeover:** everybody ends up descended from it. A trial open after 100,000 more days counts against the conclusion.

## Criteria, per ecology

The second half of each run is judged, in 50 stretches of 10,000 days. *Giving* is the share of chances to give that are taken. Comparisons of newcomers use a
95% interval of the difference, resampling the 20 populations. *Selected out* means below the neutral newcomer in both measures, *gains* means above it in both. If any reference population
dies out, the ecology counts as not meeting either level.

**Level 2, all six:**

1. **Giving lasts** in at least 16 of 20 memory runs: at least half of the giving of the *start* reference in at least 45 of 50 stretches and in the last one, and
   cheaters at most 25% on average.
2. **More foragers** live on the same carcasses: at least 5% more than never-givers.
3. A **never-giver** among the foragers that evolved (the end of each memory run) is selected out.
4. So is a **half-hearted giver** (a random resident that keeps 5 levels more, at most 10).
5. **Dilemma:** in those same populations with memory shuffled, both gain.
6. **Control:** in at least 16 of 20 shuffled runs giving is lost: on average at most a quarter of the giving of the *start* reference.

**Level 1, all six:**

1. **Giving lasts** in at least 16 of 20 runs from rare, as above but without the bar on cheaters: level 1 asks that giving spreads and persists, not that cheaters vanish.
2. **More foragers,** as above, in the runs from rare.
3. A single *start* giver among never-givers takes over more often than a neutral newcomer.
4. And more often than a never-giver among *start* givers.
5. **Dilemma:** a never-giver gains in the populations that evolved from rare, with memory shuffled.
6. **Control:** giving is lost in at least 16 of 20 runs from rare with shuffled memory.

**Robust:** an ecology that meets all six, and so does at least half of its neighbours (one value changed by one step; each has 4 or 5).

**PASSED (per level): at least 5 of the 24 ecologies are robust.** Otherwise NOT PASSED.

**Decisions.** If a level passes, I propose the next step towards PredPreyGrass, which needs the user. If neither does, this line is closed: no retuning of grid,
rules or bars. **Hard stop** after this one screen either way.

## The eight entry checks (PredPreyGrass/CLAUDE.md section 3)

| Check | State before the run |
| --- | --- |
| 1. Cheating pays at the level really reached | **Likely.** With shuffled memory never-givers have 1.04 to 1.37 times the births of the residents. At the evolved level: criterion 5 |
| 2. Benefit clearly above the cost, rare and common | **Met in the calculation** for these carcasses and half-lives (a gift worth 3 to 14 times its cost, when keeping 2); not measured at the evolved levels |
| 3. Cooperation brings in more food | **Met with fixed types:** the same carcasses feed 13 to 43% more foragers, because less rots |
| 4. Protection acts many times per life | **Weak point:** only 2 to 4 gifts per life among *start* givers |
| 5. Strict givers do at least as well as lenient ones, with errors | **Partly.** In the 8 ecologies with the best prospects one step more lenient gives 2 to 7% more births at limit 1, about the same from limit 2 on (within about 1%) |
| 6. Everything evolves, with half-hearted cheaters | **Met by design** |
| 7. Protection can recover | **Met by design:** a returned gift, forgetting and a new partner all lower the debt |
| 8. Control loses giving, also with newborns near their parent; tests finish | **Partly.** Neutral trials finish. There is no space here and pairs are random, so "near the parent" is not tested; it must be in any next step |

## Pilot and theory screen (disclosed; fixed types, nothing evolves)

- **Agreement:** with a new partner every day the population matches the exact calculation in all 8 cases tried (numbers, length of life and food eaten, to within 1%; `tests/test_world.py`).
- **Pilot** (`pilot.py`): all 1,536 populations lasted. 192,000 neutral trials (24 ecologies × 4 populations × 2,000): all
  decided, the longest after 51,685 days; 765 took over, 785 expected. Between 0.2 and 0.9% of new pairs were parent and child or siblings.
- **A change because of a first pilot:** "keep" was in fixed units, so that keeping 10 more hardly mattered with carcasses of 40. It is now in tenths of a carcass. The *start* limit went from 3
  to 2 before the theory screen, because there are only a few gifts per life. That first pilot's output was not kept.
- **Theory screen** (`scope.py`): births in a lifetime of rare newcomers (1% of newborns each), residents = 1, by the limit of the residents:

| Newcomer, ecologies | limit 1 | limit 2 | limit 3 | limit 4 |
| --- | --- | --- | --- | --- |
| never-giver; half-life 1, carcass 20 or 40 (8) | 0.88-0.94 | 0.92-0.99 | 0.95-1.03 | 0.99-1.08 |
| never-giver; half-life 1, carcass 10 (4) | 0.93-1.00 | 1.01-1.09 | 1.08-1.16 | 1.10-1.21 |
| never-giver; half-life 2 (12) | 0.97-1.09 | 0.98-1.23 | 1.01-1.32 | 1.06-1.37 |
| never-giver, memory shuffled (all 24) | 1.04-1.26 | 1.04-1.32 | 1.04-1.36 | 1.04-1.37 |
| one step more lenient; half-life 1, carcass 20 or 40 (8) | 1.02-1.07 | 1.00-1.01 | 0.99-1.00 | 0.99-1.00 |

  Givers (3% of newborns, limits 1 to 3) among never-givers had 1.01 to 1.66; with shuffled memory 0.63 to 0.95. So givers and never-givers may each do well when rare and settle side by side. That
  would be level 1 at most, not level 2.
- **What this means:** only about 8 of the 24 ecologies have good prospects. The grid was fixed before the theory screen and was not changed after it, so a pass needs most of those 8.

## Reported, not judged

Per ecology: which criterion is missed; keep, limit and forget over time; never-givers and always-givers; how much giving and how many foragers; open trials. Memory runs with
mutation at 0.5% and 5% (10 seeds each). How a newcomer that always gives does in the evolved populations (it could let cheaters back in), and the share of
pairs that are close kin.

## What it cannot show

No space, no choice of partner, and kin meet only by chance: nobody can leave a partner, so a cheater cannot collect a gift and move on, except through random separation. Hunger and
empty hands are seen truly; nobody hides food or takes it. The number of carcasses does not depend on how many are hunted. Meeting costs nothing. Eating at most twice the daily
upkeep and a half-life of one or two "days" (about 100 PredPreyGrass steps each) are assumptions, far from PredPreyGrass today. Populations are small (200 to 300), and a run that lasts shows cheaters
staying rare for tens of thousands of lifetimes, not an ESS.

## Run

```
./.conda/bin/python -m ecological_models.rotting_meat_exchange.screen --out ecological_models/rotting_meat_exchange/data/screen
```

One batch, no interim look, about 1 hour on 28 cores, through `systemd-run` with `RuntimeMaxSec=21600`: killed after 6 hours, then no verdict. Newcomers are tried only in ecologies that still can meet
that level after the runs. Seeds from 1,000,000; the pilot and the theory screen used 980000 to 990003.
