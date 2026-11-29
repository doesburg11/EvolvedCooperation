# Rung 6d2 theory screen: births that need energy (2026-11-29)

**Background.** The rung 6d screen (`../rung6d_birth_cost/THEORY_SCREEN_BIRTH_COST.md`) showed that a flat cost per
offspring changes nothing in a per-type mean field and has no lower bound on energy. Rung 6d1 (met, 20/20) draws
parents individually, so each individual's births are known: about 61% have none per generation, 30% one, 9% two or
more (maximum 8).

**Design (proposal).** A parent must **hold at least κ energy for each offspring it has**: during the parent draw each
individual has a budget floor(E / κ) of possible births (E its reproduction energy); a parent whose budget is used up
is no longer eligible (its weight drops to 0 for the rest of the draw); each birth deducts κ from the energy the parent
carries if it survives. So a parent with funded births keeps ≥ 0 energy after paying; everyone else keeps the existing
bound E ≥ −c / (1 − λ). **Shortfall rule:** the population size is fixed until the "births into free space" rung, so
if all budgets are used up before the n_rep offspring are drawn, the remaining offspring are drawn by weight from all
individuals without a cost ("unfunded births", counted and reported).

**Exploratory probe (not registered, `probe_energy.py`, output `probe_output.txt`):** individual energy at
reproduction in rung 6d1's model (N = 500, 4 runs, seeds 9100-9103; 20 snapshots per run at generations 550, 600, ..., 1,500):

| Strategy | Mean energy | 10th / 50th / 90th percentile | Share below κ = 0.5 / 1 / 1.5 / 2 |
| --- | --- | --- | --- |
| ALLC | 2.12 | 0.80 / 2.00 / 3.55 | 0.04 / 0.14 / 0.28 / 0.47 |
| DISC | 2.19 | 0.80 / 2.10 / 3.65 | 0.04 / 0.13 / 0.27 / 0.44 |
| ALLD | 1.47 | 0.60 / 1.49 / 2.40 | 0.06 / 0.28 / 0.50 / 0.76 |

**Reading (a hypothesis).** A threshold excludes defectors more often than cooperators in this baseline sample,
because defectors carry less energy, which suggests the rule could strengthen selection against ALLD in the
cooperative state; budget exhaustion and the shortfall subsidy may change that. With **κ = 1**, about 13% of DISC and 28% of
ALLD would be barred in a given generation, and the baseline sampled budget (about 1.7 births per individual on
average) far exceeds the 0.5 births per individual needed; capacity under the rule itself is not measured. The probe
is test-arm only and says nothing about the shuffled arm. A mean-energy-only closure cannot represent individual
budgets (an energy-distribution model could), so there is no deterministic prediction.
