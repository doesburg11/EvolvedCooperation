# Joint harvest with the option to leave a slacker: pre-registration

**Status: registered 2026-12-12; the grid has not been run.** Approved by the user on 2026-12-12 ("go ahead with the
partner choice paper check"). Seen before registering: unit tests on single settings, one timing run whose outcome was not
looked at, and the one-round payoff table (which settings pose a dilemma at all).

## Goal, how, chance, where

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 2 (once cooperation is common, rare defectors are selected out), then
  level 1 (cooperation starting rare spreads and persists while defectors keep arising), both with a real dilemma.
- **Why:** in `joint_harvest_screen` (2026-12-12) kinship of 0.2 gave 0 robust settings of 1,350. Leaving a slacker acts on
  slacking itself and needs no relatives. Published models find that leaving can support cooperation when lives are long
  (Izquierdo, Izquierdo and Vega-Redondo 2010, abstract) and that choosiness and cooperation can rise together when
  partners vary (McNamara et al. 2008, abstract and secondary summary; full text not read).
- **Known weak spot:** when everybody works, being choosy earns nothing, so choosiness can drift away and let slackers in.
  In `partner_choice_fairness` (2026-11-26, two screens, both failed) choosiness faded before fair offers did. That was
  about splitting a catch between fixed roles with small mutations; here it is about effort in joint work. Choosiness
  therefore evolves here too, and must last by itself while mutation keeps supplying slackers. This is not a retuned
  version of that closed market.
- **How:** exact incomes at the steady state of pairs and singles, and deterministic change in type frequencies.
- **Chance (estimate record):** PASSED ~12% (the user was told ~20% before the design was fixed). At least one robust
  setting ~30%. Good in at least one setting under mutation to any level ~65%; under small steps ~35%. At least one robust
  setting that also spreads from rare ~12%. If PASSED, level 2 in a simulation ~20%. The likeliest way to fail: with small
  mutation steps choosiness fades, as before.
- **Revised before the run** after a Codex review: no early stopping (it could mistake slow change for rest), slackers' income
  tested directly, checks through the whole judged period, the spread run starts with no extra workers at all, fitness floor
  stated. The estimate of PASSED was lowered to ~12% with the added condition.
- **Where:** new module `ecological_models/joint_harvest_partner_choice/`; harvest function and dilemma definition from
  `joint_harvest_screen`, the rest is new.

## Model

- **Harvest:** two gatherers with efforts e1, e2 get B = E^k / (E^k + h^k) of the patch's food (= 1), E = e1 + e2, split
  equally; effort costs c·e per round. Pairs only, no kin.
- **Inherited traits:** effort e (0 to 1 in steps of 0.1) and demand a (same levels). After each round together a gatherer
  leaves a partner whose effort is below a; a = 0 never leaves. All 121 combinations are possible types, including slackers
  of every degree, workers who never leave, and slackers who demand work of others.
- **Meeting:** a single finds a random single with chance `find` per round, and otherwise forages alone for `solo`. Nothing
  is known about a partner before the first round. Pairs also end when either dies (1 / `life` per round) or by chance
  (`split`).
- **Generations:** types change in proportion to `base` + mean income per round, but never less than 1e-9
  (a type that loses more than it earns has practically no offspring). Each trait mutates with probability mu, to a
  neighbouring level ("step") or to any level ("any"). Pairs and singles are taken to be at their steady state for the current
  frequencies. Every run lasts 100,000 generations, of which the last 25,000 are judged.

| Parameter | Values |
| --- | --- |
| k | 2, 4, 8 |
| h | 1, 1.5 |
| c | 0.1, 0.15, 0.2, 0.25, 0.3, 0.35 |
| solo | 0, 0.1 |
| life (rounds) | 10, 30, 100 |
| find | 1, 0.3, 0.1 |
| split | 0, 0.05 |
| **variants:** mu | 0.01, 0.003 |
| kernel | step, any |
| base | 0, 0.5 |

1,296 ecologies, each in 8 variants. Ecologies without a dilemma at the pair's best effort are not simulated and count as
not good.

**Runs per ecology and variant:** (1) with leaving, everybody starts at the best effort for a pair and demands it; (2) the
same start with leaving switched off (**mechanism-off control**); (3) with leaving, starting with everybody at the commonest
effort that evolved in (2) and nobody leaving (**spread from rare**: more work and any demand come in by mutation only).

## Criteria

A setting is **GOOD** in a variant if all hold:

- **Lost without choice:** in the control, the highest mean effort in the judged period is at least 0.25 below the best.
- **Effort kept:** with leaving, the lowest mean effort is at least halfway between the control and the best.
- **Few slackers:** gatherers at least 0.3 below the commonest effort never exceed 10%.
- **Dilemma at the commonest effort**, at each of 25 checks, 1,000 generations apart: some lower effort earns more per round
  with the same partner, the partner earns less, and two such slackers earn less each than two workers.
- **Slackers lose:** at each check, every such lower effort, down to the smallest step of 0.1 and with any demand, has a lower
  mean income than the workers at the commonest effort.

GOOD is evidence for level 2 with a dilemma in an infinite population: slackers that keep arising are selected against. It
is not a proof of an ESS against every mixture.

**Robust:** GOOD in all 8 variants, and so are both neighbours in cost. The lowest and highest cost can never be robust.

- **PASSED:** at least 5% of the 1,296 ecologies (65) are robust.
- **Spreads from rare (reported, level 1 on paper):** the same conditions for run (3), with the
  commonest effort at the end at least 0.3 above the one everybody started with; robust by the same rule.

## Reported, not judged

Counts per variant, which condition is missed, results by `life` and `find`, mean demand, runs whose commonest effort changes. Pairs of
predators in PredPreyGrass `deer_stag_hunt` caught together 1.3 to 1.5 times per episode on average, so results that
need long partnerships would not carry over to that world as it is.

## What it cannot show

No chance events (drift is what removed choosiness in finite populations before), no partners' reputation, no efforts that
change with experience (for example working only after some rounds), no groups larger than two, no space or starvation. A
pass only says a finite-population simulation is worth proposing, which needs the user. A fail closes joint harvest with
leaving as registered: no retuning of the grid or the bar.

## Run

```
.conda/bin/python -m ecological_models.joint_harvest_partner_choice.screen --out ecological_models/joint_harvest_partner_choice/data/screen --workers 8
```

Expected 1 to 2 hours with 8 workers; killed from outside at 8 hours (`RuntimeMaxSec`), and then reported as not finished, without a verdict.
