# Camp fire screen: pre-registration

**Status: registered 2026-12-22, before the run.** Approved by the user on 2026-12-22: one screen, hard stop after it, whatever comes out.

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 2, then level 1, with a dilemma. This screen decides whether a camp fire is worth proposing for PredPreyGrass. It is not a test of a level.
- **Question:** over which range of fuel costs does helping arise and stay, while it costs the helper and is lost without kin structure?
- **Where:** this module. No earlier line lowered the upkeep of neighbours (search in the PredPreyGrass note).
- **Seen before registering:** both trials in [README.md](README.md). Trial 2 (two seeds) met its go rule: fuel 0.51 and 0.46 at costs 1.5 and 2; controls 0.09 and 0.05 (random fire), 0.25 and 0.05 (random birth).
  At cost 3 helping was lost (0.06). **All bars below were set knowing this.** Seeds are new.

## Design

- World as in [world.py](world.py): 144 camps of at most 14 places, hunting within 3 camps, PredPreyGrass upkeep, birth threshold and child energy. A full fire saves 30% of upkeep.
- **Ten costs**, k = 1.4 to 3.5 times the warmth that a helper gives itself, each 1.107 times the one before. Five neighbouring costs span a factor 1.5.
- **Evolving runs** (200,000 steps, about 1,500 generations; the second half is judged): fuel and following warm camps both evolve. 10 seeds x two starts (nobody helps; everybody helps fully) x three arms:
  - **own:** the fire warms the helper's camp;
  - **random fire:** a helper keeps its own warmth, but the warmth for others goes to a random camp;
  - **random birth:** newborns start in a random camp.
- **Fixed types** (20,000 steps, no mutation, 10 seeds): nobody helps; everybody helps at 0.5; both types mixed (4 of 7 founders help), with random birth.
- **Cheaters** arise all the time by mutation (1% of births per trait): never-helpers, half-helpers and followers of warm camps.

## Bars

A cost **passes** if all six hold:

| Check | Bar |
|---|---|
| 1 Arises | from nobody helping, mean fuel at least 0.25 in at least 9 of 10 own runs |
| 2 Kept | the same from everybody helping |
| 3 Lost with random fire | mean fuel at most 0.15 in at least 9 of 10 runs, for each start |
| 4 Lost with random birth | the same |
| 5 r x b above c | when nobody helps: c > 0 and (r x b - r_c b) at least 1.5 x c (1 - r_c), all measured |
| 6 Dilemma | helpers fall below their starting share in at least 9 of 10 mixed runs, and a world of helpers holds more predators than one without |

**PASSED: neighbouring passing costs span at least a factor 1.5** (five in a row). A run in which predators die out counts against its check.

- r is the chance that two camp-mates share an ancestor 500 steps back, corrected for any two predators; r_c is the same for predators that hunt the same grounds. b and c are energy saved and spent.
- Check 5 is measured where help is rare. Where helping has settled, the ratio is near or below 1 by the logic of the ceiling, so it says nothing there; it is reported.
- 0.25 and 0.15 are choices. Without any selection mutation alone would give about 0.5, so both "kept" and "lost" need reading against that: "kept" alone does not show selection for helping; kept and lost in the controls together do.

## Decisions

- **PASSED:** I propose, for the user to decide, a formal test of level 2 in this model or a port to PredPreyGrass. Nothing starts by itself.
- **NOT PASSED:** the line closes. No retuning of costs, places, warmth or bars. A narrower range is reported as that.

## Predictions

| | Chance |
|---|---|
| PASSED | ~35% (20% before the trials) |
| At least one cost passes | ~90% |
| Most likely reason for a miss | random birth keeps some helping at low costs (check 4), and helping collapses before 3 times |

## What it cannot show

- Levels 1 or 2: no single named invaders against neutral markers.
- That relatedness is the cause: random birth also changes who competes and who stays together; random fire also takes away the pull of warm camps.
- That real fires work so: warmth per fuel, 30% saving and 14 places are set by hand.
- Anything for PredPreyGrass itself: no learned movement, no grass, prey as a number per ground.

## Run

`python -m ecological_models.camp_fire_screen.screen evolve`, then `fixed`, then `judge`. Python 3.13, numpy 2.3.3, numba 0.68.1, 4 cores. No interim look, one attempt.
