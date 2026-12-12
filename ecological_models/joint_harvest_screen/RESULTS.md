# Joint harvest without prey, payoff screen: results

## 1. The registered screen (2026-12-12): NOT PASSED

Registered in [PREREG.md](PREREG.md) (commit be8d101, before the run). Exact calculation, about 5 seconds.

```
.conda/bin/python -m ecological_models.joint_harvest_screen.screen --out ecological_models/joint_harvest_screen/data/screen
```

Raw output: `data/screen/verdict.json` (counts) and `rows.json` (every ecology at every kinship and local competition).

### Verdict

| Criterion | Needed | Result |
| --- | --- | --- |
| Robust ecologies (some effort resists all slackers and loners, with a dilemma, also at neighbouring kinship and cost) | 68 of 1,350 | **0: not passed** |
| Reported: robust ecologies that rare workers also invade at a cost | none set | 0 |

At the judged point itself (kinship 0.2, local competition 0.5), before asking for robustness, 25 of 1,350 ecologies (2%)
qualified. Each failed at a neighbouring cost or kinship.

Number of ecologies that qualify, out of 1,350 (reported, not judged):

| Kinship r | local 0 | local 0.25 | local 0.5 | local 0.75 |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | 0 | 0 |
| 0.05 | 67 | 9 | 0 | 0 |
| 0.1 | 98 | 44 | 0 | 0 |
| 0.15 | 127 | 63 | 17 | 0 |
| **0.2** | 143 | 109 | **25** | 0 |
| 0.25 | 141 | 156 | 75 | 4 |
| 0.3 | 176 | 141 | 88 | 9 |
| 0.5 | 280 | 221 | 156 | 78 |

### Why it failed (after the verdict, not registered; `explore.py`)

- **Joint work often holds, but then mostly without a dilemma.** At the judged point some effort of at least 0.25 resisted
  every invader in 513 ecologies. In 481 of them (94%) no cheater met the definition of a dilemma, as in the easy case; in
  7 cheaters lost by less than the 1% margin; 25 qualified. In the other 837 no such effort held.
- **Where there was a dilemma it was small.** In the 25, the most tempted cheater gained at most 3% of a worker's net
  payoff, and often slacked only slightly. All had 4 to 8 gatherers; none had 2 or 3.
- **The qualifying bands are narrow in cost**, so they miss the robustness rule even with weaker local competition: robust
  ecologies number 0, 3, 0 and 0 at local competition 0, 0.25, 0.5 and 0.75. None of the 3 is invaded by rare workers at
  a cost.
- **Judging only the highest effort that holds did not cause the fail.** Counting any effort gives the same 25, none robust.

The cost steps are coarse (factors of 1.5 to 2.5), so a narrow band between two steps can exist. That is the kind of
setting `restrained_grazing` step 4 found, and the registration was written to exclude it.

### Prediction against outcome

| Prediction | Chance | Outcome |
| --- | --- | --- |
| PASSED | ~25% | no |
| At least one robust setting | ~50% | no (too optimistic) |
| At least one robust setting that rare workers invade at a cost | ~8% | no |
| Reason for a fail: with few workers the easy case, with many kinship too weak | stated | consistent with the breakdown above |

### What it does and does not say

On paper, with kinship around 0.2, half of competition local, equal sharing (up to half by effort) and a fixed group
size, food that takes joint work does not give a robust range (with a quarter local, 3 of 1,350 ecologies do) where cooperation holds although cheating pays. It does not say that joint harvest fails to
emerge: in many ecologies it holds without the registered dilemma, mostly because slacking or leaving does not pay (in
10 of the 481 it does pay, but does not harm the others or the group as registered). Local competition was
assumed, not measured. Not covered: mixtures, drift, choice of partners, memory of who slacked, changing group size, space
and starvation.

**Decision (registered): joint harvest is closed at this level of kinship; no simulation is proposed and the grid is not
retuned.** Adding a mechanism other than kinship would be a new line and needs the user.
