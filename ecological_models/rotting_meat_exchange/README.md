# Sharing meat that rots

A forager catches more meat than it can eat before it rots. A gift to a hungry partner then costs the giver little and is worth much to the receiver. Does giving last when how much to
give, and how strictly to answer a partner who gives little, both evolve?

**Status: NOT PASSED at level 1 and level 2, closed 2026-12-17** ([PREREG2.md](PREREG2.md), [RESULTS.md](RESULTS.md) section 2). (Level 2: once giving is common, rare cheaters are selected out. Level 1: giving that starts
rare spreads and persists while cheaters keep arising.) Giving held by the registered bar in none of the 24 settings, whether everybody started as a giver or as a never-giver. It wore down to 2 to 53% of the generous start, with
never-givers at 14 to 95% and the givers stingy. Memory of the partner went with more giving than shuffled memory in 22 settings, but did not keep cheaters out: in the populations that evolved, neither kind was selected out in any setting.

- **Run twice.** In the first screen ([PREREG.md](PREREG.md), section 1) the type registered as "never-giver" paid gifts back. That fault was found after the verdict, repaired, and the screen run again; section 2 counts.
- **An entry check tested before the second run** (follow small steps in each trait and see whether cooperation is left) said *go on* for level 2, in 18 of 24 settings. It was wrong.

**2026-12-17: one short evolving trial with longer lives** ([PREREG3.md](PREREG3.md)), approved by the user: does giving last when a life holds 25 to 43 gifts instead of 2 to 4? No result yet. Anything further needs the user.

- `world.py`: the population. Carcasses feed the foragers, carried meat rots, partners stay together for a while. Each forager keeps count of gifts with its partner and
  stops giving when the partner is too far behind.
- `pilot.py`: fixed types only. Does the population last, and do neutral trials finish?
- `scope.py`: theory screen with fixed types. Who has more births, a rare newcomer or the residents?
- `screen.py`: the registered screen.
- `explore.py`, `explore_corrected.py`: what evolved, made after the verdicts.
- `limit0_check.py`: how much the fault in "never-givers" mattered.
- `long_lives.py`: the short trial with longer lives, and the pilot that set their length.
- `steps.py`: entry check 6 before the corrected screen (follow small steps in the traits), and single cheaters in the evolved populations after it.

It follows a calculation in `PredPreyGrass/research_notes/forager_nonlinear_food_value` (section 9). In short: with meat that rots and a limit on what can be eaten in a day, a gift
was worth several times its cost. The theory screen here already suggested that the protection is thin: with fixed types, repayers had fewer births than the residents in about a third of the settings,
mostly where givers were strict.

```
./.conda/bin/python -m pytest -q ecological_models/rotting_meat_exchange/tests
./.conda/bin/python -m ecological_models.rotting_meat_exchange.screen --out <dir>
./.conda/bin/python -m ecological_models.rotting_meat_exchange.explore
```
