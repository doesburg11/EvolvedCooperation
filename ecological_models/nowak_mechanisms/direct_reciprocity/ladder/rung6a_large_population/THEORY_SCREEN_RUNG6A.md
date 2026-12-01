# Rung 6a theory screen: larger population (2026-12-01)

Calculation only, no simulation: `theory.py` in this folder, written and run 2026-12-01, before any rung-6a code
and before the rung-6a pre-registration was agreed. Run from the repo root (about 80 s, as its own process):

```bash
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung6a_large_population.theory
```

## What it computes

Rung 5's recursion (alternating donation game, b = 1.5, c = 0.5, 6 turns per step, failed help e = 0.05,
mutation μ = 0.01 per birth; approximations as in `../rung1_shuffled/THEORY_SCREEN_RUNG1.md`), with one change:

- **Population:** N = 2,000 instead of 200.
- **Horizon:** 25 turnovers, as in rungs 0-5. One turnover is N one-birth/one-death steps, so 50,000 steps
  instead of 5,000.

Everything that depends on N is recomputed, and the screen is run for N = 200 (which reproduces rung 5's screen)
and N = 2,000:

| Quantity | N = 200 | N = 2,000 |
| --- | --- | --- |
| Pair continues per step, p (1 − 1/N)² | 0.891 | 0.899 |
| p0 arm: chance a meeting continues a remembered history, r | 0.333 | 0.333 |
| Shuffled arm: stationary share of individuals with no other met partner, ν | 0.048 | 0.005 |
| Expected mutants per run (per turnover) | 50 (2) | 500 (20) |

μ stays 0.01 per birth. Mutants per birth, which is what the recursion sees, are unchanged; mutants per
turnover rise tenfold. In the recursion, time scales with N, so in turnovers the dynamics change only through
the small N terms above. In the model, a larger N also gives each individual ten times as many interaction
steps per lifetime (pairs still re-form at the same rate per step), so this is population scaling under the
existing update schedule, not a change of drift alone.

## Results

Shares at the end of 25 turnovers (step 5,000 at N = 200, 50,000 at N = 2,000):

| Arm | N | ALLC | ALLD | TFT | GTFT | WSLS | Reciprocal | Cooperation | Endpoints |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test | 200 | 0.042 | 0.007 | 0.073 | 0.692 | 0.187 | 0.951 | 0.816 | met |
| Test | 2,000 | 0.043 | 0.007 | 0.068 | 0.700 | 0.182 | 0.950 | 0.816 | met |
| p0 (r = 0.333) | 2,000 | 0.050 | 0.007 | 0.262 | 0.401 | 0.280 | 0.943 | 0.849 | met |
| p0 (r = 0) | 2,000 | 0.048 | 0.007 | 0.334 | 0.342 | 0.269 | 0.945 | 0.874 | met |
| Shuffled | 200 | 0.003 | 0.874 | 0.109 | 0.009 | 0.005 | 0.123 | 0.014 | not met |
| Shuffled | 2,000 | 0.003 | 0.726 | 0.256 | 0.010 | 0.005 | 0.271 | 0.012 | not met |

Shuffled arm over time at N = 2,000 (ALLD share): 0.251 after 2.5 turnovers, 0.469 after 5, 0.647 after 10,
0.726 after 25 (N = 200: 0.293, 0.539, 0.746, 0.874).

**ALLC at the N = 2,000 test-arm end mix** (ALLC 0.043, ALLD 0.007, TFT 0.068, GTFT 0.700, WSLS 0.182; one ALLC
added): E[exp(payoff)] ALLC 15.56, GTFT 16.20, WSLS 16.08, TFT 15.10, ALLD 10.26. At this mix, which already
holds ALLD mutants, ALLC is selected against. Rung 5's probe, at a mix without ALLC or ALLD, found it weakly
favoured (16.35 against 16.15).

**The door** at the same mix (ALLC share a, one ALLD, the reciprocators scaled down in their end-mix
proportions): ALLD's E[exp] relative to the population mean is 0.45 at a = 0, 0.86 at 0.10, 1.05 at 0.15 and 1.24
at 0.20; the crossing is at a = 0.136 (rung 5: 0.138).

## Reading

- **Direction as in rungs 1-5:** the test arm is maintained and the control is not.
- **In turnovers, the test arm barely changes with N.** Its shares at the end differ from N = 200 by about
  0.008 at most (GTFT). Population size enters the recursion only through the small terms in the first table, so the screen
  says the scale step should not change the deterministic outcome.
- **The control collapses more slowly at N = 2,000** (ALLD 0.73 against 0.87 after 25 turnovers), and more TFT
  survives (0.26 against 0.11). Cooperation is equally low (0.012 against 0.014), so the endpoints are missed by
  wide margins either way. The screen does not isolate the cause. It coincides with far fewer individuals using
  the optimistic default (ν = 0.005 against 0.048): almost every read is a redirected one, and in a population
  that rarely gives, a redirected TFT read is almost always D, so TFT behaves like ALLD and loses little to it.
- **What N should change is drift, which the screen does not have.** At N = 200, ALLC reached 0.15 in 20 of 100
  test runs and opened the way to ALLD in one (rung 5). At N = 2,000 the same share means 300 individuals, and
  random fluctuations in shares are smaller. The expectation is fewer such crossings, but the screen gives no
  number. The simulation reports them as in rung 5.
- **The other limits are as in rungs 1-5** (record lag, frozen single records, WSLS joint records, the exact
  softmax). The screen gives directions, not pass rates.
