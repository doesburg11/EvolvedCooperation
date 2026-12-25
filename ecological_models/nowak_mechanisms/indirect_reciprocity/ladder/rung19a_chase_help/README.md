# Rung 19a: help with a neighbour's chase of passing prey

**Status (2026-12-25): stopped before registration.** In the pilot that entry check 6 requires, helping did not become established
from no helping: it was established in 0 of 18 runs with standing intact and 0 of 9 with standing shuffled, at three chase settings, over
150,000 states. The same harness with the chase rule switched off (rung 17c's fixed b = 3) gave established helping in 6 of 12 runs. No
registered run was made, and no level was tested. Details are in [RESULTS.md](RESULTS.md).

**Diagnostic (2026-12-25):** rung 17c's own fixed help (b = 3) placed in the chase world's food economy also never became
established (0 of 12 runs), and neither did the chase rule with sure catches (0 of 11). So in these small comparisons the suppression
went with the food economy (prey met by random living individuals, little food stored on empty cells); changing the way of
helping did not rescue it (RESULTS.md section 5).

## Question

This rung tests the design in PredPreyGrass `research_notes/design_with_paying_refusal` in the grid model where helping by
reputation is known to arise and last (rung 17c: 177 of 200 runs from no helping). The fixed value of help (b = 3, c = 1)
is replaced by a chase rule, so that the value of help comes from the ecology's rules, not from a fixed b.

## The chase rule (model.py)

- In each of the k = 10 rounds of a state, `prey` = 320 prey pass, and each is met by a random living individual (so the
  number of chases per head falls as the population grows).
- Each donor picks a random neighbour that still has a chase without a helper (`pick_chaser`). If it has neighbours but
  none with such a chase, its turn is skipped.
- A donor that helps pays c / k = 0.1 from its store and gives nothing directly. Its help joins one of the neighbour's
  chases, which is then caught with chance p2 instead of p1.
- After all donors have acted, each chase is resolved: a catch adds pv to the catcher's store, and uncaught prey are lost.
  The remaining base food is one catch of 8 per state.
- With pv = β / (k p1), help is worth (p2 − p1) β / p1 times its cost whether helping is rare or common. This ratio is
  still set by the rule's settings, not measured from an ecology.

Everything else (genes G and Bg, standing, shuffled control, mutation, arriving defectors) is rung 17c's.

## Files

- `model.py`: rung 17i's model with the chase rule added (off by default, in which case it is rung 17c's rule: tested).
- `chase_run.py`: runner functions (from rung 17i's `refuse_run.py`).
- `calib_gain.py`: gain in pure worlds, 18 settings (`data/calib_gain.json`).
- `pilot_evolve.py`: the evolving pilot (`data/pilot.json`).
- `pilot_control.py`: the same harness with the chase rule off (`data/pilot_control.txt`).
- `diag_variants.py`, `diag_cell_prey.py`: the diagnostic (`data/diag_variants.json`, `data/diag_cell_prey.txt`, `data/codex_review_diag.txt`).
- `run_chase.py`, `run_all.sh`: the registered runner, prepared but **never run**, since the pilot stopped the rung.
- `tests/`: 29 tests (chase off equals rungs 17i and 17c; counts; no-gain case; runner gates).
- `data/codex_review_pilot.txt`: Codex's check of the chase code after the pilot.
