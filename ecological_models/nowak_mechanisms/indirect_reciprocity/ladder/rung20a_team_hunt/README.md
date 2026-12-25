# Rung 20a: team hunting with choice by standing, at a tuned relatedness

**Status (2026-12-26): stopped before registration.** Inside the band of relatedness where a paper check had predicted
that rare workers could arise only with choice (0.1-0.2), work never rose (no run reached a window mean of 0.5 in 54
pilot runs, any arm). At relatedness about 0.25 it rose in 3 of 6 runs in every arm, both controls included. No level was
tested. Details in [RESULTS.md](RESULTS.md).

## Why this rung

Approved by the user on 2026-12-25 (option 2 after the Allee check in PredPreyGrass
`research_notes/large_gain_aimed_help/README.md`, section 10). That calculation found that, where only teams can catch
large prey, rare workers arise with choice only if relatives are present at about r 0.1-0.2, while at r 0.3 relatives
alone suffice. This rung tests the band in the grid model where helping by reputation reached level 1 (rung 17c).

## What changes from rung 17c / 17i

One ingredient: **team hunting in place of dyadic help** (`model.play_team`). Each round each individual leads a hunt
with probability 1/4. It takes candidates from its occupied neighbouring cells, in random order, up to a team of 4.
- **Choice (arms T, X):** the leader consults standing with probability 0.8 (its own view in T, a random other's in X).
  It turns away a candidate seen in bad standing unless its leniency gene Bg lets it in.
- **No choice (arm NC):** every candidate is accepted.
- **Work and catch:** members work with probability G (the work gene) at a cost of 0.1 from the store. Success has
  probability w⁴ / (w⁴ + 2⁴) for w workers. The catch of 1.0 (10 times the cost) is split equally.
- **Standing:** neighbours of the leader observe each member's work. Turning a candidate away is not observed.

Plus a calibration knob, **dispersal** `pdisp`: each newborn goes to a random empty cell with probability pdisp. With
`team=None` and `pdisp=0` the model is rung 17i's, bit for bit (tested).

## Files

- `model.py`: rung 17i's model with `team` and `pdisp`.
- `team_run.py`: rung 17c's block procedure (start from all shirkers, mutation, immigrants every 200 states) with team
  hunting.
- `calib_kin.py`: relatedness against dispersal, with the work gene neutral (`data/calib_kin.json`).
- `calib_gain.py`: pure worlds, gain (`data/calib_gain.json`).
- `pilot_evolve.py`: the evolving pilots (`data/pilot.json`, `data/pilot2.json`).
- `tests/`: 10 tests.
- `data/codex_review_pilot.txt`: Codex's code check.
