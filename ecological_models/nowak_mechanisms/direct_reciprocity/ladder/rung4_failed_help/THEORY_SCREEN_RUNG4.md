# Rung 4 theory screen: failed help (2026-12-01)

Calculation only, no simulation: `theory.py` in this folder, written and run 2026-12-01, before any rung-4 model
code and before the rung-4 pre-registration was agreed. Run from the repo root (about 20 s, as its own process):

```bash
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung4_failed_help.theory
```

## What it computes

Rung 3's recursion (alternating donation game, b = 1.5, c = 0.5, 6 turns per step, a coin per pair per step;
approximations as in `../rung1_shuffled/THEORY_SCREEN_RUNG1.md`), with one change:

- **Failed help:** an intended give fails with probability e = 0.05 and becomes D. Failures go only from C to D:
  an intended D is never turned into a give. A failed give costs the donor nothing and gives the recipient
  nothing.
- **Records:** every record stores the executed act. A failed give therefore looks like a defection, both to
  the partner and to the donor's own WSLS record.

In the test and p0 arms, each donor's give probability in the exact pair enumeration is multiplied by
(1 − e). In the shuffled arm, the fixed point uses executed give probabilities. Naive individuals give with
probability 1 − e.

## Results

**Pairs among reciprocators.** These are the records of a pair that stays together with nobody replaced,
starting from (C, C). The payoff is the test-arm payoff per step, averaged over pair ages:

| Pair | P(CC) after 1 / 5 / 20 steps | P(DD) after 20 steps | Test-arm payoff per step |
| --- | --- | --- | --- |
| TFT-TFT | 0.735 / 0.238 / 0.003 | 0.996 | 0.837 |
| WSLS-WSLS | 0.735 / 0.215 / 0.002 | 0.345 | 1.503 |
| GTFT-GTFT | 0.815 / 0.785 / 0.785 | 0.133 | 2.502 |
| TFT-WSLS | 0.840 / 0.840 / 0.840 | 0.072 | 2.771 |
| TFT-GTFT | 0.782 / 0.682 / 0.681 | 0.248 | 2.321 |

Without failures every such pair earns 3.0 per step.

- **TFT-TFT** pairs lock into mutual defection. A failure is answered with D, that D with D, and so on. Because
  failures only go from C to D, nothing brings the pair back.
- **WSLS-WSLS** pairs leave full cooperation too. After a failure, WSLS judges (D, C) as a win and stays at D.
  Under alternation the pair then falls into a noisy, defection-heavy pattern (the known weakness of WSLS in
  the alternating game, Nowak & Sigmund 1994). The coin and further failures keep it from being a strict cycle.
- **GTFT** can recover from mutual defection, but it does not restore permanent cooperation: a long-lived
  GTFT-GTFT pair is at CC with probability 0.785 and at DD with 0.133.

Expected payoff per step at the starting mix, with E[exp(payoff)] in brackets:

| Type | Test arm | p0 (r = 0.333) | p0 (r = 0) | Shuffled (stationary ν) |
| --- | --- | --- | --- | --- |
| ALLD | 1.027 (5.97) | 1.261 (7.08) | 1.399 (7.73) | 2.392 (25.55) |
| TFT | 1.855 (12.25) | 2.380 (15.52) | 2.499 (16.27) | 1.595 (12.80) |
| GTFT | 2.275 (14.75) | 2.418 (15.75) | 2.482 (16.21) | 1.432 (10.83) |
| WSLS | 2.101 (12.93) | 2.390 (15.43) | 2.465 (16.10) | 1.635 (13.32) |

Trajectories (shares; cooperation = expected share of donor acts that execute a give, at most 0.95 in
expectation; a single simulated step can be higher):

| Step | Test ALLD | Test TFT | Test GTFT | Test WSLS | Test coop | p0 ALLD | p0 coop | Shuffled ALLD | Shuffled coop |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.050 | 0.320 | 0.360 | 0.270 | 0.677 | 0.050 | 0.780 | 0.050 | 0.903 |
| 50 | 0.044 | 0.315 | 0.372 | 0.269 | 0.687 | 0.044 | 0.789 | 0.069 | 0.508 |
| 500 | 0.013 | 0.269 | 0.466 | 0.252 | 0.747 | 0.013 | 0.831 | 0.293 | 0.289 |
| 1000 | 0.003 | 0.221 | 0.551 | 0.225 | 0.777 | 0.003 | 0.845 | 0.543 | 0.121 |
| 2000 | 0.000 | 0.150 | 0.675 | 0.175 | 0.804 | 0.000 | 0.850 | 0.755 | 0.027 |
| 5000 | 0.000 | 0.053 | 0.850 | 0.097 | 0.828 | 0.000 | 0.853 | 0.897 | 0.005 |

Endpoints at step 5,000: **test met, p0 met (both variants), shuffled not met**.

## Reading

- **Direction as in rungs 1-3:** the test arm is maintained and the control collapses (ALLD 0.897 at step
  5,000).
- **Failures create large payoff differences among reciprocator pairs.** ALLD still loses, but TFT and WSLS now
  earn much less than GTFT (test arm 1.86 and 2.10 against 2.28). GTFT is predicted to rise from 0.36 to
  0.85.
- **Cooperation margin:** with stationary pair ages imposed from step 0, the screen's test-arm cooperation
  starts at 0.68, close to the 0.60 endpoint. From fresh default records, the expected first-step cooperation is
  0.81. It rises as GTFT spreads (0.83 at step 5,000). The screen does not show whether that spread is needed
  to pass. The endpoint is read only at the end. A run in which GTFT is lost by drift would
  rely on mixed TFT-WSLS pairs (2.77). Those pairs earn well, but TFT-TFT and WSLS-WSLS pairs do not. The screen
  does not give the chance of such runs.
- **The p0 arm keeps more TFT.** Pairs are short, so a locked TFT-TFT pair does not last. What remains are
  records of former partners, which are reused in only about a third of meetings (r = 0.333 is the screen's stationary approximation, not a measured
  rate).
- **What the screen cannot show:** as in rung 1 (drift at N = 200, record lag, frozen single records, WSLS joint
  records, the exact softmax), plus the correlation between a failure and the following turns in the shuffled
  arm. It gives directions, not pass rates.
