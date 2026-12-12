# Restrained grazing: step 2 pre-registration, goal test with over-grazers arising by mutation

**Status: registered 2026-12-12; nothing run.** Approved by the user on 2026-12-12 ("go ahead with step 2") after
step 1 replicated Pepper & Smuts (2000) (RESULTS.md section 1). A first draft (maintenance runs only, judged by a
frequency bar) was rewritten after a Codex review (gpt-6.1-sol, medium) found that it did not test level 1 or 2 as
defined: it now centres on repeated single-mutant introductions with a label-only neutral baseline, a mechanism-off
control matched in offspring placement that must show takeover, and a population floor. A targeted re-review added
burn-in-level permutation tests (trials from one burn-in are not independent), ρ(R_P) > 1/N and the persistence
condition M1 for level 1.

## Goal, how, chance, where

- **Goal (PredPreyGrass/CLAUDE.md section 1):** level 2 (once restraint is common, rare over-grazers are selected
  out; repeated invasions fail) and level 1 (a rare restrainer fixes more often than a neutral mutant, ρ_C > 1/N,
  and more often than over-grazers take over, ρ_C > ρ_D).
- **Why this step:** the replicated model has no mutation; once a type is lost it never returns, so it cannot test
  either level. Step 1 also found that in most cells where restraint fixed, over-grazers alone died out too; the
  cell used here (w = 4, g = 5, the paper's Figure 3 cell) is one where restraint fixed in 10 of 10 seeds under both
  placement rules while pure over-grazer populations persisted in 5 of 5.
- **How:** one new ingredient, mutation. Over-grazers introduced one at a time into a restrained population show
  whether they are selected out when rare (invasion test); recurrent mutation runs show whether restraint stays
  common while over-grazers keep arising (maintenance).
- **Chance (estimate record):** batch valid about 80%. Level 2 with offspring next to the parent about 35%; with
  offspring placed at random about 30%. Level 1 about 10% and 8% (a lone restrainer in an over-grazer patch eats
  half as much in an exhausted patch). Reasons against level 2: within a patch an over-grazer eats twice as much;
  the step-1 result had no mutation. For: restraint fixed in this cell in 10 of 10 seeds in both placements.
- **Where:** `EvolvedCooperation/ecological_models/restrained_grazing/` (`model.py` gains μ and an early stop for
  lineage trials; `run.py` gains `step2`).

## Model changes

Step 1's model (PREREG.md, R1-R9) is unchanged, plus:

- **Mutation:** at each birth the offspring takes the other type with probability μ. With μ = 0 the model and its
  random stream are exactly step 1's (tested by replaying step-1 runs).
- **Early stop (lineage trials only):** a run may stop at the end of the first step in which the watched type or the
  other type has no living forager.

## Part A: invasion trials (repeated single-mutant introductions)

- **Burn-in:** 40 foragers of the resident type, μ = 0, 20,000 steps, from a fresh start (step-1 initial state).
  40 burn-in seeds per arm. A burn-in whose population is extinct at step 20,000 is dropped (counted, see V1).
- **Introduction:** from each surviving burn-in state, 50 trials: one living forager chosen at random switches to
  the invading type; the run continues with μ = 0 for at most H = 200,000 steps, stopping early when either type has
  no living forager. Outcome: **fixed** (the resident type is extinct and the invader's line alive), **lost**
  (invader extinct), **unresolved** (both alive at H), or **extinct** (no forager alive). ρ = fixed / trials.
- **Neutral baseline:** the same trial in a world where both types have the resident's harvest rate, so the switched
  forager differs only by its label. Expected ρ about 1/N.

| Trial arm | World | Resident → invader | Harvest rates (R / U) | Offspring |
| --- | --- | --- | --- | --- |
| D_P_near / D_P_rand | w = 4, g = 5 | restrained → unrestrained | 0.5 / 0.99 | next to parent / random |
| D_N_near / D_N_rand | w = 4, g = 5 | restrained → label | 0.5 / 0.5 | next to parent / random |
| D_W_near / D_W_rand | w = 8, g = 5 | restrained → unrestrained | 0.5 / 0.99 | next to parent / random |
| D_NW_near / D_NW_rand | w = 8, g = 5 | restrained → label | 0.5 / 0.5 | next to parent / random |
| R_P_near / R_P_rand | w = 4, g = 5 | unrestrained → restrained | 0.5 / 0.99 | next to parent / random |
| R_N_near / R_N_rand | w = 4, g = 5 | unrestrained → label | 0.99 / 0.99 | next to parent / random |

W (w = 8, g = 5) is the mechanism-off control: patches too wide for the effect (step 1: restraint lost in 10 of 10
seeds in both placements, pure over-grazers viable in 5 of 5). Widening the patches also changes patch number and
travel geometry, so W removes the effect, not one isolated cause; causal wording stays hedged.

## Part B: maintenance with recurrent mutation

μ = 0.01, 100,000 steps, 20 seeds per arm, starts **common** (36 restrained, 4 unrestrained) and **rare** (4, 36).
Long-run window = steps 50,001-100,000; end window = steps 95,001-100,000; D share of a window = mean of
U / (R + U) over its steps with a forager alive.

- A run **keeps over-grazers down** if: foragers are alive at step 100,000, the mean population in the long-run
  window is at least 40 and at the last step at least 20, and the D share is at most 0.25 in both windows.
- A run shows **over-grazer takeover** if foragers are alive at step 100,000 and the D share is at least 0.75 in both
  windows. An extinct run is not a takeover.
- Arms: M_P_near, M_P_rand (w = 4, g = 5), M_W_near, M_W_rand (w = 8, g = 5), both starts. Descriptive: M_N_near,
  M_N_rand (equal rates 0.5 / 0.5), the uniform world U, μ = 0.05 in the P cell, and the P cells (3, 3), (3, 4),
  (4, 4).

## Verdicts (per offspring placement: near, rand)

ρ = fixed / trials (unresolved and extinct count as not fixed). Comparisons of ρ between two arms are one-sided
**permutation tests over burn-ins** (the 50 trials from one burn-in share its state, so the burn-in is the unit):
the statistic is the difference in pooled ρ, burn-in labels are permuted between the two arms 10,000 times (fixed
generator seed 0), p = (count of permuted differences at least as extreme + 1) / 10,001, and p < 0.01 is
required.

- **Level 2 MET** if all hold:
  - **I2 (rare over-grazers selected out):** ρ(D_P) < ρ(D_N).
  - **M2 (maintenance):** M_P common keeps over-grazers down in at least 15 of 20 runs.
  - **C (mechanism off, invaders take over):** ρ(D_W) > ρ(D_NW), and M_W common shows takeover in at least 15 of
    20 runs.
- **Level 1 MET** if all hold:
  - **I1a:** ρ(R_P) > ρ(R_N) (a rare restrainer fixes more often than a neutral mutant), and ρ(R_P) > 1/N with N
    the mean resident population at the end of the R_P burn-ins (point estimate).
  - **I1b:** ρ(R_P) > ρ(D_P) (more often than over-grazers take over).
  - **M1 (increase and persistence while over-grazers keep arising):** M_P rare keeps over-grazers down in at least
    15 of 20 runs.
  - **C** as above.

The placement with offspring next to the parent is the model as published. Random placement removes natal
proximity (offspring next to their parent); it does not rule out other assortment that arises from movement.

**Scope:** a MET holds for the named invader (an unconditional over-grazer that takes 99%), this cell and the
registered horizons; it does not imply a general ESS. This model has only two fixed types; it has no other cheaters.

## Validity (checked before the verdicts are read)

- **V1:** in every trial arm at least 30 of the 40 burn-ins survive, and at most 5% of trials end unresolved;
  otherwise the verdicts that use that arm are **INVALID**.
- **V2:** in the neutral arms ρ lies between 0.25/N and 4/N, with N the mean resident population at the end of the
  burn-ins (a check that the label-only baseline behaves like a neutral mutant); otherwise **INVALID** for the
  verdicts using it.
- **V3:** M_W common extinct in at most 5 of 20 runs; otherwise the control is uninformative and the verdicts are
  **INVALID**.

## Reported, not judged

Per arm: trial outcome counts, mean time to loss and to fixation, share of trials in which the invader's line ever
reaches half the population; per maintenance arm: D share, population, births per step, extinctions; all
descriptive cells.

## Budget and stops

- Trials: 12 arms × 2,000. Maintenance: about 30 arm-start combinations × 20 runs of 100,000 steps (about 2 s each).
  Expected well under an hour on 30 workers. Kill rule: stop if the projected time after the first 100 tasks
  exceeds 4 hours.
- Tests before the run (μ = 0 replays step 1; mutation rate; early stop; trial outcome classes; window shares; every
  verdict rule at its boundary) and a Codex review of the code.
- **Hard stop:** one registered batch. If the verdicts are not met, no retuning of μ, cells, bars or horizons
  without the user.
