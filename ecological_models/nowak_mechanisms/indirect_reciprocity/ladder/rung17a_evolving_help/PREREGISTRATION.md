# Rung 17a: evolving help probabilities, pre-registration (2026-12-02)

**Status: design agreed with the user 2026-12-02 (two heritable help probabilities g and b; mutation step σ = 0.05,
chosen after the screen below), on the agreed route to PPG, before the model copy or any registered run.** Step after
rung 16a (food as catches of 8, met 100/100); rung 16b (help without the assumed benefit) was stopped at its screen
(`../rung16b_transfer/SCREEN.md`), so b/c = 3 stays assumed. An explicit, dated exception to the earlier stops for this
one step; all earlier results stand.

## Change from rung 16a: behaviour is two evolving numbers instead of three fixed types

Setting: rung 16a exactly (k = 10, b/c 3, s = 0.1, q = 0.8, o = 0.5, e = 0.1, a = 0.02, empathy 0.75, survivor
memory, private views, energy store λ = 0.5, starvation θ = 1, background death 0.1, births paid at κ = 4 into free
cells, 50 × 40 torus, capacity 2,000, recipients and observers among the 8 neighbouring cells, eating before play,
help paid from the store with inability judged as refusal, births next to the parent, foraging movement, food as 250
catches of 8, extinction below 3; 4,000 steps; test and shuffled arms).

**The change.** Every individual carries two heritable numbers in [0, 1]: **g**, its chance of intending to help a
recipient it regards as good, and **b**, its chance towards one it regards as bad.

1. **Decision.** Every donor (not only discriminators) consults with probability q = 0.8: it reads its view of the
   recipient (test arm) or of a uniformly drawn other individual z (shuffled arm, `_other(n, i, j)` as before). It
   intends to help with probability g if it consulted and the view is good, or did not consult; with probability b if
   it consulted and the view is bad. Then rung 16a's inability rule (store below c / k → unable, judged as a refusal)
   and execution errors e. Assessment (standing, errors a, empathy, private views, local observers) is rung 16a's: an
   observer judges any act that is not a help towards a recipient it regards as good as bad, whatever the reason.
2. **Start.** Rung 16a's 10/80/10 start, as (g, b) = (1, 1) for the 200 former ALLC, (1, 0) for the 1,600 former
   DISC, (0, 0) for the 200 former ALLD, in their usual blocks and cells.
