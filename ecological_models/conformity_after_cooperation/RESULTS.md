# Can cooperation arise from nothing and then be kept by copying the majority? Results

**Verdict (2027-01-01): PASSED. Level 1 (cooperation starting rare spreads, and lasts while cheaters keep arising), with a dilemma**, against
defectors (D) and half over-grazers (H), in one setting of one simple model outside PredPreyGrass. All registered criteria were met.

**How to read it.**
- **Two things in turn.** From all cheaters, cheating first came down part of the way. Majority copiers then spread and cheating fell to about 2%. Where majority copying
  could not arise it stayed at 37-38% (with punishment) or higher (without).
- **"Lasts" still looks like habit.** A defector was *not* shown to be kept out more strongly than a harmless newcomer that earns what everybody earns. Majority
  copying keeps out what is rare.
- **Punishment was not shown to be needed in the long run.** Without it, 44 of 60 runs held, one short of the bar; 58 of 60 were at or below it in the last window. But without punishment a
  single punisher or contributor did not spread from rare.
- **The pilots had shown nearly all of this.** The run confirms them with more runs and new seeds. It is not independent evidence from another world.

Rules, tests, pilots and predictions: [`PREREG.md`](PREREG.md). One attempt, as registered.

## Run

- Code: commit `db3af9e` (registration, pushed before the run; 17 tests passed).
- Command: `systemd-run --user --unit=cac-main ... .conda/bin/python -u -m ecological_models.conformity_after_cooperation.run --out
  ecological_models/conformity_after_cooperation/data/main`, 28 processes.
- 2027-01-01, 22:41 to 23:11 CET (29 minutes, 13.6 CPU-hours; 11.7 in the trials, budget 60). Python 3.11.13, NumPy 2.3.3, Numba 0.68.1.
- Raw output: `data/main/` (`series.npz`, `runs.csv`, `trials.jsonl`, `long.json`, `trials.json`, `verdict.json`, `meta.json`). Nobody looked at partial results.
- Check afterwards: counts and growth were recomputed from the raw files with separate code; intervals by a jackknife over the job groups gave the same answer for every criterion.

## Criteria

| | Criterion | Outcome | |
| --- | --- | --- | --- |
| Reference | neutral cheater share 0.45-0.55 | 0.4995 (bar 0.2498) | valid |
| L1 | M (punishment, majority copying can arise) holds in ≥ 45 of 60 | 59 | met |
| L2 | RX (punishment off, random copying can arise) holds in ≤ 15 of 60 | 0 | met |
| A1 | a lone punisher's lineage grows more than a marker's | 3.15 [2.86, 3.47] | met |
| A2 | it takes over more often | 1,507 against 21 (100,000 trials) | met |
| A3 | punishment off: it grows less and takes over less often | 0.08 [0.06, 0.09]; 0 against 28 | met |
| B1 | M: D and H grow less than the marker | 0.006 [0.001, 0.014]; 0.005 [0.002, 0.010] | met |
| B2 | M: D and H take over less often | 0 against 75; 0 against 80 (200,000 trials each) | met |
| B3 | RX: D and H grow more than the marker | 1.44 [1.10, 1.86]; 1.25 [1.05, 1.47] | met |
| B4 | RX: D and H take over more often | 561 against 161; 766 against 150 (400,000 trials each) | met |
| Comparison | a lone punisher takes over more often than a lone cheater in M | at least 1.4% of trials against at most 0.002% | met |

Growth is after 200 periods. No trial was censored.

Reported next to the label:

| Question | Outcome |
| --- | --- |
| Is majority copying needed for the long run? | yes: with random copying (R) 0 of 60 held; cheaters in M minus R −0.357 [−0.362, −0.351] |
| Was punishment needed in the long run? | not met by one run: MX held in 44 of 60 (45 would have meant "not needed") |
| What came first? | cooperation in 60 of 60 runs, by the registered marks (cheaters 0.1 below neutral, before copiers reach half) |
| Is the habit favoured? | yes: majority copiers 0.82 in M; 0.60 [0.56, 0.64] more than random copiers in R, 0.44 [0.39, 0.50] more than in MN |
| Is D kept out more strongly than a mere newcomer? | **not shown**: ratio of growth 95% interval 0.38 to 1.11 |

The mark for "cooperation first" is a mild one: punishment alone passes it too. Cheating fell below the full bar only while majority copiers were spreading.

## Long runs, all cells

60 runs each, means over periods 10,001-20,000. Start: all defectors.

| Cell | Held | Cheaters (D + H) | Punishers | Contributors | Copiers | Grass |
| --- | --- | --- | --- | --- | --- | --- |
| **M**: punishment, majority copying can arise | 59 | 0.02 | 0.81 | 0.16 | 0.82 | 0.49 |
| **RX**: no punishment, random copying can arise | 0 | 0.56 | 0.22 | 0.22 | 0.80 | 0.32 |
| R: punishment, random copying can arise | 0 | 0.38 | 0.40 | 0.22 | 0.22 | 0.38 |
| P: punishment only | 0 | 0.37 | 0.41 | 0.22 | none | 0.38 |
| MX: majority copying can arise, no punishment | 44 | 0.07 | 0.50 | 0.43 | 0.80 | 0.47 |
| MZ: as M, conflicts by a coin | 2 | 0.46 | 0.42 | 0.11 | 0.67 | 0.34 |
| MN: as M, all payoffs equal, conflicts by a coin | 0 | 0.49 | 0.26 | 0.25 | 0.38 | 0.50 |
| PX: payoff learners only, no punishment | 0 | 0.79 | 0.10 | 0.10 | none | 0.23 |
| N: neutral reference | 0 | 0.50 | 0.25 | 0.25 | none | 0.50 |
| M, 30% majority copiers at the start | 60 | 0.02 | 0.79 | 0.19 | 0.83 | 0.49 |
| M, 100% majority copiers at the start | 57 | 0.03 | 0.73 | 0.25 | 0.85 | 0.48 |

