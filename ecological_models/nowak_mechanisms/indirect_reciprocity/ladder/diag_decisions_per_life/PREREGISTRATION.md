# Diagnostic: must the protection act often? Pre-registration (2026-12-13)

**Status: registered 2026-12-13, before any run except unit tests and a timing run whose outcome was not printed.** Approved by the user on 2026-12-13 ("go ahead with 1 and 2"). The
indirect-reciprocity ladder stays closed; this explains earlier results and is not a new rung.

## Goal, why, chance, where

- **Goal:** know what an ecology must offer before trying again for level 2 (once cooperation is common, rare defectors are selected out). No goal level is tested here.
- **Why:** helping by reputation held in 100 of 100 runs in rung 17a2, with about 70 decisions to help per life. In the gift world of PredPreyGrass (`rescue_gift_simulation`) a predator
  was asked about 0.3 times per birth and non-givers won. The two worlds differ in many ways; here one thing is changed inside the model that held.
- **Chance:** a threshold by the rule below ~75% for seeing acts less often; fewer but larger acts still hold ~50%. That this leads to level 2 in PredPreyGrass ~10%.
- **Where:** `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/diag_decisions_per_life`, using the model and constants of `rung17a2_random_placement` unchanged
  (imported, not copied).

## A limit found while designing

The proposal to the user was to lower the number of decisions from about 70 per life to below 1, with the same benefit per life. That cannot be done in this model below about 7: one act would
then cost more than individuals have in store, and stores lose half their content per step. So the question is split:

1. **Seen (judged):** the chance `o` that a neighbour sees an act is lowered. Acts, costs, benefits and stores are untouched; only how often behaviour becomes known changes. This is the closer match to
   "refusals were rarely seen".
2. **Fewer, larger acts (reported with its own reading):** `k`, the decisions per step, is lowered while each act costs c/k and gives b/k, so the exchange per life stays the same on paper. Runs from about 70 to 7 per life.

## Runs

Rung 17a2's setting: evolving chances to help those seen as good (g) and as bad (b), mutation 0.001, b/c 3 assumed, 2,000 places, 4,000 steps, start 80% conditional helpers, 10% unconditional, 10% defectors.

| Test | Values | Runs per value |
| --- | --- | --- |
| Seen: `o` (k = 10) | 0.5 (as in 17a2), 0.2, 0.1, 0.05, 0.02, 0.01, 0.005, 0.001 | 20 with true, 10 with shuffled reputations |
| Fewer acts: `k` (o = 0.5) | 5, 2, 1 | 20 with true, 10 with shuffled |

Seeds 7000 to 7019 (shuffled 7000 to 7009), the same at every value.

**Measured frequency:** reports per birth = observations of acts by neighbours / births, over the whole run. One act seen by three neighbours is three reports.

## Reading, fixed in advance

**Kept** in a run: rung 17a2's endpoints, mean g at least 0.8 at step 1,000 and on average over steps 3,001 to 4,000. An extinct run is not kept.

A value **holds** if kept in at least 16 of 20 true runs, **fails** if in at most 4, and is **between** otherwise.

- **Seen:** *threshold* if o = 0.5 holds and some lower value fails, with every value above the first failure either holding or between and every value below it failing. Its place is given as the reports per birth at the lowest
  value that holds before that failure, and at the first failure. *No threshold* if every value holds. *Unclear* otherwise, also if o = 0.5 does not hold (then rung 17a2 was not reproduced).
- **Fewer, larger acts:** *also holds* if all three values hold; *sensitive to fewer, larger acts* if k = 1 fails; *unclear* otherwise. This does not isolate frequency: larger acts also vary more, can be
  unaffordable (reported), and leave fewer recipients and reputation updates per life.
- **Control:** at most 2 of 10 shuffled runs kept at every value. If any value of a test breaks this, that test is *invalid*.

**Reported:** mean g and b, population, reports per birth, decisions per birth.

## What it cannot show

Benefit and cost are assumed (3 to 1). Views are private and seen by neighbours only, while in the gift world standing was public, so the threshold cannot be copied as a number to PredPreyGrass; it
shows whether there is one and roughly where in this model. Newborns start as seen in good standing by all, as in the personal variant of the gift world. A lower `o` gives both fewer and less certain reports per act.

## Run

One batch, no interim look, about 45 minutes on 28 workers, through `systemd-run` with `RuntimeMaxSec=28800`. No other values or seeds afterwards.

```
.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_decisions_per_life.run
```
