# Sharing meat that rots

A forager catches more meat than it can eat before it rots. A gift to a hungry partner then costs the giver little and is worth much to the receiver. Does giving last when how much to
give, and how strictly to answer a partner who gives little, both evolve?

**Status: registered 2026-12-17, not run** ([PREREG.md](PREREG.md)). One screen is approved, with a hard stop after it.

- `world.py`: the population. Carcasses feed the foragers, carried meat rots, partners stay together for a while. Each forager keeps count of gifts with its partner and
  stops giving when the partner is too far behind.
- `pilot.py`: fixed types only. Does the population last, and do neutral trials finish?
- `scope.py`: theory screen with fixed types. Who has more births, a rare newcomer or the residents?
- `screen.py`: the registered screen.

It follows a calculation in `PredPreyGrass/research_notes/forager_nonlinear_food_value` (section 9). In short: with meat that rots and a limit on what can be eaten in a day, a gift
was worth several times its cost. The theory screen here suggests that the protection is thin: with fixed types, never-givers had fewer births than the residents in about a third of the settings,
mostly where givers were strict.

```
./.conda/bin/python -m pytest -q ecological_models/rotting_meat_exchange/tests
./.conda/bin/python -m ecological_models.rotting_meat_exchange.screen --out <dir>
```
