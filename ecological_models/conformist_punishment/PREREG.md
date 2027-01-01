# Does copying the majority keep established cooperation in place? Pre-registration

**Status: REGISTERED 2027-01-01, before any registered run.** The user made an exception to the stop on new cooperation lines for this one
test ("yes, make an exception and write the pre-registration", 2027-01-01). One attempt, hard stop after it. The run itself waits
for the user's go-ahead.

**Duration and chance first.** About 15 to 20 minutes on 28 processes (about 7 CPU-hours, budget 40). Chance of the label **level 2** (once
cooperation is common, the tested cheaters do not spread): **about 65%**. Chance that majority copying lowers cheating more than random
copying does: about 80%. Chance that this moves the project's target (level 1, cooperation arises and lasts, among predators in PredPreyGrass): about
2%, because PredPreyGrass has no groups that replace each other.

- **Goal:** level 2 with a dilemma, for a further mechanism built on cooperation that is already there.
- **How:** punishment alone narrowly missed the bar in this commons (9 of 20 runs, 15 needed). Some individuals now always copy the
  majority of their group. The question is whether that closes the gap, and whether it is the majority copying that does it.
- **Where:** `EvolvedCooperation/ecological_models/conformist_punishment`, cloned from
  `EvolvedCooperation/ecological_models/altruistic_punishment` (step 2), which has the commons, the punishment and the controls.
- **Background:** `PredPreyGrass/research_notes/conformity_and_cooperation` (Guzmán et al. 2007, two Molleman et al. 2013 papers).

**What is assumed, not tested: that cooperation arises.** The user's point (2027-01-01): a test of an advanced mechanism may start
from basic cooperation. So every main run starts with cooperation common. It is not fixed: it can be lost. The report says "arises:
assumed, not tested", and level 1 cannot follow from this test.

## Model

Step 2 of `altruistic_punishment`, unchanged: 128 groups of 32; contributors C, defectors D, punishers P; restrained grazing 0.25 against
over-grazing 0.45 on regrowing grass; errors 0.02; punishment costs the punished 0.8 and the punisher 0.2 (times 1/n per case); conflict
0.015 per pair of groups and period, won with probability ½(1 + G_i − G_j), the loser replaced by a copy of the winner; mutation 0.01 per
individual and period. Learners copy a random member in proportion to payoff, with probability 0.01 from another group.

**One new ingredient: some places learn differently.** In every group a share f of the places (f = 0.3, so 10 of 32) belongs to a
**majority copier**: each period it takes the commonest type in its whole group (on a tie it keeps its own type if that is among the
commonest, else a random one of them). The other places learn by payoff, as before. Places that copy the majority mutate like all others.

- The rule belongs to the place and is not copied or replaced, so the share is the same in every group, arm and period.
- f = 0.3 lies within the 24-43% that evolved in Guzmán's model. It was not tuned.
- **Not chosen:** everybody copying the majority in a share of the learning. Then a rare defector is lost almost by arithmetic once the share
  exceeds about 7%. With fixed places the payoff learners are the larger part of the group and can tip the majority.

**Half over-grazer H** (part B only): grazes half-way (0.35), is punished half as much, and costs punishers half as much.

## Arms

| Arm | Special places (30%) | Punishment | For |
| --- | --- | --- | --- |
| **M** | majority | on | the tested mechanism: punishment with majority copying |
| **R** | copy a random group member (may be itself, as under the majority rule) | on | is it the majority, or only less copying by payoff? |
| **RX** | as R | off | the mechanism switched off |
| P | none | on | the old step 2 |
| MX | majority | off | is punishment needed? |
| MZ | majority | on, conflicts by a fair coin | is group conflict needed? |
| N | none | off, all payoffs equal, conflicts by a coin | neutral reference (the old one) |
| MN | majority | off, all payoffs equal, conflicts by a coin | what habit does without any payoff |

Bold arms carry the verdict; the others are reported.

## Part A: cheaters keep arising by mutation

2,000 periods, 60 runs per cell, start all punishers. This is the old test with its old bar.

- D_ref = mean defector share over the N runs, periods 1,001-2,000. Valid if within 0.30-0.37; else part A is invalid.
- A run **holds** if defectors are at most D_ref − 0.1 **and** punishers at least 0.25, both over periods 1,001-2,000 and over the last 200.

