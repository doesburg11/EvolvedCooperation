# Food calls: results

## 1. Registered screen (2026-12-13): not passed, line closed

**In short.** In one of the eight settings taken from the paper (the smaller, fastest-moving patch), calling lasted as a small
minority: the average calling rate settled near 6%, also when the population started without callers. It did not
stay common: a population in which everybody called lost almost all calling, and single never-callers and
half-callers spread. So **level 2** (once calling is common, rare cheaters are selected out) is **not met**. The
**screen is not passed**, for two reasons: one of the paper's patterns was found in too few settings (a lead of
callers that clearly peaks above two callers: 2 of 8 settings, 6 needed), and with newborns at the parent's place the control did not
lose calling in enough seeds (13 of 20, 15 needed). Level 1 (a rare caller takes over more often than a neutral
mutant, and more often than cheaters take over) was not tested.

| | |
| --- | --- |
| Pre-registration and code | [PREREG.md](PREREG.md), [model.py](model.py), [run.py](run.py); commit `ea28947`, pushed before the run |
| Command | `./.conda/bin/python -m ecological_models.food_calls.run` (systemd unit `food-calls-run`, 10 workers) |
| Run | 2026-12-13, 22:00 to 23:36 (96 minutes); all 14,500 registered tasks present |
| Raw output | `data/results.jsonl.gz`, `data/verdict_a.json`, `data/verdict.json`, `data/run.log` |
| Partial results | Not looked at during the run; only the number of finished tasks |
| Deviations from the registration | None |

### Part A: the paper's patterns (3 of 4 met: not rebuilt)

| Pattern | Outcome | Verdict |
| --- | --- | --- |
| P1 callers ahead only above a threshold number (registered test: a peak of at least 0.05, not at n = 2, clearly above a(2)) | 2 of 8 settings (6 needed) | **Not met** |
| P2 the lead shrinks with many callers | 8 of 8 settings (6 needed) | Met |
| P3 a stable mixture | One setting (R = 0.05, T = 1), from the start of 64 callers only: 18 of 20 seeds, median 28 callers | Met |
| P4 callers lost in both outside settings | 20 of 20 seeds in each setting and from each start | Met |

Relative advantage of callers, a(n), by the number of callers among 512 (no cost). Bold: the peak.

| R | T | n = 2 | 4 | 8 | 16 | 32 | 64 | 128 | 256 | P1 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.05 | 1 | 0.215 | **0.396** | 0.336 | 0.181 | 0.080 | 0.022 | 0.006 | 0.000 | yes |
| 0.05 | 2 | 0.239 | **0.391** | 0.272 | 0.120 | 0.040 | 0.010 | 0.004 | 0.003 | yes |
| 0.05 | 4 | **0.368** | 0.334 | 0.166 | 0.057 | 0.009 | -0.001 | 0.002 | 0.002 | no |
| 0.05 | 8 | **0.320** | 0.216 | 0.101 | 0.027 | 0.000 | 0.001 | -0.002 | 0.001 | no |
| 0.10 | 1 | 0.107 | **0.114** | 0.039 | 0.009 | 0.003 | 0.000 | -0.001 | 0.000 | no |
| 0.10 | 2 | **0.135** | 0.085 | 0.020 | 0.001 | 0.000 | 0.000 | 0.000 | 0.000 | no |
| 0.10 | 4 | **0.101** | 0.047 | 0.007 | 0.002 | -0.002 | -0.001 | -0.001 | 0.000 | no |
| 0.10 | 8 | **0.080** | 0.024 | 0.004 | 0.000 | -0.001 | 0.000 | 0.000 | 0.000 | no |

In five settings the peak was at two callers, and in a sixth (R = 0.10, T = 1) it was not clearly above a(2). Beyond
the registered test: with two callers the lead was already above 0 in all eight settings (intervals in
`verdict_a.json`), so no number of callers was seen below which callers were behind. One plausible explanation is the dense population chosen here (512 foragers, hearing range 3R); the paper's text does not give
these values for its reduced model.

Two fixed types, generations 241 to 300, 20 seeds. In every setting not listed, callers were lost in all 20 seeds.

| R | T | Cost | Start | Seeds keeping at least 8 callers | Seeds that lost callers | Median number |
| --- | --- | --- | --- | --- | --- | --- |
| 0.05 | 1 | 0.05 | 8 | 19 | 1 | 41.7 |
| 0.05 | 1 | 0.05 | 64 | 20 | 0 | 43.0 |
| 0.05 | 1 | 0.10 | 8 | 14 | 6 | 22.1 |
| 0.05 | 1 | 0.10 | 64 | 18 | 2 | 28.1 |
| 0.05 | 2 | 0.05 | 8 | 13 | 7 | 20.8 |
| 0.05 | 2 | 0.05 | 64 | 15 | 5 | 25.6 |
| 0.05 | 2 | 0.10 | 8 | 6 | 13 | 0 |
| 0.05 | 2 | 0.10 | 64 | 5 | 14 | 0 |
| 0.05 | 4 | 0.05 | 64 | 2 | 18 | 0 |

- Reported without a bar: at R = 0.05, T = 1 and k = 0.10, the number kept (28) lies where a(n) falls to the cost
  (between 16 and 32 callers).
- The cost mattered more than the paper reports: doubling it cut the number kept from about 42 to between 22 and
  28, and at T = 2 from a mixture to loss in most seeds.
- The peak was smaller at T = 8 than at T = 1 for both patch sizes, the direction the paper's equation 17 gives.
- Calling helps everybody: at R = 0.05, T = 1, never-callers took up 1.2 times the no-call amount with 2 callers
  and 16 times with 32.

**Setting for Part B, by the registered rule:** no setting kept callers from the start of 8 (14 seeds, 15 needed),
so the start of 64 decided: R = 0.05, T = 1.

