# Rung 6d theory screen: births cost energy (2026-11-29, calculation only, not yet reviewed)

**Candidate step.** On rung 6c (energy store, λ = 0.5, N = 2,000), a parent pays κ energy per offspring, deducted
from the energy it carries if it survives. `theory.py` (type-conditioned mean field; check: κ = 0 reproduces the
rung 6c screen). Output `theory_output.txt`.

| κ | μ 0.001: cooperators late; final ALLC / DISC / ALLD | Mean energy ALLC / DISC / ALLD |
| --- | --- | --- |
| 0 (rung 6c) | 0.991; 0.079 / 0.912 / 0.009 | 2.12 / 2.19 / 1.53 |
| 1 | 0.991; 0.079 / 0.912 / 0.009 | 1.96 / 2.03 / 1.37 |
| 2 | 0.991; 0.079 / 0.912 / 0.009 | 1.79 / 1.86 / 1.21 |

**Reading.** In this closure the cost lowers every type's energy by almost the same amount (each type has about the
same expected births per individual, about 0.5), so the weight differences between types, and with them selection,
do not change: the composition is identical to three decimals for every κ. A per-type mean field cannot see the
individual-level feedback the cost is meant to add (a prolific parent starts its next generation poorer).

**Design problem.** A parent's births in one generation are not bounded in a simple way (offspring are drawn from all
parents), so with a cost per offspring an individual's energy has no fixed lower bound and its reproduction weight
1 + s × energy could become non-positive. A real constraint would need a rule such as "a parent must hold at least κ
to have an offspring", which means drawing parents individually and changes the reproduction step more than one small
ingredient.
