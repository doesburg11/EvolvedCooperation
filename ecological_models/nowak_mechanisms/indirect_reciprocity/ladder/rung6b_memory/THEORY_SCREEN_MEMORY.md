# Rung 6b theory screen: survivor memory (2026-11-28, calculation only)

**Step.** On rung 6a's met setting (half the population survives each generation; private views, mutation 0.001,
empathy 0.75), survivors keep their views of other survivors into the next generation. Every view held by or about a
newborn starts good, as before. `theory.py`: rung 5c's mixed record dynamics with a carried start; the carried share
for each strategy is type-conditioned (Codex review): m_i = (1 − r)² × x_prev,i / x_cur,i. Check: with memory off,
the screen reproduces rung 6a's (Codex reproduced the full rung 6a row). Output `theory_output.txt`.

| Survivor memory | Cooperators gen 1,000 / gens 3,001-4,000 (μ 0.001) | Final ALLC / DISC / ALLD | Shuffled | μ 0.004: cooperators late (4,000 and 8,000 generations) |
| --- | --- | --- | --- | --- |
| Off (rung 6a) | 0.986 / 0.986 | 0.095 / 0.891 / 0.014 | 0.014 | 0.058 / 0.058 (collapse) |
| On | 0.988 / 0.988 | 0.095 / 0.893 / 0.012 | 0.014 | **0.897 / 0.897** |

**Reading.** At the base mutation rate the two are almost identical. At four times the mutation rate, beyond
rung 6a's mean-field cliff (0.0039), this deterministic closure keeps a cooperative mix (ALLC 0.18, DISC 0.72, ALLD
0.10) with memory, and collapses without it. A likely reason: without memory, every surviving defector starts each
generation with a fresh good name; with memory, part of its bad reputation carries over. So memory adds margin in
the screen.

**Limits.** This is a deterministic closure from 10/80/10, not stochastic maintenance or a survival probability; the
type-conditioned carried share treats a strategy's survivors as one pool; and the screen has not predicted simulated
pass rates on this ladder (rung 6a: same mean-field values as rung 5c, yet 82 against 92/100).

**Proposed rung 6b (not agreed):** rung 6a exactly, plus survivor memory; seeds fresh; same horizon, endpoints and
pass rule; CPU limit set from the measured ratio (about 1.6 × the projection); hard stop one step.
