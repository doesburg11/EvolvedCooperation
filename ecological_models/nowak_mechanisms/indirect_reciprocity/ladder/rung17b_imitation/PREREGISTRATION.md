# Rung 17b: lifetime imitation and the spread of discrimination from rare, pre-registration (2026-12-02)

**Status: agreed with the user 2026-12-02 (option 1 after the screens), before the model change or any registered
run; revised per Codex review before any code.** Follow-up to rung 17a2 (met 100/100; unconditional share 0.000). Screens (not tests; `probe_imitation.py`,
`probe_output.txt`, `probe_rare_output.txt`, `probe_low_output.txt`, 4 seeds, 2,000 steps) did not establish an
improvement from imitation at maintenance (17a2's start) or at discriminator starts of 5-35% (takeover without imitation in 4/4 runs
per cell; with imitation 3/4 at P = 0.05 and 0.2 from 5%). At starts of 0.5 / 1 / 2% (rest defectors), takeovers were 0/4 vs 1/4, 2/4 vs 2/4 and 2/4 vs 3/4 for
P = 0 vs P = 0.2 (4/12 vs 6/12, within noise). This rung tests the one setting the screens left open.

## Question

Does lifetime imitation of more successful neighbours raise the probability that discriminators, starting rare
(2%), take over? Not maintenance, not emergence from zero, not recovery.

## Setting

Rung 17a2 exactly (`../rung17a2_random_placement/PREREGISTRATION.md`: rung 17a's setting with heritable g and b,
μ = 0.001, σ = 0.05, offspring placed in a uniformly random order; 4,000 steps; labels are founder lineages never
mutated), except the **start: 2% discriminators (40 individuals, genes (1, 0)), 98% defectors (1,960, genes (0, 0)),
no unconditional helpers**, positions uniformly random (17a2's first draws, unchanged).

## Change from rung 17a2: imitation (flag `imit_p`)

If P = 0 the step is skipped entirely (no snapshot, no draws). Otherwise, at the end of each live transition
(every transition whose next population is at least 3, including the last one, 4,000), after rung 17a2's whole spatial step (survivor cells, offspring placement in
shuffled order, gene inheritance and mutation in ascending t, movement) and before the gene state of the new step is
recorded: a snapshot (G0, B0) of all genes is taken; then for each living individual i in ascending index:
1. one `random()` draw u1; if u1 ≥ P, nothing more for i (no further draws);
2. otherwise i's 8 Moore neighbour cells are listed in `neighbours()` order (dy outer, dx inner, −1..1, wrapped,
   centre skipped); the occupied ones in that order are the candidates; if none, nothing more (no further draws);
3. otherwise one `randint(0, k)` picks j among the k candidates;
4. d = E_j − E_i, with E the carried energy of the new step (survivors: post-cost energy, 17a2's Ecar; newborns 0);
   if d > 0, one `random()` draw u2, and i copies (g, b) := (G0_j, B0_j) if u2 < min(1, d / 4) (4 = κ, the birth
   cost; u2 < 1 always copies when d ≥ 4); if d ≤ 0 no further draw. Both genes are copied together; a copy
   counts even if the copied values equal i's own.

Copies use the snapshot, so the order of i does not change who copies what (only the draw assignment). Labels,
energies, positions and views are unchanged by imitation. An extinct transition (next population below 3) makes no
imitation draws. Gene state recorded for the step is the post-imitation state; the inherited gene checks run before
imitation (unchanged). **Audit:** per step, attempts (u1 < P) and copies, saved as two new columns; the validator
checks 0 ≤ copies ≤ attempts ≤ n(next state), and both 0 when P = 0, on the extinct
transition and on the inactive rows after it.

**Code.** A copy of rung 17a2's model with `imit_p` (default 0). **`imit_p = 0` reproduces rung 17a2's `run_sp`
exactly on the same seed** (all outputs, gene states, random stream afterwards). Treatment `imit_p = 0.2`.

**Tests before the run.** `imit_p = 0` equals rung 17a2 (both arms, live and extinct runs, all outputs, stream). An
independent plain-Python oracle of the imitation step (draw order above, snapshot semantics with chains i copies j
while j copies someone else, torus-edge neighbour order, no-candidate and d ≤ 0 cases with no extra draws, next random
number) and of one whole transition with `imit_p > 0`. Audit counters match the oracle. Runner integration: the
registered path forwards the condition's `imit_p` (its output differs with the flag off and equals the model called
directly). Validator rejects a run whose recorded `imit_p` or start does not match its condition, and copies >
attempts. Oracle boundary fixtures: one candidate, d ≥ 4 (saturated), d = 0, newborn energy 0, both genes copied
together, non-gene state unchanged. **Verdict tests:** no discordant pairs (not met); 4 B-only wins and 0 reversed
(p = 0.0625, not met) vs 5 (p = 0.031, met); reversed discordances; C = 20 (met) vs 21 (not met); pairing by seed
with reordered records; missing or duplicate pairs (error); extinction during the late window (no takeover); an
average-passes-but-not-every-state case (takeover); an all-unconditional high-g run (no takeover). Rung 17a2's tests retargeted (`imit_p = 0`).

