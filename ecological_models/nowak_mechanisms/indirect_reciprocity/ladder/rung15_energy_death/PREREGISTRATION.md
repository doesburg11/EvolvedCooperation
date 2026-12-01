# Rung 15: death by starvation or background risk, pre-registration (2026-12-01)

**Status: design agreed with the user 2026-12-01 (the survivor target floor(n / 2) is removed: individuals die when
their energy falls below θ = 1 or, with probability 0.1 per time step, from a background risk: option B at 10%, chosen after
the screen below), on the agreed route to PPG, before the model copy or any registered run.** Step after rung 14
(foraging movement, met 100/100). An explicit, dated exception to the earlier stops for this one step; all earlier
results stand.

## Change from rung 14: no survivor target

Setting: rung 14 exactly (k = 10, b/c 3, s = 0.1, q = 0.8, o = 0.5, e = 0.1, a = 0.02, μ = 0.001 per offspring,
empathy 0.75, survivor memory, private views, energy store λ = 0.5, starvation θ = 1, births paid at κ = 4 into free
cells, 50 × 40 torus, capacity K = 2,000, recipients among the 8 neighbouring cells, observation by the donor's
neighbours only, food F = 2,000 units per step on random cells with stock capped at 4, eating before play, help paid
from the store with inability judged as refusal, births next to the parent, foraging movement, extinction below 3;
start 10/80/10 of 2,000; 4,000 time steps (the former "generations"); test and shuffled arms; main condition only).

**The change:** in rung 14, of the individuals that are not starved (energy ≥ θ), at most floor(n / 2) survive,
chosen at random. In rung 15 there is **no survivor target**: each non-starved individual survives the time step
independently with probability 1 − p, **p = 0.1** (background death); starved individuals die as before. Births fill
free cells as far as parents' energy pays (rung 14's rule: n_rep = min(K − S, Σ budgets)). **Reproduction eligibility
is unchanged from rung 14:** budgets and parents are drawn from the whole population of the step (before survival
identities are chosen), so an individual can fund offspring in the step in which it dies (starvation or background).

**Implementation and frozen order of draws.** For pdeath ≥ 0, at the point of rung 14's survivor-count draw, rung 14's
gate (draw only if U > floor(n / 2)) is not used: the survivor counts are always drawn per strategy block as binomials,
in the order ALLD, ALLC, DISC: S_b = Binomial(U_b, 1 − p), with U_b the block's non-starved count, using numba's
`np.random.binomial` (no call when U_b = 0; with p = 0 or p = 1 the call consumes no random number in this
environment, numba 0.68.1, which the tests assert). Then rung 14's budget, parent and mutation draws; then, if the next
population is at least 3, rung 14's unchanged identity draw (`remap_sp` → `select_survivors`: uniform among the
block's non-starved, survivors in rung 14's order) and spatial step; otherwise extinction cleanup without identity or
spatial draws. For one block, P(survivors = A) = C(U, j) r^j (1 − r)^(U − j) / C(U, j) = r^j (1 − r)^(U − j) for any
set A of size j (r = 1 − p), so the result is distributed exactly as independent survival per non-starved individual;
it is not same-seed identical to a loop of individual Bernoulli draws. pdeath must be finite and in [0, 1] (NaN and
values above 1 rejected); negative values select the rung 14 branch with its old checks and old column meaning.

**Code.** A copy of rung 14's model with a parameter `pdeath`; **`pdeath < 0` is an explicit branch that reproduces
rung 14's `run_sp` (ro = 1, fcap = 4, share = True, forage = True) exactly on the same seed** (rung 14's 72 audit
columns, counts, counters, energies, histograms, positions, stocks, random stream afterwards, including an extinct
run). `pdeath = 0.1` is the registered treatment. **In-model checks** (pdeath ≥ 0; any failure → invalid): rung 14's
starvation check (starved ⇔ energy < θ, non-starved counts per block) with the survivor rule replaced by 0 ≤ S_b ≤
U_b per block; every other check of rung 14 unchanged, including `remap_sp`'s identity checks (survivors only among
the non-starved). Rung 14's free-space record keeps its columns, with the column that held the target floor(n / 2) now
holding U = U_ALLD + U_ALLC + U_DISC (the non-starved count). **Runner's validator:** rung 14's, with both of its
half-population rules replaced: the target column equals n(g) − starved (summed over strategies) instead of
floor(n / 2), and the survivor total is no longer required to equal min(floor(n / 2), U); S_b ≤ U_b per block and all
other accounting (survivor total column, vacancies, budgets, transfers, extinction) unchanged; plus each saved run
records pdeath = 0.1. **Reported** (not tested): background deaths U − S per step (terminal cleanup below 3 counted
separately), starvation deaths, turnover = births / n(g) pooled over active steps of an arm (none if no active step),
its inverse as a replacement-time proxy (not mean age), and majority starvation computed directly as starved > n(g) / 2
(rung 14's summary compared the target column, which no longer means floor(n / 2)).

**Tests before the run.** `pdeath < 0` equals rung 14 (both arms, stream state, positions, stocks, an extinct run); an
independent oracle of whole transitions with binomial survival, extending rung 14's oracle; scripted cases: p = 0 keeps
every non-starved individual (no draws), p = 1 kills every one (all binomials 0), an empty block makes no draw, starved
individuals never survive; p = 0 and p = 1 consume no random number (next random number asserted); fixed-input
statistical tests with tolerances fixed in the test code: the survivor-count distribution per block (mean and variance
of Binomial(U, 0.9)), within-block joint survival of two given individuals (0.81), and independence across blocks
(correlation of block counts near 0); cases with U ≤ floor(n / 2), S = 0, S = U, empty blocks and extinction; the
oracle constructs counts and identities with its own code, not the model's sampler; corruption tests (a survivor count above U_b, a starved survivor,
a wrong target column) caught by the checks or the validator; rung 14's tests retargeted.

