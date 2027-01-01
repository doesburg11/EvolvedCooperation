# Does copying the majority keep established cooperation in place? Results

**Verdict (2027-01-01): PASSED. Level 2 (once cooperation is common, the tested cheaters do not spread), with a dilemma, against defectors (D) and
half over-grazers (H). Arises: assumed, not tested.** By the registered rule the label is credited to majority copying: cheating was clearly
lower than with random copying in the same places, and random copying missed the bar.

**How to read it.** Majority copying kept in place what was common at the start.
- Cooperation also held in 60 of 60 runs **without punishment**, and when cheating brought **no gain at all**.
- Started from all defectors, cooperation did not meet the bar in any of 60 runs; by the end cooperators were the majority in 4.

So the pass is for an existing norm that stays in place. It does not show that majority copying favours cooperation.

Rules, tests and predictions: [`PREREG.md`](PREREG.md). One attempt, as registered.

## Run

- Code: commit `a7bff51` (registration, pushed before the run). All tests passed before it.
- Command: `systemd-run --user --unit conformist-main ... .conda/bin/python -m ecological_models.conformist_punishment.run --out
  ecological_models/conformist_punishment/data/main`, 28 processes.
- 2027-01-01, 21:40 to 21:49 CET (9.5 minutes, 4.4 CPU-hours, budget 40). Python 3.11.13, NumPy 2.3.3, Numba 0.68.1.
- Raw output: `data/main/` (`runs.csv`, `series.npz`, `trials.jsonl`, `part_a.json`, `part_b.json`, `verdict.json`, `meta.json`).
- Part A's numbers were looked at while part B ran, and reported to the user. Nothing was changed after that.

## Criteria

| | Criterion | Outcome | |
| --- | --- | --- | --- |
| Reference | neutral defector share 0.30-0.37 | 0.331 | valid |
| A1 | M (punishment, majority copying) holds in ≥ 45 of 60 | 60 | met |
| A2 | RX (punishment off, random copying) holds in ≤ 15 of 60 | 0 | met |
| B1 | M: growth of D and H below the marker's | 0 and 0 after 50 periods | met |
| B2 | M: D and H fix less often than the marker | 0 against 47; 0 against 53 (200,000 trials each) | met |
| B3 | RX: growth of D and H above the marker's | 3.3 [3.1, 3.5] and 2.0 [1.9, 2.2] | met |
| B4 | RX: D and H fix more often than the marker | 4,814 against 15; 2,342 against 22 (100,000 trials each) | met |

Reported next to the label:

| Question | Outcome |
| --- | --- |
| Does majority copying lower cheating while mutation goes on? | yes: defectors 0.011 in M against 0.222 in R, difference −0.210 [−0.214, −0.206] (−0.05 needed) |
| Is the label credited to majority copying? | yes: the difference above, and R held in 34 of 60 (45 needed) |
| Is D kept out as a cheater, not only as a newcomer? | yes: its growth in M was 0.04 [0.038, 0.050] of that of a newcomer that earns what everybody earns, after 10 periods |
| Is C, who never punishes, kept out? (partial test) | yes: 0 against 46 fixations |
| Was punishment needed to meet A1 from this start? | no: MX held in 60 of 60 |

No trial was censored.

## Part A, all cells

Mean of 60 runs over periods 1,001-2,000. Groups of 32, 30% special places (10 of 32; for "10%" 3 of 32) and a start from
all punishers, unless stated.

| Cell | Held (of 60) | Defectors | Punishers | Contributors | Grass |
| --- | --- | --- | --- | --- | --- |
| **M**: punishment, majority copying | 60 | 0.011 | 0.96 | 0.03 | 0.49 |
| **R**: punishment, random copying | 34 | 0.222 | 0.44 | 0.34 | 0.40 |
| P: punishment only | 19 | 0.232 | 0.43 | 0.34 | 0.40 |
| MX: majority copying, no punishment | 60 | 0.036 | 0.94 | 0.02 | 0.48 |
| **RX**: random copying, no punishment | 0 | 0.636 | 0.18 | 0.18 | 0.24 |
| MZ: as M, conflicts by a coin | 60 | 0.011 | 0.96 | 0.03 | 0.49 |
| MN: majority copying, all payoffs equal | 60 | 0.025 | 0.95 | 0.02 | 0.50 |
| N: neutral reference | 0 | 0.331 | 0.34 | 0.33 | 0.50 |
| M from all defectors | 0 | 0.919 | 0.05 | 0.04 | 0.13 |
| R from all defectors | 32 | 0.222 | 0.44 | 0.34 | 0.40 |
| P from all defectors | 22 | 0.231 | 0.43 | 0.34 | 0.40 |
| M, 10% majority copiers | 58 | 0.134 | 0.63 | 0.24 | 0.44 |
| R, 10% random copiers | 21 | 0.233 | 0.43 | 0.34 | 0.40 |
| M, 50% majority copiers | 60 | 0.009 | 0.98 | 0.01 | 0.49 |
| R, 50% random copiers | 37 | 0.219 | 0.44 | 0.34 | 0.41 |
| M3: majority of three members | 60 | 0.080 | 0.71 | 0.21 | 0.46 |
| M / R / P, groups of 8 | 60 / 39 / 58 | 0.119 / 0.213 / 0.197 | 0.57 / 0.48 / 0.50 | 0.31 / 0.31 / 0.30 | 0.44 / 0.41 / 0.41 |
| M / R / P, groups of 64 | 60 / 2 / 0 | 0.011 / 0.262 / 0.300 | 0.96 / 0.37 / 0.33 | 0.03 / 0.37 / 0.37 | 0.49 / 0.39 / 0.37 |
| ME: majority copying evolves | 60 | 0.051 | 0.74 | 0.21 | 0.47 |
| RE: random copying evolves | 29 | 0.224 | 0.45 | 0.33 | 0.40 |

