# Rung 6c theory screen: an energy store (2026-11-29, calculation only)

**Step (smallest energy version).** On rung 6b (now at N = 2,000: half survives each generation, survivor memory,
private views, mutation 0.001, empathy 0.75), each individual's energy at reproduction is its payoff this generation
plus λ times its energy at the previous reproduction if it survived; newborns start with zero; reproduction weights
are 1 + s × energy instead of 1 + s × payoff. Survival stays random. `theory.py` (type-conditioned mean energy; check:
λ = 0 reproduces the rung 6b screen). Reviewed by Codex (gpt-6.1-sol, medium). Output `theory_output.txt`.

| λ | μ 0.001: cooperators late | μ 0.004 | μ 0.008 | Shuffled (μ 0.001) |
| --- | --- | --- | --- | --- |
| 0 (rung 6b) | 0.988 | 0.897 | 0.120 | 0.014 |
| 0.5 | 0.991 | 0.936 | 0.090 | 0.011 |
| 1 | 0.994 | 0.962 | 0.830 | 0.007 |

**Reading.** In this closure, carrying energy strengthens selection on long-run payoffs. In this closure it adds margin at μ = 0.001
and 0.004 (more so with λ = 1); at μ = 0.008, λ = 0.5 is slightly worse than none (0.090 against 0.120) while λ = 1
holds. **Positivity:** with λ = 1, a long-lived survivor with persistent negative payoffs could reach arbitrarily low
energy, so 1 + s × energy has no uniform lower bound and could become non-positive in a simulation. With λ = 0.5,
energy ≥ −c / (1 − λ) = −2, so every individual weight stays ≥ 0.8 (s = 0.1, c = 1): **λ = 0.5 is positivity-safe**.
The screen's minimum weight is over type means and says nothing about individuals.

**Limits.** Deterministic closure; the check only confirms λ = 0; age and energy heterogeneity are not modelled; the
screen has not predicted simulated pass rates.

**Proposed rung 6c (not agreed):** rung 6b at N = 2,000, plus the energy store with λ = 0.5; fresh seeds; same
horizon, endpoints and pass rule; compute as the N = 2,000 run (previous run: 7.9 wall-hours; new runtime subject to the benchmark); hard stop one step.
