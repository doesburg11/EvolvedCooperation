# Can cooperation arise from nothing and then be kept by copying the majority? Pre-registration

**Status: REGISTERED 2027-01-01, before the registered run.** The user made an exception to the stop on new cooperation lines for this
one test ("yes, make an exception and write the pre-registration for conformity after cooperation", 2027-01-01). One attempt, hard stop
after it. The run waits for the user's go-ahead.

**Duration and chance first.** About 30 minutes on 28 processes (about 13 CPU-hours, budget 60). Chance of the label **level 1**
(cooperation starting rare spreads, and lasts while cheaters keep arising): **about 70%**. That is high because pilots in the same world
were seen first (below): **this run mostly confirms, with more runs and new seeds, what the pilots showed.** Chance that it moves the project's target
(level 1 among predators in PredPreyGrass): about 2%, because PredPreyGrass has no groups that replace each other.

- **Goal:** level 1 with a dilemma, for punishment followed by majority copying.
- **How:** the earlier test ([`conformist_punishment`](../conformist_punishment/README.md)) reached level 2 (once common, the tested cheaters do
  not spread) but assumed that cooperation was there. With a fixed 30% of majority copiers, a population of cheaters stayed cheaters in
  60 of 60 runs by the old bar. Here nobody copies the majority at first. The habit can appear later, by mutation, and is inherited.
- **Where:** `EvolvedCooperation/ecological_models/conformity_after_cooperation`. It imports the world of
  `EvolvedCooperation/ecological_models/conformist_punishment` unchanged, because that has the commons, punishment, both learning rules and their inheritance.
- **Background:** `PredPreyGrass/research_notes/conformity_and_cooperation` (Guzmán et al. 2007, where conformity and punishment evolve together).

## Model

The **evolving-rule** version of `conformist_punishment`, no setting changed: 128 groups of 32 on regrowing grass; contributors C, defectors D, punishers
P; errors 0.02; punishment costs the punished 0.8 and the punisher 0.2 (times 1/n); conflict 0.015 per pair of groups, won more often by the group with more
grass, the loser replaced by a copy of the winner; mutation of the type 0.01 per individual and period. Each period a tenth die and are replaced by children of group members in
proportion to payoff; a child inherits type and learning rule, and gets a random rule (payoff or the special one) in 0.001 of births; strangers may take a place with
chance 0.01.

Two differences from the earlier runs:

- **Start:** everybody is a defector, the grass is over-grazed (0.1), nobody has the special rule.
- **Half over-grazers H arise by mutation too** (graze and are punished half as much), so four types. Cheaters are D and H together.

## Arms

| Arm | Special rule that can arise | Punishment | For |
| --- | --- | --- | --- |
| **M** | majority of the group | on | the tested mechanism |
| **RX** | a random group member | off | the mechanism switched off |
| N | none | off, equal payoffs, conflicts by a coin | neutral reference |
| R | a random group member | on | is it the majority that matters? |
| P | none | on | punishment alone |
| MX | majority | off | is punishment needed? |
| MZ | majority | on, conflicts by a coin | is group conflict needed? |
| MN | majority | off, equal payoffs, conflicts by a coin | what habit does without payoffs |
| PX | none | off | second mechanism-off control: payoff learners only |

Bold arms and N carry the verdict. Two cells repeat M with 30% and with 100% majority copiers at the start (**does the order matter?**).

## Part 1: long runs from nothing

20,000 periods, 60 runs per cell, windows of 200 periods. Reference: cheater share in N over the last 10,000 periods, valid if within 0.45-0.55.
A run **holds** if cheaters are at or below **half the reference** (about 0.25) in **every** window from period 10,000 to the end.
No demand on the punisher share: contributors may take over once cheaters are gone (seen in the pilot). It is reported.

| | Criterion |
| --- | --- |
| L1 | M holds in at least 45 of 60 runs |
| L2 | RX holds in at most 15 of 60 |

## Part 2: does a single punisher's lineage spread? ("arises")

Residents: all defectors, grass 0.1, no special rule: the start of part 1. One random individual becomes a punisher, another is a neutral marker that
keeps its type and gets only a tag. No mutation of types or rules. A trial ends when both lineages are gone or one holds everybody, or after 200,000
periods (censored). 100,000 trials per combination.

