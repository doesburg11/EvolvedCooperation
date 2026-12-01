# Rung 3 theory screen: one-way, alternating acts (2026-12-01)

Calculation only, no simulation: `theory.py` in this folder, written and run 2026-12-01, before any rung-3 model
code and before the rung-3 pre-registration was agreed. Run from the repo root (about 20 s):

```bash
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung3_alternating.theory
```

## What it computes

Rung 2's recursion (donation payoffs b = 1.5, c = 0.5; approximations as in
`../rung1_shuffled/THEORY_SCREEN_RUNG1.md`), with the simultaneous pair game replaced by an alternating one:

- **Turns:** 6 per pair per step. A fair coin per pair per step picks the first donor; then the two alternate,
  so each is donor 3 times. This keeps the number of acts per individual per step as in rungs 0-2 (3).
- **Act:** only the donor acts. Giving costs it c = 0.5 and gives the recipient b = 1.5.
- **Record:** own last act toward the partner, and the partner's last act toward me. A new pair starts from
  (C, C), the optimistic default. Records of former partners are kept until replacement, as in rungs 0-2.
- **Rules:** TFT gives if the partner's last act toward it was C, and GTFT also forgives with probability 0.25.
  WSLS judges the latest donor-recipient cycle, worth b × [partner gave] − c × [I gave], against the aspiration
  b − c = 1.0. It repeats its last act after (C, C) (worth 1.0) and (D, C) (1.5), and switches after (C, D)
  (−0.5) and (D, D) (0). A single donor act always pays −c or 0, below the aspiration, so judging the act alone
  would make WSLS switch after every own act.
- **Timing:** a donor sees the partner's latest act toward it. Within a step this is the act of the previous
  turn. A new coin each step means alternation holds within a step, not across steps. The WSLS "cycle" is computed
  from the two latest records, so the same receipt can enter successive decisions.

The script enumerates the coin and the 6 turns exactly for every pair of strategies and start state. In the
test and p0 arms only this pair table changes. The shuffled arm is computed exactly as in rung 2. Under the
screen's approximation (acts as independent fresh draws), a step's payoff is the sum of 3 own acts (−c each if
given) and 3 partner acts (+b each if given) whether they alternate or not. Its distribution, and so its
E[exp(payoff)], is therefore the same as for 3 simultaneous donation rounds.

## Results

One step of a fresh pair (both records at the default C), averaged over the coin:

| i \ partner | TFT | GTFT | WSLS | ALLD |
| --- | --- | --- | --- | --- |
| ALLD | 0.750 | 1.688 | 2.250 | 0 |
| TFT | 3.000 | 3.000 | 3.000 | −0.250 |
| WSLS | 3.000 | 3.000 | 3.000 | −0.750 |

For comparison, ALLD earns 1.500 against a fresh TFT in rung 2. Under alternation, ALLD gains only when TFT
happens to move first. If ALLD moves first, TFT sees the defection at its first turn and never gives.

Expected payoff per step at the starting mix, with E[exp(payoff)] in brackets (rung 2 values in the last line):

| Type | Test arm | p0 (r = 0.333) | p0 (r = 0) | Shuffled (stationary ν) |
| --- | --- | --- | --- | --- |
| ALLD | 1.066 (6.31) | 1.314 (7.54) | 1.462 (8.28) | 2.695 (32.35) |
| TFT | 2.848 (19.13) | 2.841 (19.12) | 2.837 (19.12) | 1.758 (14.10) |
| GTFT | 2.829 (19.11) | 2.824 (19.11) | 2.821 (19.11) | 1.612 (12.04) |
| WSLS | 2.812 (19.10) | 2.812 (19.10) | 2.812 (19.10) | 1.889 (16.12) |
| ALLD, rung 2 | 1.126 (6.67) | 1.713 (10.08) | 2.111 (12.61) | 2.695 (32.35) |

Trajectories (ALLD share; cooperation = share of donor acts that give):

| Step | Test ALLD | Test coop | p0 ALLD | p0 (r = 0) ALLD | Shuffled ALLD | Shuffled recip | Shuffled coop |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.050 | 0.914 | 0.050 | 0.050 | 0.050 | 0.950 | 0.950 |
| 50 | 0.042 | 0.927 | 0.043 | 0.044 | 0.074 | 0.926 | 0.562 |
| 500 | 0.009 | 0.984 | 0.011 | 0.012 | 0.338 | 0.662 | 0.282 |
| 1000 | 0.002 | 0.997 | 0.002 | 0.003 | 0.595 | 0.405 | 0.109 |
| 2000 | 0.000 | 1.000 | 0.000 | 0.000 | 0.790 | 0.210 | 0.023 |
| 5000 | 0.000 | 1.000 | 0.000 | 0.000 | 0.916 | 0.084 | 0.005 |

Endpoints at step 5,000: **test met, p0 met (both variants), shuffled not met** (all three missed by wide
margins).

## Reading

- **Direction as in rungs 1-2:** the test arm is maintained and the control collapses.
- **Alternation helps the reciprocators against ALLD here,** most clearly in the p0 arm (ALLD's E[exp] 7.5
  against 10.1 in rung 2). In the simultaneous game TFT always gives in the first round against a stranger. In
  the alternating game it gives first only when the coin lets it move first.
- **WSLS:** with the cycle rule and no errors, WSLS cooperates fully with every reciprocator. Against ALLD it
  gives every second turn as donor (C, switch to D, switch back to C), so it loses more to ALLD than TFT does
  (−0.75 against −0.25 per fresh step). Its known weakness under alternation (Nowak & Sigmund 1994) concerns
  recovery after errors, which enter at rung 4. Rung 4 will test this particular schedule (a coin per step), not
  reproduce that paper.
- **What rung 3 can and cannot show:** maintenance under this turn schedule against the shuffled control. It
  cannot show that persistence across steps is needed (the p0 arm already says it is not), or anything about
  robustness to errors.
- **The control is not informed by the screen:** the shuffled arm is the rung-2 calculation. What alternation
  changes in the control (records read one turn later, possible correlations between consecutive turns) is not
  captured. The simulation decides.
- **What the screen cannot show:** as in rung 1 (drift at N = 200, record lag, frozen single records, WSLS joint
  records, the exact softmax). It gives directions, not pass rates.