## Screen (before this registration)

`probe_death.py`, `probe_output.txt`: rung 14's simplified probe (not draw-identical), 4 seeds per cell, 1,500 steps,
rung 14's half-survive rule as reference, starvation only, and background death 5% and 10%. Starvation only: the grid
filled (2,000) and births almost stopped in the test arm (about 0.0005 per individual per step; cooperators 0.98-0.99);
excluded as a weak test. Background 10%: test arm cooperators 0.999 over steps 1,001-1,500 in every run, population
2,000 (full), about 0.12 births per individual per step; shuffled arm cooperators ≤ 0.1%, population about 1,077,
about 0.20 births per individual per step. Background 5%: similar, about 0.06 births per step in the test arm.

## Test and criteria

Test and shuffled arms, 100 runs each, **seeds 5300-5399** (fresh). Endpoints as rung 14 (cooperator share among the
living ≥ 0.8 in state 1,000 and mean ≥ 0.8 over states 3,001-4,000; an extinct run fails both). **Met** if at least
80/100 test runs meet both endpoints and the shuffled arm meets each endpoint in at most 20/100. Rung 5a's validity
rules, heartbeat watcher and one-repair rule. **Compute:** launch gate 200 projected CPU-hours (benchmark seed 9999,
test arm, 100 steps from the start), watcher 320 CPU-hours.

**Reported, not tested:** rung 14's summaries; background deaths, starvation deaths and births per step; strategy
shares; population size; extinctions. Comparisons with rung 14 are descriptive, across different seeds.

## Hard stop

This one step. A valid **not met** ends it; no other background rate, death rule, settings, seeds or conditions. A
pass allows a proposal for the next step on the agreed route (prey as large catches), which needs the user's
agreement.

## Interpretation limits

Maintenance from a cooperative start over 4,000 steps at this setting. With background death 0.1 and a full grid,
turnover is about a quarter of rung 14's (about 0.12 births per individual per step against 0.5 in the screen), so
4,000 steps hold fewer generations' worth of births than earlier rungs; the endpoints are in steps, not generations.
The background rate stands in for causes of death outside the model (for example predation) and was chosen after a
screen in which starvation alone nearly stopped births. Cumulative births per individual over 4,000 steps are about 480
(at 0.12 per step) against about 2,000 in rung 14; these are replacement exposures, not lineage generations, and will
be reported per arm. Longer lives also change how long views are kept and the ecology, so this is not rung 14 slowed
down. Individuals can reproduce in the step in which they die. Each help creates 0.2 units of stored energy (b / c = 3
assumed). The shuffled arm tests whether cooperation persists without recipient-specific reputation use under the same
rules; its global target z is often an individual the donor never observed, so the contrast changes the history and
relevance of the consulted opinion together; an extinct shuffled run counts as failing. A pass is consistent with
recipient-specific consultation contributing under these rules; it does not isolate reputation accuracy or locality
and does not exclude kin, assortment or local-competition effects or their interaction with reputations. ALLC counts
as cooperative. Conditional on the screened choices (cap 4, option A of rung 13, option A of rung 14, p = 0.1). Not
recovery, spread from rare or indefinite stability.

## Forecast (mine, before any data)

Met: 85%. Shuffled arm meeting either endpoint in more than 20 runs: 3%. Test-arm late-window mean population at least
1,990: 85%. Test-arm births per individual per step between 0.08 and 0.16: 75%.

## Outcome (2026-12-01)

**Met:** test 100/100 on both endpoints, shuffled 0/100 and 0/100, no extinctions; see `RESULTS.md`.
