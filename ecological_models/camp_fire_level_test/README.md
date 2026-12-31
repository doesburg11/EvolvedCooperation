# Camp fire level test: does costly fuel for a shared fire reach a level?

The [camp fire screen](../camp_fire_screen/) found helping that arose, stayed and was lost in two controls, over a band
of fuel costs that was too narrow for its bar. It tested no named cheaters against neutral markers, so the entry was
graded "partial tests point to level 1". This module runs the research framework's full test at one cost inside that band.

**Status: PASSED 2026-12-31. Level 1 at fuel cost 1.90, against never-helpers and half-helpers, dilemma: yes**
([PREREG.md](PREREG.md), [RESULTS.md](RESULTS.md)). Level 1 means: helping starting rare arises and lasts while
defectors keep arising. Approved by the user on 2026-12-31 as one test with a hard stop; the line ends here.

**Follow-up (2026-12-31):** this level was shown with hunting on the 49 grounds around a camp (hunting range 3). With
hunting closer to home the screen's four checks held at range 2 (25 grounds) and not at range 1 (9 grounds)
([`../camp_fire_hunting_range`](../camp_fire_hunting_range/README.md)); the level test itself was not run there. A
registered comparison then found that at ranges 1 and 0 the four checks held when nobody could follow warm camps, and
that fuel was lower with following ([`../camp_fire_following_check`](../camp_fire_following_check/README.md)). A
limit on joining a camp, tighter than the 14 places, gave the four checks at range 1 and not at range 0
([`../camp_fire_join_limit`](../camp_fire_join_limit/README.md), not passed).

- **Lasts:** single never-helpers and half-helpers among helpers never fixed in 100,000 trials each (neutral markers:
  78 and 80 times); in both controls they out-grew the markers and fixed far more often.
- **Arises:** a single helper among non-helpers that follow warm camps fixed 902 times in 100,000 trials (marker: 115);
  never in the controls.
- **With invaders arising:** from no helping, mean fuel rose and held to the end of 1,000,000 steps in 100 of 100 runs (registered measure:
  a 50,000-step average of at least 0.25 from step 200,000 on), with
  mutation and 499 immigrant cheaters per run; in each control 0 of 100.
- **Limits:** one cost, one size of world, two invaders; in the lasts trials all helpers bring the same fuel; warmth
  per unit of fuel is set by hand; kinship is not separated from following; not PredPreyGrass.
- **Forecast against outcome:** level 1 was forecast at about 10%; the forecast was much too low.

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
| [RESULTS.md](RESULTS.md) | the results against every registered criterion |
| [world.py](world.py) | the screen's world with tags, saved populations and immigrants |
| [level.py](level.py) | resident populations, trials, the long run |
| [analysis.py](analysis.py) | measures and criteria |
| [run_level.py](run_level.py), [run_all.sh](run_all.sh) | the stages, in order |
| [pilot.py](pilot.py), `data/pilot.json` | the pilot with neutral markers only |
| `data/` | summaries of every stage; `verdict.json` holds every criterion, combination and long run |
| `tests/` | 37 tests, among them the screen's rows reproduced and a dry run of every stage |
