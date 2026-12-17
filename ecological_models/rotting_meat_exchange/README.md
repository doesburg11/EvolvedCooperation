# Sharing meat that rots

A forager catches more meat than it can eat before it rots. A gift to a hungry partner then costs the giver little and is worth much to the receiver. Does giving last when how much to
give, and how strictly to answer a partner who gives little, both evolve?

**Status: NOT PASSED, closed 2026-12-17** ([PREREG.md](PREREG.md), [RESULTS.md](RESULTS.md)). Giving held by the registered bar in none of the 24 settings, whether everybody started as a
giver or as a never-giver. Never-givers stayed rare in the better settings, but givers became stingy: most came to give only when they had most of a carcass to spare. Memory of the partner went
with more giving than shuffled memory in all 24 settings, at 11 to 59% of the generous start. Reopening needs the user.

- `world.py`: the population. Carcasses feed the foragers, carried meat rots, partners stay together for a while. Each forager keeps count of gifts with its partner and
  stops giving when the partner is too far behind.
- `pilot.py`: fixed types only. Does the population last, and do neutral trials finish?
- `scope.py`: theory screen with fixed types. Who has more births, a rare newcomer or the residents?
- `screen.py`: the registered screen.
- `explore.py`: what evolved, made after the verdict.

It follows a calculation in `PredPreyGrass/research_notes/forager_nonlinear_food_value` (section 9). In short: with meat that rots and a limit on what can be eaten in a day, a gift
was worth several times its cost. The theory screen here already suggested that the protection is thin: with fixed types, never-givers had fewer births than the residents in about a third of the settings,
mostly where givers were strict.

```
./.conda/bin/python -m pytest -q ecological_models/rotting_meat_exchange/tests
./.conda/bin/python -m ecological_models.rotting_meat_exchange.screen --out <dir>
./.conda/bin/python -m ecological_models.rotting_meat_exchange.explore
```
