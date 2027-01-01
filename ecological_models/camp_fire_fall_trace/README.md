# Camp fire, what a fall of helping is made of

One measurement on the camp fire model ([`../camp_fire_screen`](../camp_fire_screen/README.md),
[`../camp_fire_level_test`](../camp_fire_level_test/README.md) and the follow-ups up to
[`../camp_fire_random_birth_cause`](../camp_fire_random_birth_cause/README.md)). With hunting on the camp's own
ground, newcomers that keep hunting at home and following held fixed at 1 for every predator, helping where newborns
start in a camp drawn at random was neither kept nor lost: the fuel brought kept falling from the bar for kept
(0.25) to the bar for lost (0.15) and rising again, less often with a tenth of the fuel mutations. The test before
could not say why. Its look after the verdict pointed to one reading: a fall is started by a mutant that brings
little fuel and gains among helpers.

This module runs those two settings again with **a record of descent that only watches** (no rule of the world is
new, and a run is the run of the test before for the same seed), and asks two things:

- **A. What is a fall made of?** Do the predators that bring little fuel at the bottom of a fall descend from
  low-fuel lines that appeared after helping last came up (new), or from low-fuel lines that were already there
  (old)?
- **B. Do low-fuel mutants of helpers leave more descendants than newborns whose fuel did not change?** Every
  newborn whose fuel changed gets a twin: a later newborn of about the same moment whose fuel is its mother's. The
  descendants of both are counted 5,000 steps later (about 38 lifetimes), for mutants born while helping was up and
  low fuel was rare.

Two settings are run beside the verdict for question B only: newborns near their mother (where helping was kept),
and a fire that warms a random camp (where helping was lost in every earlier run; the check that the method can see
a large excess).

**Status (2027-01-01): REGISTERED, not yet run.** Registration, with the definitions, the two tests, the readings,
the forecast (NO EXCESS FOUND about 61%, UNDECIDED about 36%) and the Codex review: [PREREG.md](PREREG.md). One
attempt, hard stop after it. This measurement gives no framework level.

Four settings, 720 runs (80 and 200 of 1,000,000 steps in the two judged settings, 40 of 1,000,000 steps with
newborns near their mother, 400 of 20,000 steps with a random fire), on new seeds.

- [`world.py`](world.py): the world of
  [`../camp_fire_random_birth_cause`](../camp_fire_random_birth_cause/world.py) with the record of descent added
  (fuel lines, twins, descendants after a set time, who is there at every row). A test checks that a run is the run
  of that world; on short runs the record is recounted from a full pedigree.
- [`run_trace.py`](run_trace.py): the two stages (the runs; the checks on the runs on file, the two tests, the
  readings and the verdict).
- [`run_all.sh`](run_all.sh): the registered run (the tests first, then both stages).
- [`tests/`](tests/): the world against the world before, the record against a pedigree, the falls, the two tests
  and the verdict rule on made-up runs, the checks on the runs on file, and a dry run of both stages.

```bash
./.conda/bin/python -m pytest -q ecological_models/camp_fire_fall_trace/tests
```