In ME the share of majority copiers rose from 0.30 to 0.52 on average (0.14 to 0.82 in the last 200 periods); in RE that of random copiers stayed at 0.30. This repeats
the pilot and is not new evidence.

## Part B, all combinations

Growth = size of the invader lineages over that of the marker lineages, 95% interval.

| Arm, invader | Trials | Fixed: invader / marker | Growth after 10 periods | after 50 | after 200 |
| --- | --- | --- | --- | --- | --- |
| **M, D** | 200,000 | 0 / 47 | 0.006 [0.006, 0.007] | 0 | 0 |
| **M, H** | 200,000 | 0 / 53 | 0.044 [0.042, 0.046] | 0 | 0 |
| M, C | 200,000 | 0 / 46 | 0.142 [0.138, 0.147] | 0.0004 [0.0001, 0.0010] | 0 |
| **RX, D** | 100,000 | 4,814 / 15 | 1.61 [1.55, 1.67] | 3.32 [3.13, 3.54] | 8.31 [7.48, 9.31] |
| **RX, H** | 100,000 | 2,342 / 22 | 1.28 [1.24, 1.33] | 2.03 [1.91, 2.16] | 3.76 [3.35, 4.23] |
| R, D | 100,000 | 0 / 24 | 0.13 [0.12, 0.14] | 0.009 [0.005, 0.013] | 0.004 [0.000, 0.011] |
| R, H | 100,000 | 0 / 30 | 0.48 [0.46, 0.49] | 0.14 [0.12, 0.16] | 0.06 [0.04, 0.07] |
| P, D | 100,000 | 0 / 37 | 0.06 [0.06, 0.07] | 0.005 [0.002, 0.010] | 0.002 [0.000, 0.005] |
| P, H | 100,000 | 0 / 18 | 0.36 [0.34, 0.38] | 0.06 [0.05, 0.08] | 0.02 [0.01, 0.03] |
| MX, D | 100,000 | 0 / 23 | 0.26 [0.25, 0.27] | 0.002 [0.001, 0.004] | 0 |
| MX, H | 100,000 | 0 / 25 | 0.20 [0.19, 0.21] | 0.0006 [0.0003, 0.0010] | 0 |
| MN, D (earns the same as all) | 100,000 | 0 / 16 | 0.14 [0.14, 0.15] | 0.00003 [0, 0.0001] | 0 |

## What the numbers say

- **From this start, neither punishment nor a payoff difference was needed to meet the bar.** In MN nobody gains or loses by any behaviour, and the punishers' type still held in 60 of 60 runs. In MX
  cheating paid and nobody punished, and it held too, with somewhat more defectors (0.036 against 0.011). Rare types are never the majority, so majority copiers drop them.
- **The same habit keeps defection in place.** From all defectors the share of defectors was still 0.92 with majority copiers. With random copiers, or
  none, it fell to about 0.22 to 0.23.
- **Punishment adds something inside that.** In M a rare defector disappeared faster than a newcomer that earns the same as everybody (0.006 against 0.14 after
  10 periods), and faster than without punishment (0.26).
- **Why non-punishers were kept out is not resolved.** C's early growth (0.142) was close to that of the newcomer without a payoff difference (0.144), which
  fits rarity alone, but no control separates the two.
- **Part B does not set majority copying apart.** Punishment alone (P) and with random copying (R) kept single cheaters out as well. The
  difference lies in part A, where cheaters keep arising. The credit to majority copying rests on part A.
- **R lay around the bar:** its mean defector share was 0.222, the bar 0.231, and 34 of 60 runs met it in both windows. So R missing A1 depends on where the
  bar was set; the difference in defectors (0.011 against 0.222) does not.
- **It was not needed that better-grassed groups win:** with conflicts decided by a coin the outcome was the same (60 of 60). Groups still replaced each other.

## Prediction and outcome

| Outcome | Predicted | Result |
| --- | --- | --- |
| A1: M holds | 80% | yes |
| A2: RX does not | 98% | yes |
| Majority copying lowers cheating under mutation (M against R) | 80% | yes |
| Label credited to majority copying, if reached | 75% | yes |
| D kept out as a cheater, not only as a newcomer | 80% | yes |
| B1, B2: D and H kept out in M | 90% | yes |
| B3, B4: D and H take over in RX | 92% | yes |
| **Level 2** | **65%** | **yes** |
| C kept out in M (partial test) | 55% | yes |
| MX holds (punishment not needed) | 25% | **yes, unexpected** |
| P and R also keep D and H out in part B | 75% | yes |

The miss on MX matters most. I expected the payoff learners, 70% of each group, to tip the majority when nobody punishes. They did not.

## Limits

- Cooperation was common at the start. Whether it arises with majority copiers present had no registered criterion; the reported start from all
  defectors points against it (the count of 4 runs is from `runs.csv`, periods 1,801-2,000).
- The share of majority copiers was fixed by place in the main arms, so no rival learning rule could replace them. In the reported evolving cell they stayed.
- Cheaters came one at a time, against D and H only. A group of cheaters, or a newcomer group with its own majority, was not tested.
- Entry checks 5 and 9 stay missing: punishers earn less than contributors when somebody over-grazes, and refusing or punishing saves the punisher nothing.
- Fixed group size, no births in the main arms, no starvation, and groups replaced by an assumed rule. Nothing here carries over to PredPreyGrass, whose
  predators neither live in such groups nor copy each other.

## Decision

The registered hard stop is reached. **The user closed the line on 2027-01-01**, after this result. Not run: other shares, births, groups of cheaters arriving
together, PredPreyGrass. Reopening needs the user's approval.