3. **Inheritance and mutation.** An offspring copies its parent's (g, b). Each offspring is a mutant with probability
   μ = 0.001 (rung 16a's per-offspring rate); a mutant's g and b each get an independent normal step N(0, σ = 0.05),
   then are clipped to [0, 1]. The strategy labels ALLC / DISC / ALLD become **founder lineages**: inherited unchanged,
   never mutated (the label mutation of rung 16a is switched off), kept only for the existing per-block bookkeeping
   and reports; they do not affect behaviour.
4. **Everything else** (food, eating, energies, starvation and background death, budgets, births, placement, movement,
   remap of views, positions and energies) is rung 16a's. The genes travel with their individual through the
   survivor and offspring remap exactly as the carried energies and positions do.

**Frozen order of draws.** Per encounter after rung 16a's recipient draw: consult_u = `random()` for every donor; if
shuffled and consult_u < q, z = `_other(n, i, j)`; then help_u = `random()` (intends iff help_u < the applicable
probability; drawn even when the probability is 0 or 1); then fail_u as rung 16a (`random()` when e > 0), then rung
16a's observation masks. Reproduction: rung 16a's draws with label mutation switched off (μ = 0 passed to the label
mutation, which draws nothing for mutants then, as in rung 16a's code at μ = 0); after rung 16a's placement and
before movement, for each offspring in its new index order, one `random()` < μ decides mutation; a mutant then draws
`normal(0, σ)` for g and then for b. All other draws unchanged in algorithm and order.

**Code.** A copy of rung 16a's model with a flag `genes`; **`genes = False` is an explicit branch that reproduces rung
16a's `run_sp` exactly on the same seed** (all 72 audit columns, counts, counters, energies, histograms, positions,
stocks, random stream afterwards, including an extinct run). `genes = True, sigma = 0.05` is the registered treatment.
**In-model checks** (genes on; any failure → invalid): all g, b in [0, 1]; each survivor's (g, b) unchanged by the
remap; each non-mutant offspring's (g, b) equals its parent's; each mutant's changes equal the clipped drawn steps;
the number of mutants equals the count of offspring with u < μ; labels of offspring equal the parent's label and no
label changes; every intended act satisfies the decision rule given its draws (independent recomputation from
consult_u, z, help_u and the stored views); the generalized standing sanity rule in the test arm for every donor: the
observer's new view of the donor is good iff (helped, or the recipient was bad in the observer's (or, with empathy,
the donor's) view) XOR flip. Rung 16a's other checks unchanged; checks that assume fixed behaviour per label (for
example "ALLC always intends", "ALLD never helps") are replaced by the per-act decision check. **Recorded:** gene states and the appended integer columns as in the contract below. **Runner's validator:** rung
16a's, with per-label behaviour bounds replaced by the gene columns' ranges and the mutant count's consistency, plus:
each saved run records genes = True and σ = 0.05; the gene columns lie in [0, 1] and the four shares sum to 1 (within rounding).

**Data, counters and mutation contract (revised per Codex review, before any code).**
- **Gene states.** A separate floating-point array `genestate` of shape (gens + 1, 6), row t = state t (row 0 = the
  start; row t + 1 written after transition t's movement): mean g, mean b, and the shares of four disjoint classes
  assigned in this order: discriminators (g − b ≥ 0.5), else unconditional helpers (g ≥ 0.5 and b ≥ 0.5), else
  defectors (g < 0.5), else other. So (1, 0.5) is a discriminator and the four shares sum to 1. Rows from an extinct
  state on are NaN. The endpoints are recomputed by the runner from `genestate` rows 1,000 and 3,001-4,000 (states, as
  before). The integer audit stays integer; appended integer columns: mutants, mutation-eligible births, and unable
  intended helps by former-ALLD donors.
- **Counters on the genes branch.** Consultations, intended helps, refusals (an intention not formed, consulted or
  not), inability and execution failures are counted for every donor, split by founder lineage only for reporting.
  The validator's identity per transition: encounters = helps + execution failures + unable + refusals, over all
  donors; per-label identities that assume fixed behaviour (ALLC always intends, ALLD never helps, refusals ≤ DISC
  consultations, unable shares from fixed-label intentions) are not applied on the genes branch. Rung 16a's summaries
  that classify cooperation by label are reported as **founder-lineage** summaries and named so; behavioural
  cooperation is reported from `genestate`.
- **Mutation point and identities.** Inside the spatial step, at the boundary between placement and movement: genes
  of the new state are copied from the old state's immutable arrays, survivors through the survivor map (old index →
  new index), offspring through their recorded parent (also when the parent died that step); then, for offspring in
  increasing new index, one `random()` < μ and for mutants `normal(0, σ)` for g then for b, clipped. At an extinct
  transition (fewer than 3, checked before any remap, as rung 16a) there is no placement and no gene draw; its births
  are counted as not mutation-eligible.
- **The standing sanity rule** of rung 16a's encounter is replaced on the genes branch by the generalized rule above,
  for every donor (including former ALLD), using views from before the act.
- **Corner genes are not rung 16a's trajectories:** with corner genes the decision rules per label match rung 16a's,
  but the extra consult and help draws change the random stream; the tests check the rules, not identical runs.

**Tests before the run.** `genes = False` equals rung 16a (both arms, stream, positions, stocks, extinct run); an
independent plain-Python oracle of whole transitions with genes (decisions from intermediate g and b, shuffled
targets, inability, assessment, inheritance, mutation and clipping at 0 and 1, next random number); with corner genes
and μ = 0 the populations' behaviour per label matches rung 16a's rules (ALLC always intends, ALLD never, DISC by
view); scripted cases: g = 0.5 gives about half helps, b = 1 helps a bad recipient, a mutant at g = 0.99 clipped at 1;
corruption tests (a gene above 1, a changed survivor gene, a mutant count off by one, an act against its draws, a
validator gene share above 1, stale genes for a parent that died, gene draws at an extinct transition) caught by the
checks or the validator; scripted cases for the class boundary (1, 0.5) and a genes-on extinct transition (no gene
draws, next random number) in the oracle; rung 16a's tests retargeted.

## Screen (before this registration)

`probe_genes.py`, `probe_output.txt` (`probe_SIG*.txt`): rung 16a's simplified probe (not draw-identical) with genes,
4 seeds per arm, 1,500 steps, σ = 0.02, 0.05, 0.1. Test arm at every σ: mean g 0.999-1.000 over steps 1,001-1,500,
mean b at the end 0.000-0.009, discriminators (g − b ≥ 0.5) 99-100%, population 2,000. Unconditional helpers, about
30% in rung 16a with fixed types, disappeared. Shuffled arm: mean g 0.00-0.08 (σ 0.02 and 0.05), up to 0.29 in 2 of 4
seeds at σ 0.1; population about 580-720.

## Test and criteria

Test and shuffled arms, 100 runs each, **seeds 5500-5599** (fresh). **Endpoints:** mean g among the living ≥ 0.8 in
state 1,000, and the mean of that over states 3,001-4,000 ≥ 0.8; an extinct run fails both. **Met** if at least 80/100
test runs meet both endpoints and the shuffled arm meets each endpoint in at most 20/100. Rung 5a's validity rules,
heartbeat watcher and one-repair rule. **Compute:** launch gate 200 projected CPU-hours (benchmark seed 9999, test arm,
100 steps from the start), watcher 320 CPU-hours.

**Reported, not tested:** rung 16a's summaries; mean b; shares of discriminators, unconditional helpers and
defectors (by the 0.5 cut-offs above); the (g, b) distribution at step 4,000 (deciles); founder-lineage shares;
starving share; food lost.

## Hard stop

This one step. A valid **not met** ends it; no other σ, μ, starting genes, settings, seeds or conditions. A pass allows
a proposal for rung 17b (lifetime learning), which needs the user's agreement.

## Interpretation limits

Maintenance from a cooperative start over 4,000 steps at this setting; the start places every individual at a corner
of the gene square, and mutation is rare (μ = 0.001) and local (σ = 0.05), so evolution explores near those corners.
The endpoint measures willingness to help good recipients (mean g), not discrimination; discrimination (b) is
reported separately. The multiplier b / c = 3 is assumed (16b's screens did not produce the benefit ecologically).
The shuffled arm tests whether high g persists without recipient-specific reputation use under the same rules. A pass
is consistent with recipient-specific consultation contributing under these rules; it does not isolate reputation
accuracy or locality and does not exclude kin, assortment or local-competition effects or their interaction with
reputations. Not recovery, emergence from no discrimination (rung 17c), spread from rare or indefinite stability.

## Forecast (mine, before any data)

Met: 85%. Shuffled arm meeting either endpoint in more than 20 runs: 5%. Test-arm mean b at step 4,000 below 0.1 in at
least 90 runs: 75%. Test-arm discriminator share (g − b ≥ 0.5) over the late window above 0.9 on average: 80%.

## Outcome (2026-12-02)

**Met:** test 100/100 on both endpoints, shuffled 0/100 and 0/100, no extinctions; the two gene-level forecasts
failed (late-window mean b about 0.30); see `RESULTS.md`.
