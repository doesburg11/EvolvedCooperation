# Rung 11b theory screen: how related partners become with local births (2026-12-06)

Script: `theory.py` in this folder; output: `theory_output.txt`. Run from the repo root with
`./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung11b_local_births.theory`
(about 3 min on 16 processes). Revised the same day after a Codex review (gpt-6.1-sol, medium; summary at the end).

**The planned change** (ladder plan, rung 11b): offspring are placed next to the parent instead of on a random
cell, registered as a 2 × 2 of memory intact / shuffled × global / local births. Built on rung 11a (met
2026-12-05: 30 × 30 torus, movement probability 0.2, pairs kept while within distance 1). Local births open the kin
and network routes: a giver's partners may be its relatives, so giving can pay through relatedness without intact
dyadic memory. The risk for the definition is the shuffled control under local births.

**What was simulated:** rung 11a's positions, movement and pairing, at fixed N with neutral demography (each step
every individual dies independently with probability d / N; as many newborns follow from parents drawn uniformly
among the survivors), and family labels: a newborn inherits its parent's family unless it mutates (probability
0.01, rung 5's rate; in the model a mutant always changes strategy), when it founds a new family. Identity by
descent (IBD) = same family. No energy, strategies or gifts. Densities from rung 11a's measured levels: N = 1,390
with 7.7 deaths per step (test-like) and N = 482 with 9.0 (control-like). Placement: "global" (random cell, rung
11a), "cell" (the parent's cell), "block" (a random cell of the parent's 3 × 3 block). Movement m = 0.05, 0.2, 0.5.
60,000 steps, measured after 20,000; two seeds per setting.

**Family-identity assortment:** r = (P(IBD) − Q) / (1 − Q), with Q the probability that two distinct random
individuals are IBD, pooled over pair-steps (r_partner), over newly formed pairs (r_new) and over all pairs within
distance 1 sampled every 100 steps (r_neighbour). It measures excess shared descent since the last mutation, not
relatedness for a selected helping phenotype (different families can share a strategy). The two densities are
joint density and turnover regimes (the control-like one also has 3.4 times the per-capita death probability).
**Reference benchmark:** in an additive donation game with fitness effects proportional to payoffs, giving that
ignores the partner pays through relatedness when r > c / b = 1/3. This model is not such a game: c and b are
energy, which reaches survival and births through a leak, a starvation line and a birth threshold, and food per
individual changes with N. The benchmark is used for orientation only; the screen does not establish a
kin-selection threshold for the model.

## Points

1. **Global births give no family-identity assortment** (all |r| ≤ 0.001), as expected: no detectable deviation
   in these rounded null results.
2. **Local births make partners related, mostly at low density** (r_partner, two seeds; m = 0.2 is rung 11a's
   value):

   | Placement | N = 1,390, m = 0.05 | 0.2 | 0.5 | N = 482, m = 0.05 | 0.2 | 0.5 |
   | --- | --- | --- | --- | --- | --- | --- |
   | Cell | 0.100-0.101 | 0.027-0.028 | 0.010-0.011 | 0.476-0.480 | 0.207-0.208 | 0.092 |
   | Block | 0.074 | 0.022 | 0.009 | 0.361-0.365 | 0.165-0.168 | 0.075-0.077 |

   r_new is close to r_partner (newly formed pairs are about as related as all pairs), r_neighbour slightly lower.
   Parent-offspring pairs make up 1.8% of pair-steps at N = 1,390 and 10% at N = 482 (cell, m = 0.2). At the
   control-like setting an individual has fewer neighbours, so a larger share of them can be its own relatives (the
   higher turnover there is confounded with density); movement mixes
   families (r falls 2-4 times with each step from m = 0.05 to 0.2 to 0.5).
3. **Against the benchmark 1/3:** at m = 0.2 every value is below it (highest 0.21, cell placement at the
   control-like setting). At m = 0.05 both local rules exceed it at the control-like setting (cell 0.48, block
   0.36). Shuffled reciprocators remain conditional strategies: they act on a random other remembered partner's
   past act, whose correlation with the current partner's behaviour this neutral screen does not measure.
4. **Density feeds back:** the control's N (about 480) is set by its defecting state. If giving spread locally in
   the shuffled arm, local density would rise and relatedness fall (row N = 1,390), which works against the
   kin route. The test arm's density keeps r near 0.03.
5. **Unpaired share and retention are unchanged** by placement at N = 1,390 (0.045 and 0.886 at m = 0.2); at N =
   482 cell placement lowers the unpaired share at m = 0.05 (0.099 against 0.126) and slightly at m = 0.2 (0.124
   against 0.128).
6. **What the screen does not show:** strategies, energy, gifts, store-dependent deaths and births (births here are
   neutral: geometric lifetimes, random parents with replacement, deaths replaced exactly; in the model births come
   from individuals with full stores, which can be clustered),
   arm-specific densities changing with the outcome, and strategy assortment. Relatedness here is IBD by family
   since the last mutation, with neutral demography; selection can make families larger or smaller.

## What it means for the rung

- **Placement on the parent's cell** gives the highest family-identity assortment of the two local rules (0.21 against 0.17 at
  control-like density, m = 0.2), needs no random draw, and is the stricter test of the shuffled control.
- **Movement stays at 0.2** (rung 11a's value; one change per rung). The result will be conditional on it: with
  much less movement (m = 0.05) the control-like values exceed the 1/3 benchmark.
- **Heuristic prediction:** at m = 0.2 family-identity assortment stays below the 1/3 benchmark in both settings
  (about 0.03 test-like, about 0.21 control-like), so parent-cell births are not expected to rescue the shuffled
  control. This is not a margin established for the model: births come from full stores, c and b are energy, and
  the screen has no strategies.

## Codex review (2026-12-06, gpt-6.1-sol, medium)

Screen rerun (byte-identical output); estimator, demography, pairing, family inheritance and parent-offspring
detection checked with no material error. Fixed: c / b = 1/3 is a reference benchmark for an additive donation game,
not a threshold for this model (the "margin" claim removed); the measure renamed family-identity assortment; the
two densities described as joint density and turnover regimes; neutral-demography limits stated; both local rules
exceed the benchmark at m = 0.05; 0.100-0.101; the unpaired share falls slightly at m = 0.2 too; "no bias"
narrowed. Pre-registration changes are listed in the README's rung 11b section.
