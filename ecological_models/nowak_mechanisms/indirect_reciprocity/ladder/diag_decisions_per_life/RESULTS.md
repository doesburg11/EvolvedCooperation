# Diagnostic: must the protection act often? Results (2026-12-13)

**Verdict: in this model the protection depends on how often behaviour is seen. Helping by reputation was kept in 20 of 20 runs when a neighbour saw at least 5% of the acts, and in 0 of 20 when it saw 2% or less (registered reading: threshold). It was also lost when help
came as one large act per step instead of ten small ones (registered reading: sensitive to fewer, larger acts).** The ladder stays closed; this is a diagnostic, not a rung, and no goal level was tested.

Registered in [PREREGISTRATION.md](PREREGISTRATION.md) before the run. 330 of 330 runs finished (2026-12-13, 18:02 to 18:55). No partial results were looked at, apart from the count of finished runs.

## Seeing acts less often (acts, cost and benefit unchanged)

| Chance that a neighbour sees an act | Kept, true reputations | Kept, shuffled | Mean chance to help the good, late | Reports per birth | Decisions per birth |
| --- | --- | --- | --- | --- | --- |
| 0.5 (as in rung 17a2) | 20/20 | 0/10 | 0.999 | 230 | 66 |
| 0.2 | 20/20 | 0/10 | 0.999 | 99 | 71 |
| 0.1 | 20/20 | 0/10 | 0.999 | 52 | 75 |
| 0.05 | 20/20 | 0/10 | 0.999 | 27 | 77 |
| 0.02 | 0/20 | 0/10 | 0.09 | 0.8 | 16 |
| 0.01 | 0/20 | 0/10 | 0.11 | 0.3 | 15 |
| 0.005 | 0/20 | 0/10 | 0.09 | 0.2 | 15 |
| 0.001 | 0/20 | 0/10 | 0.07 | 0.03 | 15 |

## Fewer, larger acts (same exchange per life on paper, seen with chance 0.5)

| Decisions per step | Kept, true | Kept, shuffled | Late chance to help the good | Decisions per birth | Help wanted but not affordable |
| --- | --- | --- | --- | --- | --- |
| 10 (from the table above) | 20/20 | 0/10 | 0.999 | 66 | 3% |
| 5 | 20/20 | 0/10 | 0.999 | 23 | 9% |
| 2 | 20/20 | 0/10 | 0.998 | 5.5 | 27% |
| 1 | 0/20 | 0/10 | 0.07 | 1.4 | 50% |

All control conditions were met.

## Reading

- **There is a threshold**, between 2% and 5% of acts seen. The values in between were not run.
- **The reports-per-birth numbers do not place it sharply.** They are partly a result: once helping is lost, individuals live shorter lives and give less, so fewer reports arise per birth. The step from 27 to 0.8 therefore mixes
  the setting with its outcome. How many reports per birth are needed was therefore not measured. A lower chance also makes each report less certain to arrive, not only rarer.
- **Few decisions per life can be enough**: about 5.5 per birth (16 reports) still held when acts were seen half the time.
- **Fewer, larger acts do not isolate frequency.** At one act per step half of the wanted help could not be paid.
- **For PredPreyGrass:** consistent with the idea that gifts asked for about 0.3 times per birth were too rare for reputation to protect givers. It does not show that this was the cause: benefit and cost are assumed here, views
  are private and seen by neighbours, and that world differs in many other ways.

## Prediction and outcome

| Predicted | Outcome |
| --- | --- |
| Threshold for seeing acts less often, ~75% | Threshold |
| Fewer, larger acts still hold, ~50% | No: lost at one act per step |
| Leads to level 2 in PredPreyGrass (once cooperation is common, rare defectors are selected out), ~10% | Not tested; no follow-up planned |

## Reproduce

```
.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_decisions_per_life.run
```

Raw output: `data/results.jsonl.gz` (one line per run), `data/verdict.json`.
