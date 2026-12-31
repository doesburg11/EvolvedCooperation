# Camp fire level test: does costly fuel for a shared fire reach a level?

The [camp fire screen](../camp_fire_screen/) found helping that arose, stayed and was lost in two controls, over a band
of fuel costs that was too narrow for its bar. It tested no named cheaters against neutral markers, so the entry was
graded "partial tests point to level 1". This module runs the research framework's full test at one cost inside that band.

**Status: REGISTERED 2026-12-31, not yet run** ([PREREG.md](PREREG.md)). Approved by the user on 2026-12-31 as one
test with a hard stop.

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 1 with a dilemma: helping starting rare arises and lasts while
  defectors keep arising, and a cheater inside a mixed world does better than a helper.
- **World:** the screen's, unchanged and imported ([`../camp_fire_screen/world.py`](../camp_fire_screen/world.py)); a
  predator pays energy for fuel, and everybody resting in its camp then loses less energy. [`world.py`](world.py) adds
  lineage tags, saved populations and immigrants.
- **Cost:** 1.90 times the warmth a helper gives itself.
- **Parts:** lasts (never-helpers and half-helpers placed singly among evolved helpers, against neutral markers),
  arises (single helpers placed among non-helpers), a dilemma measure, and a long run from no helping with mutation and
  immigrant cheaters. Controls: the warmth for others goes to a random camp; newborns start in a random camp.
- **Helpers in the lasts trials all bring the same fuel:** an evolved population's fuel is evened out to its mean before
  the trials, so that an invader meets only helpers, also in the controls. The evolved spread of fuel is tested only in
  the long run.
- **Two starts for "arises":** among non-helpers that follow warm camps (the label rests on this one) and among
  non-helpers that stay where they are (the screen's start, reported).

## Files

| File | What |
|---|---|
| [PREREG.md](PREREG.md) | the registration: design, criteria, stops, forecast |
| [world.py](world.py) | the screen's world with tags, saved populations and immigrants |
| [level.py](level.py) | resident populations, trials, the long run |
| [analysis.py](analysis.py) | measures and criteria |
| [run_level.py](run_level.py), [run_all.sh](run_all.sh) | the stages, in order |
| [pilot.py](pilot.py), `data/pilot.json` | the pilot with neutral markers only |
| `tests/` | 37 tests, among them the screen's rows reproduced and a dry run of every stage |
