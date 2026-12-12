# Joint harvest without prey, a payoff screen: pre-registration

**Status: registered 2026-12-12; the grid has not been run** (only unit tests on single cases). Approved by the user on
2026-12-12 ("go ahead with the joint harvest paper check").

## Goal, how, chance, where

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 2 (once cooperation is common, rare defectors are selected out) and
  level 1 (cooperation starting rare spreads and persists while defectors keep arising), with a real dilemma. This screen
  asks on paper whether food that takes joint work could give both, before any simulation.
- **Why:** it is the one gatherer ecology listed there that was never tested without prey. With prey (`deer_stag_hunt`)
  pairs hunted together, but as mutual benefit: there was nothing to gain by cheating. EvolvedCooperation
  `restrained_grazing` step 5 showed that testing one extreme cheater misleads, so every level of slacking is an invader
  here, as well as foraging alone.
- **How:** exact expected payoffs, no simulation and no random numbers.
- **Chance (estimate record):** PASSED (below) ~25%. At least one robust setting ~50%. At least one robust setting that
  rare workers also invade at a cost ~8%. If PASSED, level 2 with a dilemma in a simulation ~20%. A fail would be likely for this reason:
  with few workers each is needed, so cheating does not pay (the easy case); with many, kinship of 0.2 is too weak.
- **Revised before the run** after a Codex review: the cost to a rare worker is measured among the mates it actually has
  (before: only alone), loner residents added, both cost neighbours required, "level 1" wording narrowed; the two
  estimates were lowered with it (from 30% and 15%).
- **Where:** new module `ecological_models/joint_harvest_screen/`, written from scratch: no module covers it.
  `cooperative_hunting` has an evolving hunt investment, with prey and no test against rare cheaters; `stag_hunt_sharing`
  has two fixed strategies and sharing after a two-person catch.

## Model

- A group of n gatherers stands at a patch. Gatherer i works at effort e_i in [0, 1] (steps of 0.05), at cost c·e_i.
  The harvest is B(E) = E^k / (E^k + h^k) of the patch's food (= 1), with E the summed effort: little comes from one
  worker when h and k are high.
- The food is split equally among those present, except a part `tie` that goes by effort. A slacker who stays still eats.
- **Invaders against residents who all work e:** every other effort level, and a **loner** who leaves and gets `solo`.
  Loners take no part in the harvest but still breed, and compete, in their original group.
- **Kinship r:** each group-mate of a rare invader is of its own type with probability r, independently.
- **Local competition:** an invader's success is its own payoff minus `local` × the mean payoff in its group minus
  (1 − `local`) × the residents' payoff. Relatives who compete with each other cancel part of the benefit of helping them.

| Parameter | Values |
| --- | --- |
| k (sharpness) | 2, 4, 8 |
| h (summed effort for half the harvest) | 1.5, 3 |
| c (full effort, share of the patch's food) | 0.02, 0.05, 0.1, 0.2, 0.3 |
| n | 2, 3, 4, 6, 8 |
| tie | 0, 0.25, 0.5 |
| solo | 0, 0.05, 0.1 |
| r | 0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.5 |
| local | 0, 0.25, 0.5, 0.75 |

1,350 ecologies (the first six), each at 32 combinations of r and local.

## Criteria

For each combination: the **highest effort e\* ≥ 0.25** whose residents have a positive payoff and that every invader loses
against. Then:

- **Resists by a margin:** loners, and slackers at least 0.25 below e\*, lose at least 1% of the residents' net payoff
  (a chosen threshold, so that near-ties do not count; not calibrated against drift).
- **Dilemma:** for some slacker or loner, among the same working group-mates: it earns more than by working e\*; its mates
  earn less; and a group of only such cheaters earns less than a group working e\*.
- **Mechanism off:** with r = 0 every such tempted cheater invades. (The dilemma above already implies this here; kept as a check.)
- **GOOD** = all three: level 2 with a dilemma, on paper.

The judged point is **r = 0.2, local = 0.5**. r = 0.2 is about what `restrained_grazing` step 5 measured among patch-mates
with offspring next to their parent (0.185). No measurement of `local` exists for these worlds; 0.5 is a middle value, and
results at the other values are reported. An ecology is **robust** if it is GOOD at r = 0.15, 0.2 and 0.25, and its
neighbours one step up and one step down in c are both GOOD at r = 0.2. The lowest and highest c have one neighbour and
can never be robust. The resident effort may differ between neighbours.

- **PASSED:** at least 5% of the 1,350 ecologies (68) are robust. This guards against a band as narrow as the one in
  `restrained_grazing` step 4.
- **Rare workers invade at a cost (reported, a necessary part of level 1 only):** robust ecologies where, at the judged
  point, a rare worker at e\* gains among residents who idle and among residents who are loners, while working rather than
  idling costs it payoff on average with the mates it has (kin included) held as they are. Whether it is also costly
  among loners is reported. This does not show that workers then spread all the way or persist.

## Reported, not judged

The number GOOD at every r and local; the number where any effort is kept; which settings are robust; the effort that
resists invaders without kinship and local competition.

## What it cannot show

Rare invaders only: nothing about mixtures, drift, changing group size, space, energy stores or starvation. The payoffs
assume that a share of food is worth the same to everyone. A pass only says that a simulation is worth proposing, which
needs the user. A fail closes joint harvest at this level of kinship as registered; no retuning of the grid or the bar.

## Run

```
.conda/bin/python -m ecological_models.joint_harvest_screen.screen --out ecological_models/joint_harvest_screen/data/screen
```
