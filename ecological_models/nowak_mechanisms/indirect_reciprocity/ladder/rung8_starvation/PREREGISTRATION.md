# Rung 8: starvation, pre-registration (2026-11-30)

**Outcome (2026-12-01): MET, 100/100 test against 0/100 shuffled. See `RESULTS.md`.**

**Status: agreed with the user 2026-11-30 (θ = 1), before the model copy or any run.** Step after rung 7 (food from
the environment, met 100/100). An explicit, dated exception to the earlier stops for this one step; all earlier
results stand.

## Change from rung 7: one ingredient

Setting: rung 7 exactly (N = 2,000, k = 10, b/c 3, s = 0.1, q = 0.8, o = 0.5, e = 0.1, a = 0.02, μ = 0.001 per
offspring, empathy 0.75, survivor memory, private views, energy store λ = 0.5, parents drawn individually, births
need energy κ = 1 with the shortfall rule, food F = 2,000 units per generation; start 10/80/10; 4,000 generations;
endpoints at generation 1,000 and over generations 3,001-4,000; test and shuffled arms; main condition only).
**The only change:** survival depends on energy. With **θ = 1**:

1. After the energy update (play → food → energy, as rung 7), individual i **starves** if E_i < θ (E_i its pre-cost
   reproduction energy). Starved individuals cannot survive into the next generation. Reproduction is rung 7's,
   unchanged: with θ = κ = 1 a starved individual has budget floor(E_i) = 0, so it cannot **fund** a birth (the model
   checks this), but rung 7's shortfall rule (when no budget is left, remaining births are unfunded and drawn by
   weight from all individuals) still includes starved individuals as possible parents. Such births are counted as
   unfunded and reported; removing that fallback is left to the free-space rung.
2. **Survivor counts:** let U_ALLD, U_ALLC, U_DISC be the non-starved counts and U their sum. If U > N / 2, the
   survivor counts are drawn exactly as rung 7's `draw_survivors` but over the non-starved counts (sequential
   hypergeometric draws ALLD, then ALLC among the rest, S = N / 2). If U ≤ N / 2, every non-starved individual
   survives (S = U, no draw).
3. **Births:** n_rep(g) = N − S births this generation, drawn as rung 7 (budgeted parent draw, shortfall rule,
   mutation) with n_rep(g) in place of the fixed N / 2. So the population size stays N; the number of births varies
   only when more than half starve.
4. **Survivor identities:** as rung 6b's partial Fisher-Yates within each old strategy block, but over the block's
   **non-starved** indices in ascending order (draws only if 0 < S_block < U_block). Views and energy are remapped as
   before.

Order: play → food → energy → starvation flags → survivor counts → parent draws → mutation → survivor identities and
remap (rung 7's order with the flags inserted; no new random draws except through the changed counts).

**Code.** A copy of rung 7's model with a `starve` flag and θ. **starve off is an explicit branch** that reproduces
rung 7's `run` exactly on the same seed (counts, audit, counters, energies, food, histograms, random stream
afterwards). **In-model checks** every generation: starved ⇔ E < θ; no survivor is starved; survivor counts per
strategy ≤ non-starved counts and sum to min(N / 2, U); births sum to N − S; with θ ≤ κ every starved individual has
budget 0; unfunded births only after all budgets are used (rung 7's rule); rung 7's food, energy, budget, births, transfer and remap checks with the variable birth count; any failure
→ **invalid**. **Reported** (four appended audit columns, 47 in all): starved individuals per strategy and unfunded births with a starved parent, per
generation; the validator checks starved ≤ the strategy's count, survivors ≤ its non-starved count, and offspring +
survivors = N. Reported summaries: starved share per strategy, generations with U ≤ N / 2, rung 7's summaries.
A copy of rung 7's runner with θ = 1, seeds 4600-4699, its own data folder and attempt marker; launch gate 200,
watcher 320 CPU-hours.

**Tests before the run.** starve off equals rung 7 (both arms, several chunk sizes, stream state); an independent
generation-level oracle (as rung 7's, with starvation) compared after each generation (counts, food, energies, views,
starved flags, next random number), including a scripted case with U ≤ N / 2 (high θ); survivor identities uniform
over the non-starved within a block (frozen sampling test: seed 41, 20,000 draws of 3 among the 6 non-starved of a
block of 8, each non-starved index within 0.01 of 1/2, starved indices never chosen); corruption tests (a starved
survivor, a wrong survivor total, births not equal to N − S, a starved individual with budget) caught by the checks
or the validator; a scripted shortfall case (more births than budgets) in which unfunded births may come from
starved parents, matching the oracle.

## Test and criteria

Test and shuffled arms, **100 runs each, seeds 4600-4699** (fresh). **Met** if at least 80/100 test runs meet both
endpoints and the shuffled arm meets each endpoint in at most 20/100. Rung 5a's validity rules, heartbeat watcher and
one-repair rule; rung 7's checks.

**Theory screen** (`THEORY_SCREEN_STARVATION.md`, exploratory probe, not a forecast): in rung 7's cooperative state
about 5% of discriminators and 7% of defectors fall below θ = 1; no deterministic prediction.

**Reported, not tested:** starved shares per strategy and arm, generations with more than half starving, unfunded births (and those with a starved parent), rung 7's
summaries; comparisons with rung 7 are descriptive, across different seeds.

## Hard stop

This one step. A valid **not met** ends it; no other θ, settings, seeds or conditions. A pass allows a proposal for
the next step (births into free space), which needs the user's agreement.

## Interpretation limits

Maintenance from a cooperative start at this setting. The population size stays fixed (extra births fill the places
of starved individuals when more than half starve); survival among the non-starved is random. Not recovery, spread
from rare or indefinite stability.

## Forecast (mine, before any data)

Met: 85%.

## Amendment A1 and technical repair (2026-11-30, before any result)

Attempt 1 was launched at 17:54 CET (commit a00d787). Its benchmark projected 194.8 CPU-hours, just under the 200-hour
launch gate, but the machine was then running another, unrelated 28-process job (load average about 34 on 32
cores); rung 7 had used 1.68 times its projection on an idle machine, which predicted about 325 CPU-hours, above the
320-hour watcher limit, so the stage would probably have stopped with no verdict. I stopped attempt 1 seven seconds
after launch; **0 of 200 runs had finished and no outcome was read**. Its files are kept in `data/attempt1_aborted/`.

**Repair:** attempt 2 reruns the frozen design exactly (same seeds, settings, endpoints, criteria and CPU limits)
once the other job has finished and the machine is idle. This is the step's one documented technical repair.