| | Criterion |
| --- | --- |
| A1 | M holds in at least 45 of 60 runs (75%, as before) |
| A2 | RX holds in at most 15 of 60 |

**Does majority copying lower cheating while mutation goes on?** Yes if the 95% interval of the mean defector share in M minus that in R lies wholly at or below −0.05 (half
the margin of the bar; 10,000 resamples of runs). Reported next to the label; it does not decide the label.

Reported cells: P, MX, MZ, MN; M, R and P from all defectors; f = 0.1 and 0.5 (M, R); majority of three random members instead of the
whole group (M3); groups of 8 and 64 (M, R, P); and the **evolving rule** (ME, RE): the learning rule is inherited at birth, as in
Guzmán's model (a tenth die per period and are replaced by children of group members in proportion to payoff; random rule in 0.001 of
births; strangers may take a place with chance 0.01; the loser of a conflict also takes over the winner's rules; start 30% special).

## Part B: rare cheaters against neutral markers

- **Residents:** the last state of twenty further M runs of part A's kind. Every defector takes the type of a random cooperator of its group (of the
  whole population, if the group has none; if nobody cooperates, the test stops without a verdict), so that the invader meets cooperators only. The worn-down mix of punishers and contributors, the grass and the places stay.
- **Trial:** two random residents become founders. One takes the invader's type; the other is a neutral marker that changes nothing but
  its tag. Tags are copied with types. Mutation is off, errors stay. A trial ends when both lineages are gone, one holds everybody, or after 200,000
  periods (censored). Job j of 100 trials uses resident population j mod 20.
- **Invaders:** D and H (the named set for the label), and C, who never punishes. C is the cheater of punishment itself, but with
  punishment off it equals P, so no control can separate it: a partial test, outside the label.

| Arm | Invaders | Trials each | Role |
| --- | --- | --- | --- |
| M | D, H | 200,000 | label |
| RX | D, H | 100,000 | label (mechanism off) |
| M | C | 200,000 | partial test |
| R, P, MX | D, H | 100,000 | reported (R also decides the credit) |
| MN | D | 100,000 | a newcomer without any payoff difference |

**Growth** = summed size of the invader lineages over summed size of the marker lineages after 50 periods (10 and 200 reported), 95%
interval from 10,000 resamples, first of the twenty resident populations, then of the jobs within each. The fixation tests pool all
resident populations.

**What the marker can show.** A new type is rare, so majority copiers never pick it, while a marker of a common type is copied as usual. The marker is
therefore a fair baseline for "does this lineage do worse than an ordinary one", but any newcomer would do worse, cheater or not. MN measures
that: there D earns what everybody earns. If D's growth in M divided by its growth in MN, both **after 10 periods**, has an upper 95% bound below 1 (the same resident
populations drawn for both arms in every resample), D is kept out **as a
cheater, not only as a newcomer**. Reported next to the label.

| | Arm | Criterion, for D and for H |
| --- | --- | --- |
| B1 | M | upper bound of growth below 1 |
| B2 | M | fixes less often than the marker (one-sided exact binomial, 0.05; censored count against; at least 10 marker fixations) |
| B3 | RX | lower bound of growth above 1 |
| B4 | RX | fixes more often than the marker (same test; censored count against) |

A combination with more than 1% censored trials is inconclusive; so is a missed criterion with fewer than 10 marker fixations.

## Verdict

- **Level 2 ("lasts"), dilemma:** A1, A2 and B1-B4 all met. Any missed criterion: failed, no level. Otherwise inconclusive.
- **Dilemma:** within a group a defector earns 0.4 × grass more than a contributor when punishment is off; a group of restrained grazers earns
  more than a group of over-grazers (grass 0.5 against 0.1, payoff 1.25 against 1.09; all without errors). Both are checked by a test of the code; A2 and B3-B4 show
  it in the runs.
- **The label belongs to punishment together with majority copying**, because RX switches off both.
  - It is credited to majority copying only if M beats R by the margin in part A **and** R is shown to miss A1, B1 or B2. If R
    meets A1 and its part B is inconclusive, the credit is undecided.
  - Otherwise the label, if reached, is reported without that credit.
  - MX holds in at least 45 of 60: "punishment was not needed to meet A1 from this start", no more.
- **The reading allowed by a pass:** the mechanism keeps an existing norm of cooperation in place. Majority copying protects any common habit;
  M from all defectors shows whether it also keeps defection in place, and is reported next to the verdict.

