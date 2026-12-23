# Rung 17e: does helping by reputation need a gain to the population?

**Status: APPROVED and RUNNING 2026-12-23 (registered after a disclosed pilot).** See
[`PREREGISTRATION.md`](PREREGISTRATION.md). It reopens the closed indirect-reciprocity ladder for this one test, approved
by the user on 2026-12-23; hard stop after it.

**Pilot (disclosed, 10 runs per arm, not a result):** with the charge, established helping lasted 100,000 states in 6 of
10 runs (10 of 10 without it, same starts and seeds), and from no helping at all it became established in 0 of 10 runs
within 160,000 states (6 of 10 without it). A world of helpers held 95.9 individuals against 96.8 for a world of
defectors (320 against 97 without the charge). Registered claims: C1, under the charge helping is established from none in
at most 20 of 100 runs; C2, the charge lowers how often established helping lasts (paired by start, gap of at least 20
runs). Forecast: both supported about 80%.

**Files:** `model.py` (copy of `../level2_lasts/model.py` with the flag `moved`), `moved_run.py` (run_block),
`pilot_moved.py` and `data/pilot.json` (the pilot), `run_moved.py` and `run_all.sh` (the registered runner, stages partB, seg2, budget, seg3, analyse), `tests/` (28 tests).

**Question.** In the grid model where helping by reputation reached level 1, help is worth 3 times its cost and creates
energy. Rung 17d (stage 32) found that helping needs about that much, but lowering the benefit lowered both the ratio
between helper and receiver and the gain to the population. This test keeps the ratio at 3 and takes the energy an act
creates from random bystanders, so that the population gains (almost) nothing. It asks whether established helping still
lasts (Part 2, primary) and whether helping still arises from none (Part 1). Background: the paper comparison
`PredPreyGrass/research_notes/benefit_needed_vs_found/README.md`.
