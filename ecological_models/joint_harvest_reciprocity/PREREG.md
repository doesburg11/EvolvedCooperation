# Joint harvest with work that depends on the partner's last act: pre-registration

**Status: registered 2026-12-13; nothing evolved yet** except unit tests and timing runs whose outcome was not printed. Approved
by the user on 2026-12-13 ("go ahead with 1").

**Revised before the run** after a Codex review: every slacker type tried at 25 moments, steady instead of average effort, the dilemma at realized effort, and an
explicit start without conditional workers. Seen before registering: the payoff table and the scoping.

## Goal, how, chance, where

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 2 (once cooperation is common, rare defectors are selected out), then level 1
  (cooperation starting rare spreads and persists while defectors keep arising), both with a real dilemma.
- **Why:** two screens of joint harvest failed, with kinship (0 of 1,350 ecologies robust) and with leaving a slacker (0 of 1,296). Gifts
  failed because the ecology made them worth too little or added no food. Here the harvest itself produces the benefit. An unregistered scoping
  (joint_harvest_partner_choice, RESULTS.md section 2) found that residents who work as long as the partner did hold off rare slackers
  in 47 to 49 of 53 settings, against 0 when they always work. But nothing evolved there, temptation was small in 40 of the 53, and partners
  who forgive more could earn more than the residents. If they take over, slackers can return.
- **How:** finite populations in which effort, what counts as work, and every response mutate; only settings where idling clearly pays.
- **Chance (estimate record):** PASSED ~20% (the user was told ~40% before the design was fixed; lowered for the stricter criteria below). Level 1 on paper ~8%. If PASSED, level 2
  in PredPreyGrass ~15%. The likeliest way to fail: forgiveness drifts up while nobody slacks, and slackers then invade.
- **Where:** new module `EvolvedCooperation/ecological_models/joint_harvest_reciprocity`; harvest from
  `EvolvedCooperation/ecological_models/joint_harvest_partner_choice`, the rest is new. The direct-reciprocity ladder there assumed
  a gift worth three times its cost; here nothing about the benefit is assumed beyond the harvest curve.

## Model

- **Harvest:** efforts e1, e2 in [0, 1] give E^k / (E^k + h^k) of the patch's food (= 1), E = e1 + e2, split equally; effort costs c·e. No other
  income while in a pair.
- **Inherited traits (1,936 types):** effort when working (11 levels); demand (11 levels: the least effort of the partner that counts as
  work; at 0 everything does); work or not in the first round; work or not after work; chance to work after slack (0, 1/3, 2/3, 1).
- **Pairs** form at random in a population of 200 and stay together `rounds` rounds on average (geometric). Intended work fails (effort 0, no cost) with
  chance `error`. Nothing is known of a partner beforehand.
- **Generations:** 200 children, parents drawn in proportion to base + mean income (exact expectation over partners and rounds; at least
  1e-9). With chance 0.01 one trait mutates, to a neighbouring level ("step") or any other ("any"). 50,000 generations, the last half judged.

| Parameter | Values |
| --- | --- |
| k | 2, 3, 4 |
| h | 0.75, 1, 1.25, 1.5 |
| c | 0.1 to 0.5 in steps of 0.025 |
| rounds | 2, 5, 20 |
| error | 0.02, 0.1 |
| **variants:** mutation; base | step, any; 0, 0.5 |

**Only settings with a clear dilemma:** at the best effort for a pair, e\*, idling next to a worker earns at least 5% more than working, it
lowers the worker's income, and two idlers earn less than two workers (who earn at least 0.02). That leaves 69 settings of (k, h, c), known from the payoff table alone; with rounds and errors **414
ecologies**, each in 4 variants.

**Runs (10 seeds each):**

1. **memory:** all start at e\*, demand e\*, work first and after work, forgive 1 in 3;
2. **shuffled memory (mechanism-off control):** the same start, but everybody responds to the last act of a random other member of the population
   instead of the partner's. Same traits, same information about how much work there is, nothing about this partner. (Acts of different members
   are treated as independent within a round: an approximation of random sampling, which also removes the correlations that shared donors would give.)
3. **from rare:** memory, starting with nobody who responds to a partner: all work, whatever the partner does, at the mean effort that run 2 ended with
   (rounded to a level). Conditional work comes in by mutation only. Counts only if that effort is at most 0.5 e\*.

## Criteria

- **Work kept** in a run, all three over the judged half:
  - the population's mean realized effort is at least 0.75 e\* in at least 90% of generations (so takeovers and recoveries do not count);
  - **every slacker would lose:** at 25 evenly spaced moments, a single newcomer of each of the 1,936 types that would realize at most 0.75 of the
    population's mean effort earns less than the population's mean; in at least 90% of the moments this holds for all of them;
  - **dilemma:** in at least 90% of those moments idling tempts, as defined above (5%), at the effort level people actually show (the mean realized effort,
    corrected for failed work).
- **Work lost** in the shuffled runs: mean realized effort over the judged half at most 0.5 e\*.
- **GOOD:** in all 4 variants, work kept in at least 8 of 10 memory runs and lost in at least 8 of 10 shuffled runs.
- **Robust:** GOOD, and so are both neighbours in cost, with the same rounds and errors. A neighbour outside the 69 settings counts as not GOOD.

**PASSED:** at least 20% of the 414 ecologies (83) are robust; at most 276 can be. This is level 2 on paper: slackers of every type in the model
keep arising by mutation and are selected against, and work is lost when memory is shuffled. Types that work between 0.75 and 1 of the mean are not called slackers.

**Level 1 on paper** (judged separately): the same number robust when work must also be kept in at least 8 of 10 runs from rare.

**Decisions.** PASSED: I propose the next step towards PredPreyGrass, which needs the user. NOT PASSED: joint harvest with this mechanism is closed; no retuning of
grid or bars.

## Reported, not judged

Counts per variant, rounds and errors; which condition is missed; mean forgiveness and demand; effort per tenth of the run.

## What it cannot show

Random pairs without space, kin, energy stores, starvation or limited food; partners see each other's effort perfectly; memory of one round; generations
do not overlap; pairs of one lifetime are averaged, so luck in who one meets plays no part. Predators in `deer_stag_hunt` caught together only 1.3 to 1.5
times per episode, below the shortest average here. A "kept" run is a population whose slackers stay rare over 25,000 generations, not a proof of an ESS.

## Run

```
.conda/bin/python -m ecological_models.joint_harvest_reciprocity.screen --out ecological_models/joint_harvest_reciprocity/data/screen
```

About 1.5 hours on 28 cores, one batch, no interim look, through `systemd-run` with `RuntimeMaxSec=28800`: killed after 8 hours, then no verdict.