- **In time (M, mean of 60 runs):** cheaters 0.38 and copiers 0.02 around period 1,000; 0.28 and 0.13 around 2,000; 0.11 and 0.47 around 5,000; 0.03 and 0.75 around 10,000. Half the runs were below
  the bar for good by period 2,900, the last one by 12,000. That run is the one M failure.
- **The order did not decide the outcome.** With majority copiers from the start cooperation still arose. With everybody a majority copier, three runs stayed at 99% cheaters for about 10,000 to 13,000 periods
  before they turned, so the habit can also hold cheating in place for a long time.
  In the earlier test a *fixed* 30% of majority copiers left 0 of 60 runs at the bar. That test differs in more than one way (2,000 periods instead of 20,000, no
  inheritance of the rule, no H), so the difference is not explained.
- **Conflict between groups decided by grass mattered:** with a coin 2 of 60 held.
- In two M runs contributors replaced most punishers while cheating stayed low.

## Single founders, all combinations

Takeovers by the founder against the neutral marker, and growth relative to the marker's after 10, 50 and 200 periods.

| Founder, residents | Arm | Trials | Takeovers | Growth 10 / 50 / 200 |
| --- | --- | --- | --- | --- |
| Punisher among defectors | punishment on | 100,000 | 1,507 : 21 | 0.54 / 0.98 / 3.15 |
| Punisher among defectors | punishment off | 100,000 | 0 : 28 | 0.83 / 0.38 / 0.08 |
| Contributor among defectors | punishment on | 100,000 | 0 : 26 | 0.83 / 0.42 / 0.09 |
| D, H among cooperators from M | M | 200,000 each | 0 : 75, 0 : 80 | 0.02 / 0.01 / 0.01 (both) |
| D, H | RX | 400,000 each | 561 : 161, 766 : 150 | 1.22 / 1.46 / 1.44, 1.10 / 1.22 / 1.25 |
| D, H | R | 100,000 each | 6 : 36, 18 : 37 | 0.76 / 0.66 / 0.43, 0.86 / 0.80 / 0.59 |
| D, H | MX | 100,000 each | 0 : 38, 0 : 38 | 0.05 / 0.03 / 0.02, 0.03 / 0.02 / 0.02 |
| D, H | PX | 30,000 each | 2,333 : 3, 1,055 : 2 | 1.9 / 4.5 / 22, 1.4 / 2.5 / 6.9 |
| D (harmless there) | MN | 200,000 | 1 : 80 | 0.03 / 0.01 / 0.01 |

- A lone punisher loses ground at first and gains later. The pre-registration disclosed that the 200-period mark was chosen after the pilot.
- Single cheaters were also kept down with punishment and random copying (R), although less. So the credit to majority copying rests on the long runs, not on part 3.
- In RX the cheaters' advantage is small: most residents there copy at random, which weakens all selection. With payoff learners instead (PX) it is large.

## Predictions against outcomes

| Outcome | Chance given | Happened |
| --- | --- | --- |
| L1: M holds | 96% | yes |
| L2: RX does not | 99% | yes |
| A1, A2: a lone punisher's lineage spreads | 97% | yes |
| A3: not with punishment off | 98% | yes |
| B1, B2: D and H kept out in M | 95% | yes |
| B3, B4: D and H take over in RX | 82% | yes |
| **Level 1** | **70%** | **yes** |
| Majority copying needed for the long run | 95% | yes |
| MX holds | 20% | no, by one run |
| Cooperation first in at least 45 of 60 runs | 90% | yes (60) |
| The habit is favoured | 90% | yes |
| D kept out more strongly than a mere newcomer | 85% | **no** |

Before any pilot, level 1 had been given about 15% in the chat. The last miss is instructive: in the earlier test, with 30% copiers, this was shown (a ratio of 0.04). Here copiers are about 80%, and the
two could not be told apart (interval 0.38 to 1.11, which still leaves room for a clear difference).

## What it means for the goal

- It is a fourth mechanism at level 1 outside PredPreyGrass, and joins the entry of [`conformist_punishment`](../conformist_punishment/RESULTS.md) (level 2, arises assumed).
- The model contains punishment, groups that replace each other (more often when they have more grass), and a habit that is inherited. Which of these are necessary was tested only in part: no arm
  takes group replacement away. PredPreyGrass has none of the three, so nothing follows for it directly.

## Known limits

- One setting of punishment, conflict, mutation and group size; only D and H, one at a time.
- Groups have a fixed size and nobody starves; whole groups replace each other by an assumed rule.
- RX switches off punishment and shuffles the copying at once, and group conflict stays on in it. So the label belongs to the combination.
- "Arises" was measured before the habit exists and "lasts" after it; only the long runs join them, and they
  have recurrent mutation and do not follow a founding lineage.
- Entry checks 5 (strict does as well as lenient) and 9 (refusing pays the refuser) are missing, as registered.

## Closing decision

**Line closed by the user, 2027-01-01.** The registered hard stop was reached and the question was answered: level 1 in one setting. Another setting would only map where this simple
model works. No design for PredPreyGrass follows. Reopening needs the user's approval.