### Part B: the project's tests (R = 0.05, T = 1, cost 0.10)

| Criterion | Outcome | Verdict |
| --- | --- | --- |
| Kept | 18 of 20 seeds with mean q at least 0.05 (15 needed); median 0.062, control 0.010 | Met, as a minority |
| Control loses calling, newborns at random | 15 of 20 seeds (15 needed) | Met, exactly at the bar |
| Control loses calling, newborns at the parent's place | 13 of 20 seeds (15 needed) | **Not met** |
| Cheating pays when all call | g = 0.119 [0.108, 0.130] | Met |
| Cheating pays at the level reached, newborns at random | g = 0.019 [-0.005, 0.039] | **Not met** (interval includes 0) |
| Cheating pays at the level reached, newborns at the parent's place | g = 0.035 [0.012, 0.058] | Met |
| More food, after the cost | 14.2 times that with none calling [12.5, 16.0] | Met |
| Level 2a, single cheaters selected out | They spread instead (next table); both placements valid | **Not met**, both placements |
| Level 2b, calling stays common | 0 of 20 seeds in both placements | **Not met**, both placements |
| Control, the same cheaters spread | p below 1e-12 in all four tests | Met, both placements |
| **Level 2** | | **Not met**, both placements |
| Rises from zero (descriptive) | 15 of 20 seeds (15 needed), median 0.059; control low in 20 of 20 | Met, exactly at the bar |
| Single caller (descriptive) | Survives more often than the neutral line, both placements (p below 1e-31) | Yes |

Lines still alive after 100 generations, out of 2,000 single mutants (in brackets: taken over):

| Mutant and residents | Newborns at random | At the parent's place |
| --- | --- | --- |
| Never-caller among callers | 326 (7) | 340 (3) |
| Half-caller among callers | 199 (4) | 204 (7) |
| Marked caller among callers (neutral) | 30 (0) | 37 (0) |
| Never-caller among callers, control | 168 (122) | 166 (109) |
| Half-caller among callers, control | 92 (9) | 79 (8) |
| Marked caller among callers, control (neutral) | 14 (0) | 13 (0) |
| Caller among never-callers | 163 (0) | 168 (0) |
| Marked never-caller among never-callers (neutral) | 17 (0) | 18 (0) |

Average calling rate over the last 100 of 600 generations, 20 seeds:

| Arm | Calls | Newborns | Start | Median | Lowest | Highest |
| --- | --- | --- | --- | --- | --- | --- |
| E1 | real | at random | all call | 0.062 | 0.039 | 0.427 |
| E2 | random place | at random | all call | 0.010 | 0.002 | 0.901 |
| E3 | real | parent's place | all call | 0.065 | 0.025 | 0.082 |
| E4 | random place | parent's place | all call | 0.014 | 0.001 | 0.922 |
| E5 | real | at random | none call | 0.059 | 0.039 | 0.070 |
| E6 | random place | at random | none call | 0.005 | 0.001 | 0.023 |

### What this suggests

- The outcome is consistent with the paper's main result, a small and fairly fixed number of callers. Calling paid
  when callers were rare (g = -0.149 [-0.172, -0.126]: never-calling cost about 15%) and did not pay when all
  called. Both directions lead to a mixture.
- A mixture is not level 2. Here the cheaters are the large majority, and callers last because they are few.
- With newborns at random, no clear gain from cheating was found at the level reached. With newborns at the
  parent's place a small gain was measured although calling lasted; this was not followed up.
- "More food" holds because food in this model is never used up. It need not hold where food runs out.

### Why the control kept calling in some seeds (unregistered look at the stored series)

Five seeds of E2 and seven of E4 had an average calling rate of 0.05 or more over the last 100 generations. All
started at a calling rate of 1 and had come down, many to a plateau near 0.5 (half-callers); some were still falling
in that window, and one (E4, seed 5) was close to 0 at generation 600. From a start without callers the
control stayed low in 20 of 20 seeds. This is consistent with a slow decline, which the registration named as one
possible reason, but a remaining benefit of calling in the control was not ruled out. The verdict stays "not met".

### Prediction against outcome

| Prediction | Chance given | Outcome |
| --- | --- | --- |
| All four patterns of Part A | 35% | No (3 of 4) |
| Screen passes | 28% | No |
| Calling kept in Part B, as a minority | 70% | Yes |
| Level 2, newborns at random / at the parent's place | 3% / 6% | No / no |
| Level 2 with a dilemma | 2% | No |
| Calling rises from zero | 25% | Yes (at the bar) |
| A single caller's line survives more often than a neutral one | 3% | Yes, clearly |
| Not calling pays when all call | 90% | Yes |
| Not calling pays at the level reached (newborns at random) | 15% | No |
| More food at the level reached, after the cost | 75% | Yes |

The 3% was badly wrong. It rested on the paper's threshold number, but in this version even two callers were ahead.

### How far this is from the paper

Rebuilt after the paper, not a replication. Chosen here because the paper's text does not give them: speed, hearing
range, turning noise, time step, generation length and population size of the reduced model. Changed: the cost is a
share of the caller's own intake instead of a fixed amount; at most 32 callers are heard per step; evolution runs in
the reduced model instead of the turbulent food field; in Part B the calling rate evolves by degrees. The failure
of P1 may come from these choices and does not count against the paper.

### Second opinion

Codex (gpt-6.1-sol, medium) reviewed the pre-registration and code in three passes before the run; its findings and
the changes are listed at the end of [PREREG.md](PREREG.md). A check of this file against the data found two wrong
descriptions (why P1 failed; window averages called end values), both corrected; no number or verdict changed.

### Decision

Hard stop as registered: no second round and no tuning. Anything further needs the user's approval.