## Design and criteria

Three arms, **seeds 5700-5799** (fresh), each run 4,000 steps, start as above:
- **A (P = 0, test arm)**, **B (P = 0.2, test arm)**, same seeds as A (paired); **C (P = 0.2, shuffled arm)**.

**Discriminator takeover** (per run): over states 3,001-4,000 (17a's late window), the equal-weight average of the
1,000 per-state means of g among the living is ≥ 0.8 **and** the equal-weight average of the per-state
discriminator shares (17a's class: g − b ≥ 0.5) is ≥ 0.8 (an all-unconditional population fails). Not every state
needs to pass. A run extinct before or during the window is no takeover.

**Primary test:** exact one-sided McNemar (sign) test on the 100 seed pairs (A, B): among discordant pairs, n_BA =
pairs with takeover in B but not A, n_AB = the reverse; p = P(X ≥ n_BA), X ~ Binomial(n_BA + n_AB, 0.5).
**Met** if p < 0.05 **and** C has takeover in ≤ 20/100 runs. **Not met** otherwise (including p ≥ 0.05, or no
discordant pairs). If C exceeds 20/100 the rung is **not met**, reported as such. C keeps reputations but breaks
their link to the actual recipient; its gate is a registered count threshold, not an estimate that C's underlying
takeover probability is ≤ 20%. Without a P = 0 shuffled arm the design does not test whether the imitation effect
depends on intact reputations; it tests only the narrower question above.

Validity, heartbeat watcher, one-repair rule as rung 17a2. Compute: launch gate 200 CPU-hours (projected), watcher
stop at 320. Expected about 25-35 CPU-hours, about 1 hour wall time with 28 workers, so no interim check (the
interim rule is for multi-hour runs).

**Reported, not tested:** takeover counts per arm; the 2×2 pair table; takeover at state 1,000; mean g, mean b and
class shares (late window); imitation attempts and copies per individual-step; extinctions; time to takeover (first
state with mean g ≥ 0.8) per arm.

**Power (rough, primary test only; Codex's calculation).** With takeover 50% in A and 65% in B (100 pairs, strict
p < 0.05): about 85% / 79% / 74% / 64% power at 30 / 35 / 40 / 50 expected discordant pairs. A 25-point improvement
has roughly 97-100% power, a 10-point one only about 36-51%. Four-seed screens cannot estimate the true effect. A
not-met result therefore does not show that imitation has no effect.

## Hard stop

This one test. A valid not met closes rung 17b (imitation by energy) on this model; no other P, scales, starts or
seeds. A met allows a proposal for the next rung, which needs the user's agreement.

## Interpretation limits

Imitation here copies heritable values of more energetic neighbours (payoff-biased social learning), one design.
Paired seeds share the starting layout and the first transition only; later trajectories are not paired draw by
draw. A met supports that this imitation raises the takeover probability from a 2% start in this setting; it does
not show the mechanism (e.g. copying vs. changed selection). Imitation overwrites the values offspring then inherit, so
learned changes are transmissible. Carried energy also reflects food luck, age and reproductive spending, not only
strategy payoff, so this is energy-biased copying rather than clean success-based learning. Nor does it show emergence from zero, spread from other starts, or
stability. 17a2's founder-lineage labels are unaffected by imitation, so lineage shares are not strategy shares.

## Forecast (mine, before any data)

Met: 25%. Discriminator takeover in A between 30 and 70 runs: 70%. C above 20/100: 3%.

## Outcome (2026-12-02)

**Not met:** late-window discriminator takeover A 73/100, B 71/100 (pairs: both 56, neither 12, B only 15, A only 17; exact one-sided
McNemar p = 0.70); shuffled C 0/100; no extinctions; see `RESULTS.md`.
