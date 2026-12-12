# Joint harvest with the option to leave a slacker: results

## 1. The registered screen (2026-12-12): NOT PASSED

Registered in [PREREG.md](PREREG.md) (commit e70dc92, before the run). Run 21:28 to 22:06 with 8 workers, complete.

```
.conda/bin/python -m ecological_models.joint_harvest_partner_choice.screen --out ecological_models/joint_harvest_partner_choice/data/screen --workers 8
```

Raw output: `data/screen/verdict.json` (counts) and `rows.json` (every ecology and variant).

### Verdict

| Criterion | Needed | Result |
| --- | --- | --- |
| Robust ecologies: GOOD in all 8 variants, also at both neighbouring costs | 65 of 1,296 | **0: not passed** |
| Reported: the same for spread from rare | none set | 0 |

1,044 ecologies posed a dilemma at the best effort and were simulated. GOOD means: effort is lost without leaving, kept with
it, at most 10% slackers, and every tempting slacker earns less than the workers.

| Variant (mutation rate, size, other income) | Lost without leaving | of those: effort kept with leaving | GOOD | Spreads from rare |
| --- | --- | --- | --- | --- |
| 0.01, small steps, 0 | 324 | 111 | 98 | 15 |
| 0.01, small steps, 0.5 | 346 | 130 | 42 | 3 |
| 0.01, any level, 0 | 360 | 169 | 108 | 6 |
| 0.01, any level, 0.5 | 410 | 127 | 18 | 19 |
| 0.003, small steps, 0 | 324 | 131 | 107 | 3 |
| 0.003, small steps, 0.5 | 324 | 113 | 83 | 20 |
| 0.003, any level, 0 | 360 | 188 | 152 | 1 |
| 0.003, any level, 0.5 | 360 | 154 | 73 | 41 |

### Why it failed (after the verdict, not registered; `explore.py`)

- **Leaving can work in this model, but not robustly.** 164 ecologies were GOOD in at least one variant, 9 in all eight. None
  of the 9 also had both neighbouring costs GOOD in all eight.
- **The grid's edge matters a little.** 8 of the 9 are at the highest cost (0.35), which by the registered rule can never be
  robust. Had one neighbour been enough there, 1 ecology would have counted, still far from 65.
- **It is concentrated in one corner.** All 9 have the least sharp harvest (k = 2, h = 1), no income from foraging alone and
  a search for a new partner that takes time (`find` 0.3 or 0.1). GOOD was more frequent with longer lives: 110, 227 and 344
  cases at 10, 30 and 100 rounds, out of about 930 to 940 each in which effort was lost without leaving.
- **In most simulated ecologies the control lost too little:** without leaving, effort fell by less than the registered 0.25
  in 634 to 720 of the 1,044, depending on the variant.
- **Whether fading choosiness explains the fail is unresolved.** Among ecologies where effort was lost without leaving, the
  mean demand over the judged period (it starts at the best effort) was 0.67 to 0.88 of the best where leaving kept effort,
  and 0.42 to 0.60 where it did not. Under small steps without other income, demand fell below half its start in 119 of the
  213 (mutation 0.01) and 119 of the 193 (0.003) ecologies that were not kept. That does not show which came first. Small steps
  were not uniformly worse: they gave fewer GOOD ecologies than large ones in two of four comparisons and more in the other
  two (98 against 108, 107 against 152, 42 against 18, 83 against 73).
- **Weaker selection hurts.** With other income of 0.5, GOOD is less frequent in all four comparisons.
- **Spread from rare is scarce:** at most 41 ecologies in any variant, none robust in cost even within one variant.

### Prediction against outcome

| Prediction | Chance | Outcome |
| --- | --- | --- |
| PASSED | ~12% | no |
| At least one robust setting | ~30% | no |
| GOOD somewhere under mutation to any level | ~65% | yes |
| GOOD somewhere under small steps | ~35% | yes |
| A robust setting that also spreads from rare | ~12% | no |
| Reason for a fail: choosiness fades under small steps | stated | unresolved (small steps not uniformly worse) |

### What it does and does not say

On paper, the option to leave a slacker can keep joint work going against slackers that keep arising, in a minority of
settings. The nine that held in every variant have costly work, a gradual harvest, nothing to live on alone and a search that
takes time. The result depends on the cost of work, the mutation and the strength of selection, so it missed the bar. Not covered: chance events in a finite population,
reputation, efforts that respond to the partner, groups above two, space and starvation.

**Decision (registered): joint harvest with leaving is closed; no simulation is proposed and the grid is not retuned.** The 9
ecologies are not candidates: they were found after the fact and fail the registered rule.
