# Rung 5 theory screen: mutation (2026-12-01)

Calculation only, no simulation: `theory.py` in this folder, written and run 2026-12-01, before any rung-5 code
and before the rung-5 pre-registration was agreed. Run from the repo root (about 15 s, as its own process):

```bash
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung5_mutation.theory
```

## What it computes

Rung 4's recursion (alternating donation game, b = 1.5, c = 0.5, 6 turns per step, failed help e = 0.05;
approximations as in `../rung1_shuffled/THEORY_SCREEN_RUNG1.md`), with one change:

- **Mutation:** with probability μ an offspring takes a uniformly random *other* strategy (each of the four with
  μ/4). This is the base model's existing rule (`mutation_rate`), which rungs 0-4 set to 0.
- **Update:** n' = n + Q·P − n/N, where P are the parent-type probabilities of the earlier screens and
  Q[k, j] = 1 − μ for k = j and μ/4 otherwise.

It is computed for μ = 0.001 (the value in the plan table) and μ = 0.01 (the base config's default). Two extra
calculations look at the risk the rung is about:

- **ALLC against GTFT** at the test arm's predicted end mix without mutation (one ALLC taken out of GTFT).
- **The door:** at that end mix, ALLC is set to share a and one ALLD is added; TFT, GTFT and WSLS are scaled down
  together, keeping their end-mix proportions. The screen finds, by bisection, the a above which ALLD's
  E[exp(payoff)] exceeds the population mean. This threshold holds for this mix only.
- **Long horizon** (not registered): the test arm over 100,000 steps, 20 times the registered horizon.

## Results

**Mutants per run** (5,000 births): μ = 0.001 gives 5 in expectation, μ = 0.01 gives 50. A mutant never keeps
its parent's strategy, so a strategy whose parents are common arrives less often. Expected arrivals over the
test-arm trajectory:

| μ | ALLC | ALLD | TFT | GTFT | WSLS |
| --- | --- | --- | --- | --- | --- |
| 0.001 | 1.25 | 1.25 | 1.08 | 0.38 | 1.04 |
| 0.01 | 12.19 | 12.44 | 10.73 | 4.71 | 9.94 |

Shares at step 5,000 (cooperation = expected share of donor acts that execute a give):

| Arm | μ | ALLC | ALLD | TFT | GTFT | WSLS | Reciprocal | Cooperation | Endpoints |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test | 0 (rung 4) | 0 | 0.000 | 0.053 | 0.850 | 0.097 | 1.000 | 0.827 | met |
| Test | 0.001 | 0.007 | 0.0005 | 0.055 | 0.830 | 0.108 | 0.992 | 0.827 | met |
| Test | 0.01 | 0.042 | 0.007 | 0.073 | 0.692 | 0.187 | 0.951 | 0.816 | met |
| p0 (r = 0.333) | 0.01 | 0.049 | 0.007 | 0.264 | 0.399 | 0.281 | 0.944 | 0.849 | met |
| p0 (r = 0) | 0.01 | 0.048 | 0.007 | 0.335 | 0.341 | 0.269 | 0.945 | 0.874 | met |
| Shuffled | 0.001 | 0.000 | 0.895 | 0.103 | 0.001 | 0.001 | 0.105 | 0.006 | not met |
| Shuffled | 0.01 | 0.003 | 0.874 | 0.109 | 0.009 | 0.005 | 0.123 | 0.014 | not met |

**ALLC against the reciprocators** (test arm, end mix ALLC 0 / ALLD 0 / TFT 0.053 / GTFT 0.850 / WSLS 0.097, one
ALLC added):

| Type | Payoff per step | E[exp(payoff)] |
| --- | --- | --- |
| ALLC | 2.487 | 16.35 |
| GTFT | 2.498 | 16.15 |
| WSLS | 2.474 | 15.68 |
| TFT | 2.296 | 15.01 |
| ALLD | 1.196 | 7.16 |

ALLD per step against one partner type: ALLC 4.28, WSLS 2.19, GTFT 1.13, TFT 0.08.

**The door** (ALLC share a, one ALLD, the reciprocators scaled down in their end-mix proportions):

| a | ALLD E[exp] / population mean |
| --- | --- |
| 0 | 0.43 |
| 0.05 | 0.64 |
| 0.10 | 0.85 |
| 0.15 | 1.05 |
| 0.20 | 1.24 |
| 0.30 | 1.61 |

Crossing (bisection): a = 0.138.

**Long horizon** (test arm, not registered): the recursion settles by about step 20,000. At μ = 0.001 the steady
state is ALLC 0.029 and ALLD 0.001, with cooperation 0.839. At μ = 0.01 it is ALLC 0.047 and ALLD 0.007, with
cooperation 0.820. Both stay well below the door.

## Reading

- **Direction as in rungs 1-4:** the test arm is maintained and the control collapses at both values of μ.
- **μ = 0.001 gives limited mutation exposure over this horizon.** About 5 mutants arrive in a run, and the
  predicted shares at step 5,000 differ from rung 4's by at most 0.02. A few mutants can still matter in a
  stochastic run; the screen cannot rule that out. **μ = 0.01** brings about 12 ALLC and 12 ALLD mutants per run,
  and ALLC reaches 0.04 by step 5,000. This is why the draft pre-registration proposes μ = 0.01 instead of the
  plan's 0.001. The choice was made after seeing the screen, and is stated as an amendment.
- **At the probe mix, ALLC is weakly favoured over GTFT** (E[exp] 16.35 against 16.15, about 1.2%), although its
  mean payoff is slightly lower (2.487 against 2.498). Under failed help, GTFT sometimes answers a failure with D
  and a GTFT-GTFT pair can fall into mutual defection; ALLC never answers. This is a local result for this
  composition, not a general one. With N = 200, N times the relative difference is about 2.5, so neither
  selection nor drift clearly dominates.
- **At this mix the door is at an ALLC share of about 0.14.** Below it, a single ALLD earns less than the mean.
  Above it, ALLD earns more: ALLD gets 4.28 per step from an ALLC partner, against 1.13 from GTFT. The threshold
  depends on the reciprocators' composition and the screen's approximations. The pre-registration uses 0.15 as
  a fixed reporting threshold, not as a prediction.
- **In the recursion, ALLC settles at 0.03-0.05** (with ALLD at 0.001-0.007), well below the door, also over
  100,000 steps. The screen does not separate why: ALLD feeding on ALLC, mutation away from ALLC and competition
  among the reciprocators all act together.
- **What the screen cannot show:** drift. Whether ALLC drifts above about 0.15 in some runs (30 individuals at
  N = 200), and whether ALLD then takes hold before the reciprocators push it back, depends on the stochastic
  path. The screen gives no pass rate for this. The other limits are as in rungs 1-4 (record lag, frozen
  single records, WSLS joint records, the exact softmax).
