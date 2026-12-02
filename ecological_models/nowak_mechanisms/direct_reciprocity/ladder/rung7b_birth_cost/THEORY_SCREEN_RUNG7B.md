# Rung 7b theory screen: births that need energy (2026-12-02)

Calculation only, no simulation: `theory.py` in this folder, written and run 2026-12-02, before any rung-7b model
code and before the rung-7b pre-registration was agreed. Run from the repo root (about 6 min, as its own process):

```bash
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung7b_birth_cost.theory
```

Output: `theory_output.txt`.

## What it computes

Rung 7a's current-mix, age-averaged approximation (`../rung7a_energy_store/THEORY_SCREEN_RUNG7A.md`; N = 2,000,
50,000 steps, δ = 0.01, y = 1, M = 5), with births that need energy:

- a birth costs the parent κ = y / δ = 100, the newborn's starting store, so a funded birth moves that energy from parent to newborn (the dead individual's store is lost, and an unfunded birth creates a newborn's store unpaid); in
  δ S units the cost is δκ = y = 1;
- only an individual with S ≥ κ (δ S ≥ 1) can be drawn as parent; if nobody can, the birth is unfunded (drawn
  from everyone with rung 7a's weights, no cost).

Approximations, in addition to rung 7a's:

1. **Eligibility without a birth.** A type's δ S at age a is y + π̄ × fill(a), so it is eligible iff its mean gift
   balance π̄ ≥ 0. A type with π̄ < 0 is barred entirely. Income fluctuations, which make eligibility a matter of
   degree, are dropped: in the rung-7a control, ALLD's and TFT's δ S were about 1.03-1.05 with a within-type
   spread (standard deviation) of about 0.1, so in the model a sizeable fraction of them will be barred at any
   time, not none.
2. **After a birth.** j draws later the parent's δ S is lower by (1 − δ)^j; its weight is multiplied by
   exp(−(1 − δ)^j), and it is barred while y + π̄ − (1 − δ)^j < 1. Per birth this removes
   L = Σ_j [1 − exp(−(1 − δ)^j) × eligible_j] weight-draws, at the type's full adjustment (a parent that is not
   yet fully adjusted can be barred after paying even when π̄ ≥ 1: a newborn with π̄ = 2.5 has δ S = 1.025 after
   its first update, 0.025 after paying; this is ignored, although the type's weight before the cost is averaged
   over ages). For π̄ ≥ 1 L = 78.9. At π̄ = 0 exactly a parent never fully recovers; the sum is cut at
   (1 − δ)^j < 10^−12 (2,750 draws).
3. **First order in births.** A type's weight is multiplied by (1 − β L), β = its per-individual chance of being
   the parent at a draw, solved together with the weights each step. Overlapping costs of several births, a
   parent's death before it recovers, and the two self-replacement cases are ignored. In the control the factor
   falls to about 0.8, where a first-order treatment is rough. The code stops if a weight becomes negative or
   non-finite, if the fixed point does not converge, or if a count becomes negative; none happened in the runs
   reported here.
4. **Unconditional-sharing arm** (required by the ladder's definition from rung 7a on): the test arm's memory and
   persistence, starting from 100% ALLC, mutation as registered.

## Results (end of 25 turnovers)

| Arm | Source | ALLC | ALLD | TFT | GTFT | WSLS | Cooperation | Endpoints |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test | Rung 7a screen | 0.030 | 0.004 | 0.020 | 0.845 | 0.101 | 0.832 | met |
| Test | Rung 7b screen | 0.030 | 0.004 | 0.021 | 0.842 | 0.103 | 0.832 | met |
| p0 | Rung 7a screen | 0.038 | 0.004 | 0.338 | 0.363 | 0.257 | 0.877 | met |
| p0 | Rung 7b screen | 0.039 | 0.004 | 0.338 | 0.362 | 0.258 | 0.877 | met |
| Shuffled | Rung 7a screen | 0.003 | 0.762 | 0.221 | 0.009 | 0.005 | 0.011 | not met |
| Shuffled | Rung 7b screen | 0.003 | 0.804 | 0.189 | 0.003 | 0.003 | 0.006 | not met |
| Unconditional (100% ALLC start) | Rung 7a rules | 0.004 | 0.912 | 0.066 | 0.012 | 0.006 | 0.014 | not met |
| Unconditional (100% ALLC start) | Rung 7b screen | 0.003 | 0.925 | 0.068 | 0.003 | 0.003 | 0.007 | not met |

- **Test and p0 arms: practically no change.** Every type's mean gift balance is well above 0 (π̄ 1.3-2.6), so
  in this approximation (fully adjusted parents, isolated births, no income fluctuations) no type is barred and a
  parent's store stays eligible after paying. Young parents and repeated births can bar individuals in the model;
  the screen gives no individual barred share. The cost lowers every type's weight by about
  4% (factor 0.960-0.966); ALLD, which is a parent less often, loses only 1.3% (0.987). That 2-3% relative gain
  for ALLD is small against its income deficit (δ S about 1.2 lower, a weight factor of about e^−1.2 ≈ 0.3).
- **Control: a further collapse.** ALLC, GTFT and WSLS have negative mean gift balances and are barred; only ALLD
  and TFT (π̄ about 0.03 and 0.01) can reproduce, and after a birth each is barred for about 300-400 draws
  (L = 358 and 440). Mutants of the barred types still arrive but leave no offspring. ALLD ends at 0.80 (0.76 in
  rung 7a's screen), cooperation at 0.006.
- No step left every type barred in any arm, so the screen expects no unfunded births; in the model, where
  eligibility is individual, unfunded births are possible in the control and are reported.

- **Unconditional-sharing arm: sharing is not maintained.** Mutant defectors spread among unconditional sharers
  (ALLD 0.23 at step 5,000, 0.84 at 10,000) and end at 0.91-0.93, with or without the birth rule. A gift is a
  real cost to its donor here: unconditional sharers are not maintained against defectors arising by mutation.
  This is invasion from an all-ALLC start, not a no-memory control: reciprocators arising by mutation still use
  memory, and recover only slowly against an ALLD majority (TFT 0.07 at the end).

## What it means for the rung

The birth rule is expected to leave the test arm's outcome unchanged and to make the control collapse further.
The approximation is coarsest where the rule matters most (the control, where ALLD's and TFT's δ S sit close to the
eligibility line of 1); there the reported barred shares and unfunded births measure what the screen cannot.
