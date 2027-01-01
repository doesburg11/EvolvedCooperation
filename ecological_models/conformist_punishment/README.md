# Majority copying on top of punishment

**Status (2027-01-01): PASSED, level 2, with a dilemma; arises: assumed, not tested.** **Line closed by the user the same day.** An exception to the stop on new
cooperation lines, for this one test.

- With punishment and majority copying, cooperation held in 60 of 60 runs (45 needed; random copying 34, mechanism off 0). Single cheaters
  never took over (0 against 47 and 53 takeovers by neutral markers).
- **It looks like habit.** Cooperation also held in 60 of 60 runs without punishment, and when cheating brought no gain. From all defectors the bar was met in 0 of
  60 runs. Majority copying kept in place what was common at the start.

Follow-up in which cooperation has to arise first: [`conformity_after_cooperation`](../conformity_after_cooperation/README.md) (level 1).

Details: [`RESULTS.md`](RESULTS.md).

**Question.** In a grass commons, punishment alone narrowly failed to keep cheaters out. Does it succeed when some individuals always copy what most
of their group does? Cooperation is common at the start; whether it arises is assumed, not tested.

**Model.** Step 2 of [`altruistic_punishment`](../altruistic_punishment/README.md), with 30% of the places in every group held by majority copiers. The main
control gives the same places to copiers of a random group member. [`PREREG.md`](PREREG.md) has the rules, tests and predictions; the papers behind
it are discussed in [the paper note](https://github.com/doesburg11/PredPreyGrass/blob/main/research_notes/conformity_and_cooperation/README.md).

**Files.** `model.py` (the world), `run.py` (the registered run and verdict), `pilot.py` (pilot and timing before registration), `tests/`.