| | Arm | Criterion |
| --- | --- | --- |
| A1 | punishment on | growth after 200 periods: lower 95% bound above 1 |
| A2 | punishment on | takes over more often than the marker (one-sided exact binomial, 0.05) |
| A3 | punishment off | the reverse: upper bound of growth below 1, and fewer takeovers than the marker (at least 10 marker takeovers) |

Growth = summed size of the founder lineages over that of the markers (10,000 resamples). Without special rules M, R and P are the same world here, and so
are MX, RX and PX. Reported: a single contributor with punishment on.

**The 200-period mark was chosen after the pilot.** A single punisher does worse than a marker at first (0.5 after 10 periods, 0.8 after 50) and better
later, possibly because a group with many punishers wins conflicts (not tested). All three marks are reported.

## Part 3: do single cheaters spread once cooperation is there? ("lasts")

- **Residents:** the end state of twenty further M runs. Every cheater takes the type of a random cooperator of its group (of the population if the group has none).
  Types, learning rules and grass stay. Rules go on being inherited, without new ones. In an arm with random copying the
  majority copiers become random copiers; in PX they become payoff learners.
- **Founders:** D or H, and a neutral marker that keeps its type. **Both learn by payoff**, so that they differ in type only. So this tests cheaters who learn by
  payoff; a cheater who copies the majority almost always stops cheating the next period, where cooperators are the majority.

| | Arm | Criterion, for D and for H | Trials each |
| --- | --- | --- | --- |
| B1 | M | growth after 200 periods: upper bound below 1 | 200,000 |
| B2 | M | takes over less often than the marker (at least 10 marker takeovers) | |
| B3 | RX | growth: lower bound above 1 | 400,000 |
| B4 | RX | takes over more often than the marker | |

Reported: R and MX (100,000 each), PX (30,000 each), and D in MN (200,000), a newcomer that earns what everybody earns. If D's growth in M over its growth in MN, after
10 periods, has an upper bound below 1, D is kept out more strongly
than a newcomer without payoff differences. MN also lacks punishment and decides conflicts by a coin, so this does not say which of these does it.

More than 1% censored trials: inconclusive. A missed criterion with fewer than 10 marker takeovers: inconclusive.
Resampling: in part 2 over jobs of 100 trials (one resident population), in part 3 first over the twenty resident populations, then over the jobs in each.

## Verdict

- **Level 1, dilemma:** parts 1, 2 and 3 all met, and the lower 95% bound of a punisher's takeover rate (part 2) lies above the upper bounds for D and H in M (part 3).
- Parts 2 and 3 met but not the rest: "levels 2 and 3 separately, not level 1". Only part 3: level 2. Only part 2: level 3. Neither: no level.
- **Dilemma:** a defector earns 0.4 × grass more than a contributor in its own group with punishment off, while a group of restrained grazers earns more than a group of
  over-grazers (tested in `conformist_punishment/tests`); B3-B4 show it in the runs.
- **Credit for majority copying** (judged only if the reference is valid and M meets L1): it is needed for the long run if R holds in fewer than 45 of 60 and the 95% interval of the cheater share in M minus R lies at or below −0.05.
- **MX holds in at least 45 of 60:** punishment was not needed in the long run. The label then stays with the whole M world, and this is said next to it.
- **Order** (reported): in each M run, what came first and lasted five windows: cheaters 0.1 below the reference, or majority copiers at half the population? The habit
  counts as favoured if its late share in M exceeds that in R and in MN (95% intervals above 0).

**What a pass would and would not say.** The three parts are separate measurements. The punisher spreads among defectors *before* the habit exists; the cheaters are
kept out *after* it. Part 1 links them in one world, but does not follow one founding lineage. Why a punisher's lineage first shrinks and then grows is not tested. Majority copying keeps out anything rare, so "lasts" may be habit rather than a judgement on
cheating; the comparison with MN bears on that.

## The eleven entry checks

| Check | State |
| --- | --- |
| 1. Cheating pays at the real level of cooperation | met with punishment off |
| 2. The ecology produces the benefit | partly: grass does, group conflict is an assumed rule |
| 3. Cooperation brings in more food | met |
| 4. Protection acts many times per life | met (every period; lives last about 10) |
| 5. Strict does as well as lenient | missing: punishers pay whenever somebody over-grazes |
| 6. Evolving traits, half-hearted cheaters, mutation | met, with types instead of degrees |
| 7. Worn-out protection can recover | tested: the start is all cheaters |
| 8. The control loses cooperation, tests finish | met in the pilot |
| 9. Refusing a cheater pays the refuser | missing: punishing costs the punisher |
| 10. The cost changes births | met in form (births follow payoff); groups have a fixed size |
| 11. Helping can spread while rare | tested in part 2 |

