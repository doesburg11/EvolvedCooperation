# Rung 19a: results

## Verdict (2026-12-25)

**Stopped before registration: helping did not become established in the pilot.** Entry check 6 asks to let the traits evolve in a few
settings before registering and to see whether cooperation is left. Here it was not: 0 of 27 pilot runs, against 6 of 12 in
a same-harness control with the chase rule off. No pre-registration was written, no registered run was made, and no level
(level 1: cooperation starting rare arises and lasts while defectors keep arising; level 2: once common, defectors do not
pay or spread) was tested. The rung was approved by the user on 2026-12-25 as the next step of the design note.

Prediction vs outcome: the design note gave ~30% that helping arises and lasts in this grid at settings with a gain of
+100% or more. Outcome: it became established in no pilot run (screen not passed).

Code, data and this file: the EvolvedCooperation commit that adds this folder, on `main`.

## 1. Gain in pure worlds (calib_gain.py, 2026-12-25)

Pure helper (G = Bg = 1) and pure defector worlds, 3 seeds each (helpers 9700-9702, defectors 9710-9712), 1,000 states,
mean population from state 501. Output: `data/calib_gain.json`. Run command:
`PYTHONPATH=. .conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help.calib_gain`.

| p1 | p2 | β | helpers | defectors | gain | value per cost |
|---|---|---|---|---|---|---|
| 0.1 | 0.8 | 0.5 | 320 | 95 | +235% | 3.5 |
| 0.1 | 1.0 | 0.5 | 320 | 95 | +235% | 4.5 |
| 0.1 | 0.8 | 0.7 | 320 | 124 | +159% | 4.9 |
| 0.1 | 1.0 | 0.7 | 320 | 124 | +159% | 6.3 |
| 0.2 | 1.0 | 0.7 | 320 | 129 | +148% | 2.8 |
| 0.2 | 0.8 | 0.7 | 261 | 129 | +103% | 2.1 |
| 0.1 | 0.8 | 1.0 | 320 | 183 | +75% | 7.0 |

The other settings are in the JSON file. Helper worlds that reach 320 fill the grid, so their gain is capped. At full
helping, 82% of chases were helped. Value per cost is (p2 − p1) β / p1 by construction (measured within 0.1%). Rung 17c's
grid (b = 3) gave defectors 96.6 and helpers 320 (+231%), so setting (0.1, 0.8, 0.5) matches its economics.

Two earlier versions of the rule were replaced during this calibration, before any evolving run:
- one prey per individual per round left defectors without density regulation (they went extinct);
- help given to a random neighbour wasted 43-49% of helps on neighbours without prey and capped the gain. Helping only a
  neighbour with an unhelped chase fixed this.

## 2. Evolving pilot (pilot_evolve.py) and its control (pilot_control.py), 2026-12-25

From rung 17c's start (no helping, mutation and arriving defectors as in rung 17c), 150,000 states (a quarter of rung 17c's
600,000). "Established" means the 1,000-state mean of G reached 0.9, as in rung 17c. Seeds 9800-9825 (pilot) and 9900-9911
(control) are used by no registered run. Outputs: `data/pilot.json`, `data/pilot_control.txt`.

| rule | setting (p1, p2, β) | standing intact (T): established | shuffled (X): established | mean G, last 5,000 states |
|---|---|---|---|---|
| chase | 0.1, 0.8, 0.5 | 0/6 | 0/3 | 0.0000-0.0013 |
| chase | 0.2, 1.0, 0.7 | 0/6 | 0/3 | 0.0000-0.0005 |
| chase | 0.1, 0.8, 1.0 | 0/6 | 0/3 | 0.0001-0.0006 |
| off (rung 17c's b = 3) | | 6/12 (at states 81,650-140,336) | not run | 0.99-1.00 where established; 0.02-0.14 elsewhere |

Rung 17c's registered run had 68 of 200 runs established by state 150,000 (34%), so the control's 6/12 is in line with it.
Under the chase rule, the mean help gene stayed about 100 times lower than in the control runs where helping did not
establish. One possible reading, a hypothesis not tested here, is that helping is selected against under the chase rule, not merely slow to arise. The pilot used about 1.9 CPU-h.

## 3. Checks for a fault (2026-12-25, after the pilot)

- **Unable to pay.** A helper pays from its store before the round's chases are resolved. In pure helper worlds (seed 9970,
  1,000 states) a helper was unable to pay 0.19-0.24 times per state under the chase rule, against 0.15 with it off, out of
  about 10 acts. That is too small a difference to explain the pilot.
- **Codex review** (gpt-reserve, medium; `data/codex_review_pilot.txt`) of the diff from rung 17i's model. Findings:
  - It found no fault that would penalise helpers. Catches are credited to the chaser, help counts are reset each round and
    resolved after all donors, and deaths come only after play.
  - Its one bug claim (an isolated donor helping individual −1) does not hold. That `else` belongs to `if chase:`, and a
    donor with no neighbours reaches rung 17c's own skip (`if j < 0: … continue`).
  - Its explanation, that the benefit lands on a random neighbour who is often not a helper, applies equally with the chase
    rule off, where helping arose. So it does not tell the two rules apart.
- **Tests:** 25 pass (exit 0), including chase off equals rungs 17i and 17c.

## 4. Open puzzle

Why helping stays so low under the chase rule is not known. Untested possibilities:
- the benefit arrives as a rare, all-or-nothing catch (0.5 with chance 0.7) instead of a sure 0.3, which may weaken the
  lineage advantage of a rare helper cluster;
- the equilibrium income per head is about 1.8 per state in the chase world against about 3.3 in rung 17c's, so a full
  helper's cost of 1.0 per state is a larger share of its income;

A diagnostic would compare, rule on against rule off, the growth of a seeded rare helper cluster with fixed types. It was
not run, because the rung's hard stop applies and further steps need the user's approval.
