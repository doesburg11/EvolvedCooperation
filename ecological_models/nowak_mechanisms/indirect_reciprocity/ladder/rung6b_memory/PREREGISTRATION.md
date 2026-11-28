# Rung 6b: survivor memory, pre-registration (2026-11-28)

**Outcome (2026-11-28): MET, 82/100 test against 0/100 shuffled (rung 6a without memory: 82/100). See `RESULTS.md`.**

**Status: agreed with the user 2026-11-28, before the model copy or any run.** Second small ecological step, after rung 6a (overlapping generations, met narrowly,
82/100). If agreed, an explicit, dated exception to the earlier stops for this one step; all earlier results stand.

## Change from rung 6a: one ingredient

Setting: rung 6a exactly (N = 1,000, k = 10, b/c 3, s = 0.1, q = 0.8, o = 0.5, e = 0.1, a = 0.02, μ = 0.001 per
offspring, empathy p = 0.75 per observation, half the population replaced each generation with random,
strategy-blind survivors, start 10% ALLC / 80% DISC / 10% ALLD, 4,000 generations, endpoints at generation 1,000 and
over generations 3,001-4,000, test and shuffled arms, main condition only). **The only change:** a survivor keeps its
views of the other survivors into the next generation. Every view held by a newborn, and every view about a newborn,
starts good, as every view did in rung 6a. Generation 1 starts all good.

**Identities.** Rung 6a tracks only strategy counts (individuals are laid out in blocks ALLD, ALLC, DISC). Rung 6b
also tracks which individuals survive:

1. survivor counts per strategy are drawn exactly as in rung 6a (`draw_survivors`), then offspring and their
   mutation, exactly as in rung 6a;
2. **then** the surviving individuals: for each old block in the order ALLD, ALLC, DISC, with B its size, S its
   survivor count and `idx` its old indices in ascending order: if 0 < S < B, for i = 0, ..., S − 1:
   `j = i + np.random.randint(0, B − i)`, swap `idx[i]` and `idx[j]`; the survivors are `idx[0:S]` in that order. If
   S = 0 or S = B no draw is made (no survivors, or the whole block in ascending order). Same seeded stream. With
   memory off this whole step is skipped (no draws) and the original reset is kept, so the memory-off path equals
   rung 6a's;
3. new layout: blocks `[ALLD survivors, mutated ALLD offspring]`, then `[ALLC survivors, ALLC offspring]`, then
   `[DISC survivors, DISC offspring]` (consistent with rung 6a's counts; an offspring's block is its strategy after
   mutation);
4. new views, built from the unchanged old matrix into a separate matrix: VT_new[t, w] = VT_old[t_old, w_old] if both
   t and w are survivors (t ≠ w), otherwise good; the diagonal is fixed at zero and never consulted for decisions or
   assessment.

Payoffs are earned anew each generation. The reset at the start of `play` is replaced by the step above, and
`play`'s running good-view totals per strategy (`gtype`) are initialised from the actual off-diagonal views instead of
assuming all good; the existing good-view statistics stay generation-1-only, as in rung 6a, so the runner's bounds and
denominators are unchanged.

**Code.** A copy of rung 6a's model (`rung6b_memory/model.py`) with the identity step and a `memory` flag (off
reproduces rung 6a). **In-model check** at every transition: survivor indices are unique, in range and in their old
strategy block, with counts equal to the drawn survivor counts; every carried off-diagonal view equals the old view of
the same pair; every other off-diagonal view is good; the number of carried pairs equals S(S − 1) (249,500 for S =
500); any mismatch → invalid. New reported counters, accumulated over the transitions into generations 2 onwards:
carried pairs, and carried good views and carried pairs per target strategy (denominator S_type × (S − 1)); a zero
denominator is reported as undefined; generation 1 has no carried pairs. A copy of rung 6a's runner with `memory` on, seeds and data
folder.

**Tests before the run.** Memory off reproduces rung 6a's `run` exactly on the same seed (counts, audit, counters);
an independent plain-Python reference of the remapping (survivor choice given the draws, new layout, carried and
reset views) matches the model on scripted cases, including survivors next to mutated offspring (survivors never
mutate) and a block with no survivors; survivor identity draws are uniform within a block (frozen sampling test, seed 23:
20,000 draws of 3 from a block of 8: each index with frequency 3/8 within 0.01, each unordered pair with frequency
3/28 within 0.01); scripted cases with asymmetric carried views, all or zero survivors and an empty strategy block;
memory off equals rung 6a across both arms, several generations and heartbeat chunk boundaries; corruption tests (a
carried view altered, a newborn view carried, a transposed view, a wrong block mapping, a duplicated survivor index)
are caught by the check.

## Test and criteria

Test and shuffled arms, 100 runs each, **seeds 3800-3899** (fresh). **Met** if at least 80/100 test runs meet both
endpoints (cooperators ≥ 0.8 at generation 1,000, and mean cooperators ≥ 0.8 over generations 3,001-4,000) and the
shuffled arm meets each endpoint in at most 20/100. Rung 5a's validity rules, in-model checks, heartbeat watcher and
one-repair rule; rung 6a's accounting checks. **Compute:** the launch gate benchmarks the memory-on implementation
(main start, test arm, seed 9999, 100 generations) and projects 200 runs of 4,000 generations; launch only if the
projection is at most 50 CPU-hours; the watcher stops the stage at **80 CPU-hours**. Rationale: on rung 6a the
parallel runs used 51.3 / 32.0 ≈ 1.6 times the single-process benchmark (parallel-run overhead, not a measured
memory cost).

**Theory screen (mean field, type-conditioned carry):** at μ = 0.001 cooperators 0.988 (rung 6a: 0.986); at μ =
0.004 cooperators 0.897 with memory against 0.058 without. The screen has not predicted simulated pass rates
(rung 6a: same mean-field values as rung 5c, yet 82 against 92/100).

**Reported, not tested:** rung 6a's reported summaries (any comparison with rung 6a's 82/100 is descriptive,
across different seeds, not a registered test); the carried-pair counts and the share of carried views that
are good, per target strategy (in particular about ALLD).

## Hard stop

This one step. A valid **not met** ends it; no other settings, seeds or conditions. A pass allows a proposal for the
next small ecological step, which needs the user's agreement.

## Interpretation limits

Maintenance from a cooperative start over a horizon of equal births at this setting. Survival stays random and
payoff-blind; only survivor-survivor views persist; newborn-held and newborn-targeted views start good. Not recovery, spread from
rare or indefinite stability.

## Forecast (mine, before any data)

Met: 70%. Test runs meeting both endpoints higher than rung 6a's 82: 55%.