Reason to go on with 5 and 9 missing: whether group conflict and habit make up for that weakness is the question.

## Seen before registration

All with other seeds than the registered run. `pilot.py` and `data/pilot.json`; the whole script with few runs in `data/pilot_full`.

- **Three types, 10,000 periods, 8 runs per arm:** defectors ended at 0.01-0.04 in M, stayed at 0.2-0.3 in R and P. In MX they stayed near 0.7 for thousands of periods and then fell to
  0.005-0.12.
- **Lone founders among defectors, 20,000 trials each:** punisher with punishment on: growth 0.51, 0.76, 2.65 after 10, 50 and 200 periods, 245 takeovers against 2. Punishment off: 0 against 4. These were run from
  a scratch script; the same test is in `data/pilot_full`.
- **The registered script, same world, 6 runs per cell and 1/20 of the trials:** holds M 6, RX 0, R 0, P 0, PX 0, MZ 0, MN 0, MX 3, M from 30% and from 100% copiers 6 and 6 (of 6).
  Cheaters in M 0.02, in R 0.38. Punisher 71 takeovers against 1. In M, D and H had growth below 0.001 after 200 periods and never took over (markers 3 and 4). Cooperation came first in 6 of 6.
  In RX growth was 1.1 (D) and 1.2 (H) with intervals from 0.6 to 2.2: too few trials to judge. Everything else pointed to a pass.
- **Mechanism-off control, 30,000 trials each:** in RX, D took over 86 times against 15 and H 83 against 11, growth after 200 periods 1.5 and 1.2; in PX
  2,256 against 10 and 1,115 against 11, growth 20 and 6. **B3 for H is the weakest point of this test.** That is why RX gets 400,000 trials.
- **Chosen after seeing pilots:** the start of the windows (10,000), no demand on punishers, the 200-period mark, RX as the control. The first is generous to M, which needs some
  thousand periods; the time to reach the bar is reported in the data (`series.npz`).

- **Review** before registration by Codex (gpt-6.3-astra). Taken over: the marker now learns by payoff like the cheater (before, part of the cheaters' advantage in RX came from
  the learning rule: growth 2.4 instead of 1.5 for D); A3 asks for clearly worse instead of "not shown better"; part 2 is resampled as one population; the credit
  needs M itself to hold; wording. The pilots were repeated after these changes. Targeted re-review: no new defect in the code, two wordings, both changed.

## Run

```bash
OMP_NUM_THREADS=1 .conda/bin/python -m ecological_models.conformity_after_cooperation.run \
    --out ecological_models/conformity_after_cooperation/data/main
```

- The script refuses to start with uncommitted changes here or in `conformist_punishment`, and writes the verdict by the rules above (tested).
- Seeds: long runs 1,000,000 + 1,000 × cell + run; residents 1,900,000 + run; trials 60,000,000 + 1,000,000 × combination + trial. Pilots: 8.0-8.9, 9.3-9.6 and 20-35 million.
- **Kill rule:** at 60 CPU-hours in the trials the run stops with no verdict. No interim look: too short to save anything.
- A bug found afterwards is disclosed, fixed, and the whole test rerun once; no setting changes.

## Predictions

| Outcome | Chance |
| --- | --- |
| L1: M holds | 96% |
| L2: RX does not | 99% |
| A1, A2: a lone punisher's lineage spreads | 97% |
| A3: not with punishment off | 98% |
| B1, B2: D and H kept out in M | 95% |
| B3, B4: D and H take over in RX | 82% |
| **Level 1** | **70%** |
| Majority copying needed for the long run | 95% |
| MX holds (punishment not needed) | 20% |
| Cooperation comes before the habit in at least 45 of 60 runs | 90% |
| The habit is favoured (against R and MN) | 90% |
| D kept out more strongly than a mere newcomer (MN) | 85% |

## Known limits

- Groups have a fixed size, nobody starves, and groups replace each other by an assumed rule. PredPreyGrass has nothing like it.
- One setting of punishment, conflict and mutation; no map of where it stops working.
- Only one special rule can arise per arm, so majority and random copying do not compete with each other.
- Residents have their cheaters removed before part 3; single cheaters are tested one at a time.
- The same world was used for the pilots, so the predictions are not independent of them.

**Hard stop:** this runs once. Anything further needs the user.