## The eleven entry checks

| Check | State |
| --- | --- |
| 1. Cheating pays at the real level of cooperation | met with punishment off |
| 2. The ecology produces the benefit | partly: grass does, but group conflict is an assumed rule |
| 3. Cooperation brings in more food | met (0.25 against 0.09 per head) |
| 4. Protection acts many times per life | met (every period) |
| 5. Strict does as well as lenient | missing: punishers earn less than contributors whenever somebody over-grazes |
| 6. Evolving traits, half-hearted cheaters, mutation | partly: pilot below; cheating by degrees only as H |
| 7. Worn-out protection can recover | tested in part (start from all defectors, reported) |
| 8. The control loses cooperation, tests finish | expected from step 2; neutral trials finish (pilot) |
| 9. Refusing a cheater pays the refuser | missing: punishing costs the punisher |
| 10. The cost changes births | not applicable: types spread by copying, not births |
| 11. Helping can spread while rare | not asked here (assumed) |

Reason to go on with 5 and 9 missing: the question is whether majority copying makes up for exactly that weakness.

## Seen before registration

- **Pilot** (`pilot.py`, `data/pilot.json`, seeds from 9,000,000): only the evolving-rule arms, five runs per setting. With majority copiers the share of
  defectors was 0.01-0.15 and the majority copiers stayed (long-run share 0.19-0.96); with random copiers defectors were at 0.20-0.28.
  In one of five runs of 10,000 periods punishers fell to 0.13 at the end while defectors stayed at 0.02. These arms are close to the
  main ones, so the 65% and 80% above lean on them. The reported cells ME and RE are therefore a repeat, not new evidence.
- **Timing:** neutral markers among all-punisher groups in M and RX, 6,000 trials each: 2 to 4 fixations, none censored, 9,000-24,000 periods.
- **Rehearsal** of the whole script in a world of 8 groups (seeds from 8,000,000), all arms. It showed that after 50 periods both kinds of newcomer are gone, so the
  newcomer comparison was set at 10 periods. No fixed-share arm was run in the registered world
  with mutation. After the pilot, random copiers were allowed to pick themselves (review point below).
- **Review** before registration by Codex (gpt-6.3-astra): no error found in the model or the thresholds. Taken over: the newcomer trials (MN), the
  stricter credit rule, resampling of resident populations (now twenty, were ten), random copiers that may pick themselves, the fallback
  in cleaning, two wordings. Targeted re-review: three smaller defects in the credit rule and the newcomer comparison, all fixed and tested.

## Run

```bash
OMP_NUM_THREADS=1 .conda/bin/python -m ecological_models.conformist_punishment.run \
    --out ecological_models/conformist_punishment/data/main
```

- The script refuses to start with uncommitted changes in the module, and writes the verdict by the rules above (`run.py`, tested).
- Seeds: part A 1,000,000 + 1,000 × cell + run; residents 1,900,000 + run; trials 20,000,000 + 1,000,000 × combination + trial.
- **Kill rule:** at 40 CPU-hours in part B the run stops with no verdict. No interim look: too short to save anything.
- A bug found afterwards is disclosed, fixed, and the whole test rerun once; no setting changes.

## Predictions

| Outcome | Chance |
| --- | --- |
| A1: M holds | 80% |
| A2: RX does not | 98% |
| Majority copying lowers cheating under mutation (M against R) | 80% |
| Label credited to majority copying, if reached | 75% |
| D kept out as a cheater, not only as a newcomer | 80% |
| B1, B2: D and H kept out in M | 90% |
| B3, B4: D and H take over in RX | 92% |
| **Level 2** | **65%** |
| C kept out in M (partial test) | 55% |
| MX holds (punishment not needed) | 25% |
| P and R also keep D and H out in part B | 75% |

## Known limits

- Groups have a fixed size, and nobody starves. Groups replace each other by an assumed rule. PredPreyGrass has nothing like it.
- The share of majority copiers is fixed in the main arms, so a rival learning rule cannot invade there.
- Resistance is tested against D and H, one at a time, from M's own residents. In RX this is invasion just after the
  mechanism is switched off.
- The bar of 0.1 below neutral is kept from step 2, although it sat close to the floor set by mutation.

**Hard stop:** this runs once. Anything further (other shares, births, PredPreyGrass) needs the user.
