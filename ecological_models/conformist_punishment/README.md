# Majority copying on top of punishment

**Status (2027-01-01): pre-registered, not run.** Waiting for the user's go-ahead. An exception to the stop on new cooperation
lines, for this one test.

**Question.** In a grass commons, punishment alone narrowly failed to keep cheaters out. Does it succeed when some individuals always copy what most
of their group does? Cooperation is common at the start; whether it arises is assumed, not tested.

**Model.** Step 2 of [`altruistic_punishment`](../altruistic_punishment/README.md), with 30% of the places in every group held by majority copiers. The main
control gives the same places to copiers of a random group member. [`PREREG.md`](PREREG.md) has the rules, tests and predictions; the papers behind
it are discussed in [the paper note](https://github.com/doesburg11/PredPreyGrass/blob/main/research_notes/conformity_and_cooperation/README.md).

**Files.** `model.py` (the world), `run.py` (the registered run and verdict), `pilot.py` (pilot and timing before registration), `tests/`.
