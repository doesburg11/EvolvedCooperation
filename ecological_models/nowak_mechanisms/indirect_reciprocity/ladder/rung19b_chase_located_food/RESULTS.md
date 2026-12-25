# Rung 19b: results

## Closing decision (2026-12-25)

The user closed the chase design after both grid steps (rungs 19a and 19b) stopped at their pilots. No further rung of this
design is planned, and reopening needs the user's approval. The reasons are in PredPreyGrass
`research_notes/design_with_paying_refusal/README.md`.

## Verdict (2026-12-25)

**Stopped before registration: the pilot failed in two ways.**
- 13 of 18 runs died out within 150,000 states.
- In the 5 that survived, the mean help gene rose well above zero with standing shuffled too (0.54 and 0.60, 2 runs), not
  far from the values with standing intact (0.51, 0.67, 0.88; 3 runs). This is descriptive; with so few survivors it does
  not measure a difference. No run reached the established bar (1,000-state mean of G of 0.9).

A level test needs a world that persists reliably and a shuffled control that loses helping. Neither was in view, so the
rung was not registered.
No level was tested: level 1 (cooperation starting rare arises and lasts while defectors keep arising) and level 2 (once
common, defectors do not pay or spread). The rung was asked for by the user on 2026-12-25 after rung 19a's diagnostic.

Prediction vs outcome:
- Proposal: the pilot shows helping established in some runs ~35%. Outcome: none established, and most runs died out.
- Before the pilot: at setting A, established in at least 1 of 6 standing runs ~45%; at setting B ~25%. Outcome: 0 of 6
  at both.

## 1. The rule (model.py, `lchase`)

Rung 17c's food is kept: catches of 8 fall on random cells (kept only on a cell with stock 0, otherwise lost), and each
individual takes its cell's stock. Under the located chase:
- **The catch is held.** It is in the individual's store during play.
- **Help joins a held catch.** Each donor turn joins a neighbour's held catch that has room (at most hreq helpers), at a
  cost of c / k = 0.1, with no direct benefit.
- **The chase is resolved after play.** The catch is kept with chance p1 + (p2 − p1) h / hreq, where h is the number of
  helpers that joined. Otherwise its 8 units are removed from the store. If the holder spent part of it helping, its energy
  is clipped at 0, the shortfall is recorded (mv column 9), and it starves.
- **Value of a help:** (p2 − p1) × 8 / (hreq × 0.1) times its cost.

With the rule off, the model is rung 17c's (tested against rungs 17i and 17c).

**Two changes made during calibration, before any evolving run:**
1. *First version: the catch was not in the store during play.* A catch of 8 pays for exactly two births (4 each), so
   survivors carry no energy. Every donor's store was 0 and no help was ever paid. Fixed by holding the catch during play,
   as rung 17c's store does.
2. *Second version: unable donors were judged.* About as many help attempts ended "unable" (no energy in hand) as
   succeeded (0.6-1 per help, against about 0.02 in rung 17c). Under the inherited rule an unable donor is judged as having
   refused. Fixed by having a donor with less than c / k in hand skip its turn: no act and no observation. The skip
   depends on the store, not on the genes.

## 2. Calibration (calib_gain.py, data/calib_gain.json)

Pure helper (G = Bg = 1) and pure defector worlds, 3 seeds each (helpers 9700-9702, defectors 9710-9712), 1,000 states,
mean population from state 501, 36 settings. A selection of the final version:

| p1 | p2 | hreq | food F | helpers | defectors | gain | value per cost |
|---|---|---|---|---|---|---|---|
| 0.4 | 0.9 | 8 | 1,280 | 272 | 75 | +262% | 5 |
| 0.4 | 1.0 | 8 | 1,280 | 319 | 75 | +325% | 6 |
| 0.4 | 0.7 | 8 | 1,600 | 215 | 90 | +139% | 3 |
| 0.4 | 0.7 | 8 | 1,280 | 170 | 75 | +127% | 3 |
| 0.5 | 1.0 | 8 | 960 | 230 | 102 | +125% | 5 |
| 0.5 | 0.8 | 8 | 960 | 162 | 102 | +59% | 3 |
| 0.35 | 0.65 | 8 | 1,600 | 184 | extinct | | 3 |

Settings with p1 0.3 or below left the defectors extinct at every food level tried. The pilot used setting A (0.4, 0.9,
8, 1,280), the gain nearest rung 17c's +231%, and setting B (0.4, 0.7, 8, 1,600), help worth 3 times its cost as in rung
17c. Both were chosen before the pilot.

## 3. Pilot (pilot_evolve.py, data/pilot.json)

From rung 17c's start (no helping), mutation and arriving defectors as in rung 17c, 150,000 states. 6 standing (T) and 3
shuffled (X) runs per setting, seeds 9500-9505 and 9510-9515 (the shuffled runs reuse each setting's first three seeds
with the other arm), 0.36 CPU-h. The chase-off control is rung 19a's (helping established in
6 of 12 runs, same off path, tested).

| setting | arm | runs | died out (at state) | survivors: mean G, last 5,000 states | survivors: population |
|---|---|---|---|---|---|
| A | T | 6 | 4 (1,851-6,983) | 0.51, 0.88 | 227, 268 |
| A | X | 3 | 2 (1,173, 11,727) | 0.54 | 226 |
| B | T | 6 | 5 (1,518-124,964) | 0.67 | 198 |
| B | X | 3 | 2 (59,104, 95,307) | 0.60 | 194 |

**Readings, plausible but untested:**
- **Extinctions.** The world is fragile from the defectors' start. An individual whose catch escapes, or that gets none,
  has almost nothing carried over and starves. Pure defector worlds averaged 75-90 over 1,000 states but are not safe over
  150,000.
- **Helping without reputation.** Help rising to about 0.5-0.6 in the two shuffled survivors is consistent with helping being
  nearly neutral to the helper, with mutation spreading the gene, perhaps with some help to relatives nearby. One possible
  reason is that births are limited by free space, so a help's cost rarely costs a birth. Then there is no dilemma for
  standing to solve. This was not measured.

## 4. Checks

- **Tests:** 7 pass (exit 0). They cover: rule off equals rungs 17i and 17c; helps join held catches only; full-help and
  unhelped catch rates; no unable donors; lost energy of 8 per escaped catch; refused settings; reproducibility.
- **Codex review** (gpt-reserve, medium; `data/codex_review_pilot.txt`) of the diff from rung 19a's model:
  - It found no accounting or indexing bug: the escaped catch is removed once, the counts and the chance formula are right,
    and the skip rule does not make helping free.
  - Its open point, whether donors are charged, is settled by the inherited share code: every help takes c / k from the
    store and c from net, whatever the benefit path.

## 5. What this means

In this pilot, a chase on located food did not give a world that reliably persists, nor evidence of a dilemma, at the two
settings tried.
Making it persist would mean more carried energy or smaller catches. Making helping costly would mean a birth limit by
energy rather than space. Each is a further design change, and the rung's one attempt is used.
