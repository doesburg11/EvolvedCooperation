# Rung 19b: chase help on rung 17c's located food

**Status (2026-12-25): stopped before registration.** The evolving pilot failed in two ways:
- 13 of 18 runs died out within 150,000 states;
- in the 5 survivors, helping rose with standing shuffled too (mean help gene 0.54 and 0.60) to values not far from those
  with it intact (0.51-0.88), so the pilot gave no evidence of a dilemma for reputation to solve (descriptive, few runs).

No level was tested. Details are in [RESULTS.md](RESULTS.md).

## Why this rung

Rung 19a's diagnostic found that helping stayed low in the chase world's food economy even with rung 17c's own fixed
help. This rung keeps rung 17c's located food (catches of 8 on cells, stock building up on empty cells). The chase is
applied to the catch each individual takes: the catch is kept with p1 + (p2 − p1) h / hreq, where h is the number of
neighbours that joined at a cost of 0.1 each (at most hreq), and is lost otherwise. Donors with less than 0.1 in hand skip
their turn.

## Files

- `model.py`: rung 19a's model with the located chase (`lchase`, `hreq`); off by default (rung 17c's rule, tested).
- `chase_run.py`: runner (`ch = (p1, p2, hreq[, food])`).
- `calib_gain.py`: gain in pure worlds, 36 settings (`data/calib_gain.json`).
- `pilot_evolve.py`: the evolving pilot (`data/pilot.json`).
- `tests/`: 7 tests.
- `data/codex_review_pilot.txt`: Codex's check of the located chase code.
