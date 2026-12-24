# Camp fire gate: results

## The short evolving trial (2026-12-24): STOP, line closed

**Verdict: the go rule was not met.** At cost 2.9 the gate kept mean fuel at **0.227** (0.25 needed); at 3.5 helping was
lost with the gate too (0.031). The controls behaved as required (no gate, shuffled gate and random refusal at most 0.15 at
both costs), and no run died out. Hard stop: the line ends here; no registered screen is proposed.

| | |
|---|---|
| Registration and code | [PREREG.md](PREREG.md), [world.py](world.py), [trial.py](trial.py); commit `bb3423f`, pushed before the run |
| Command | `python -m ecological_models.camp_fire_gate.trial run`, then `judge` (24 workers) |
| Run | 2026-12-24, 01:39 to 01:41 CET (2 minutes); all 120 runs present |
| Raw output | `data/trial.jsonl`, `data/rates.json` (phase-2 rates), `data/verdict.json` |
| Partial results | none looked at; one disclosed smoke run before registration (PREREG.md) |
| Deviations | none |

Mean fuel over the second half (6 runs per cell: 3 seeds x 2 starts), with mean strictness in brackets where a gate exists:

| Cost | Gate | Shuffled gate | Random refusal | No gate (crowding) | Camp fire (no gate, no crowding) |
|---|---|---|---|---|---|
| 1.7 | **0.85** (0.69) | 0.12 (0.52) | 0.13 (0.45) | 0.14 | 0.49 |
| 2.3 | **0.41** (0.46) | 0.05 (0.50) | 0.05 (0.51) | 0.03 | 0.38 |
| 2.9 | **0.23** (0.44) | 0.03 (0.50) | 0.02 (0.50) | 0.03 | 0.09 |
| 3.5 | 0.03 (0.44) | 0.02 (0.53) | 0.02 (0.51) | 0.02 | 0.03 |

Bars at 2.9 and 3.5: gate fuel at least 0.25 and strictness at least 0.3 (missed at both: fuel); the other arms at most
0.15 (met at both). Strictness starts at 0.5 in every arm; without a gate it does not change.

Reported, not judged:

| Cost | Arm | Predators | Never-helpers (fuel < 0.05) | Outcasts | Fire size per predator | Joins refused | Judged residents expelled |
|---|---|---|---|---|---|---|---|
| 1.7 | gate | 1,319 | 0.3% | 4.1% | 11.0 | 35% | 6.1% |
| 1.7 | no gate | 1,192 | 42% | 0 | 10.9 | - | - |
| 1.7 | camp fire | 1,467 | 0.7% | 0 | 12.0 | - | - |
| 2.9 | gate | 1,205 | 31% | 3.4% | 10.7 | 40% | 14% |
| 2.9 | shuffled gate | 1,157 | 88% | 1.4% | 10.3 | 78% | 64% |
| 2.9 | no gate | 1,157 | 88% | 0 | 10.4 | - | - |

Per run, fuel with the gate at 2.9: 0.28, 0.32, 0.09 from no helping; 0.15, 0.26, 0.27 from full helping. At 1.7 helping rose
from no helping to 0.86-0.95 in all three gate runs.

### What it shows

- **Within this crowding variant, helping was kept only with the real gate**, consistent with the gate working through
  standing (6 runs per cell, no formal test). At 1.7 to 2.9 mean fuel with the gate was 0.23 to 0.85, while the shuffled gate
  and random refusal lost helping like no gate (0.02 to 0.13); random refusal used the real gate's pooled refusal rates, the
  shuffled gate refused far more often. Helping also arose from no helping with the gate. Fire sizes and outcast shares were
  similar across arms (fire size 10.3 to 11.0; outcasts at most 4.1%), so the gate's fuel does not appear to be simply
  explained by emptier fires.
- **In this trial, adding crowding went with the loss of most of the camp fire's helping** (no gate: 0.14 against 0.49 at
  1.7; 0.03 against 0.38 at 2.3; crowding was the only difference between these two arms). The gate
  mostly made up for what crowding took: against the camp fire as it was, it raised fuel at 1.7 (0.85 against 0.49) and 2.9
  (0.23 against 0.09) but kept helping at the bar of 0.25 only up to the same cost of 2.3. So the band of costs did not widen
  beyond the camp fire's.
- **Strictness was kept only where helping was cheap:** it rose to 0.69 at 1.7, and stayed near or below its start of 0.5 at
  higher costs (0.44), consistent with the weak payoff to strictness worked out in the design note (section 3), not shown.
- **Entry checks:** 5 (strict at least as good as lenient) weakly, at low cost only; 8 (controls lose helping) met in this
  variant, including the matched random refusal.

### Prediction against outcome

| Event | Predicted | Outcome |
|---|---|---|
| Go rule met (design note, before any run) | ~25% | no |
| Go rule met (registration, after the disclosed smoke run) | ~45% | no (0.227 at 2.9, 0.031 at 3.5) |
| Controls lose helping at 2.9 and 3.5 (implied by a GO) | - | yes |

The smoke run (one run, 20,000 steps, fuel 0.62 at 2.9) raised the prediction too much: over 200,000 steps the gate's helping
at 2.9 settled near 0.23.

### Closing decision

The registered go rule was not met: **STOP, the line ends** (hard stop in PREREG.md). Not tested, and not proposed under the
hard stop: a gate without crowding (crowding was added so that strictness could pay, and it cost more helping than the gate
gained back), or a gate at lower costs as a level test. Reopening needs the user's approval.

## Review after the run

Codex (gpt-reserve, medium, 2026-12-24) checked the write-up against `data/verdict.json`: the numbers match and the STOP
follows the registered rule. Fixed after its points: causal wording hedged ("helping was kept only with the real gate,
consistent with ..."; "adding crowding went with ..."; "does not appear to be simply explained by emptier fires"), outcasts
"at most 4.1%", mean fuel instead of "of full helping", the random-refusal rates stated, the same hedges on the site.
