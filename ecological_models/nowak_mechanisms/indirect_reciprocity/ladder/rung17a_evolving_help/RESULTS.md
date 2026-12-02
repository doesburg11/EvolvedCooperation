# Rung 17a: evolving help probabilities, results (2026-12-02)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-12-02 before the model copy or any registered run; commit
7b02228). Code commit e646d85. Rung 16a's setting, except that strategies are replaced by two heritable genes: g, the
help probability towards a recipient seen as good (and when not consulting), and b, towards one seen as bad. Offspring
inherit both; with probability μ = 0.001 an offspring mutates both by normal(0, σ = 0.05), clipped to [0, 1]. Founders
start at the corners of the old strategies (ALLC g = b = 1, DISC g = 1 b = 0, ALLD g = b = 0; 10/80/10). Endpoints use
mean g. Seeds 5500-5599, 100 test and 100 shuffled runs, 4,000 steps. The runner returned MET only after `validate()`
succeeded. CPU 23.1 hours (100 × 746 s test + 100 × 87 s shuffled; projected 38.9 at launch; launch gate 200;
watcher 320); wall time 70 minutes. Summary: `results.json`; run log and per-run records in `data/` (not committed).

## Verdict: met

| | Test | Shuffled |
| --- | --- | --- |
| Both endpoints (bar: test ≥ 80, shuffled ≤ 20 on each) | **100/100** | 0/100 and 0/100 |
| Extinct runs | 0 | 0 |

## Reported, not tested

| | Test | Shuffled |
| --- | --- | --- |
| Mean g over the late window (endpoint quantity) | 0.999 | 0.087 |
| Mean b over the late window (range across runs) | 0.30 (0.22-0.39) | 0.035 (0-0.17) |
| Mean b at step 4,000 (range); runs below 0.1 | 0.30 (0.17-0.45); 0/100 | 0.038 (0-0.17); 89/100 |
| Median b at step 4,000 below 0.1 | 100/100 | 89/100 |
| Classes over the late window: discriminator / unconditional / defector / other | 0.701 / 0.299 / 0 / 0 | 0 / 0 / 1.000 / 0 |
| Test runs with late-window discriminator share below 0.9 (range) | 100/100 (0.61-0.78) | |
| Founder-lineage share of the old ALLC founders, late window | 0.299 | 0 |
| Population size, mean over the late window (smallest after the start) | 2,000 (771) | 606 (444) |
| Mutant offspring per run, mean | 1,111 | 1,581 |

Comparison with rung 16a (descriptive, different seeds): test-arm ALLC 0.30 / DISC 0.70 there against unconditional
0.30 / discriminator 0.70 here; populations 2,000 / 616 against 2,000 / 606.

**Reading (hedged).** With help probabilities as heritable genes, every test run met both endpoints and no shuffled
run met either. In the test arm g stayed near 1, but b did not fall: the unconditional class (g, b ≥ 0.5) made up
about 30% over the late window, the same share as the lineage of the unconditional founders (0.299 in both), and as rung 16a's ALLC
share. With mutation steps of σ = 0.05 at μ = 0.001, b in that lineage did not drift below 0.5 within 4,000 steps; the
data are consistent with weak or absent selection against b when nearly all recipients are seen as good (b is then
rarely used), but this run does not measure that selection. In the shuffled arm g collapsed and nearly all
individuals became defectors. A pass is consistent with recipient-specific consultation contributing under these
rules when help probabilities can evolve in small steps from the old strategy corners; it does not show that
discrimination evolves, isolate reputation accuracy or locality, or exclude kin, assortment or local-competition
effects.

**Forecasts (made before data).** Met: 85% (met). Shuffled arm meeting either endpoint in more than 20 runs: 5% (no).
Test-arm mean b at step 4,000 below 0.1 in at least 90 runs: 75% (no, 0/100). Test-arm late-window discriminator
share above 0.9 on average: 80% (no, 0.70). The two gene-level forecasts were wrong: mean b stayed about 0.30,
while the unconditional founder lineage remained about 30%.

**Limits.** Maintenance from a cooperative start over 4,000 steps at σ = 0.05 (chosen after a screen). Founders start
at the old strategy corners, so this is small-step evolution near fixed strategies, not evolution from arbitrary
probabilities; consultation probability q = 0.8 is fixed, not evolved. b / c = 3 is assumed (rung 16b). No lifetime
learning. Not recovery, spread from rare or indefinite stability.

**What follows (roadmap).** Rung 17b, lifetime learning; it needs its own proposal and the user's agreement.

**Note added 2026-12-02 (after the registered 17a run; screen-level evidence).** The registered model places a
step's offspring in the frozen layout order of rung 10 (offspring of the ALLD-, then ALLC-, then DISC-founder
lineage), so on a nearly full grid DISC-lineage offspring are placed last and more often away from their parents.
Changing only this order in the screen probe (`../rung17a_evolving_help/probe_placement_order.py`,
`probe_placement_output.txt`; 3 seeds, 400 steps) changed the unconditional share at step 400 from 0.00-0.03
(below the start of 0.10) to 0.12-0.33 (above it in all three seeds, although trajectories varied), closer to the registered model. This is consistent with placement order contributing
substantially to the roughly 30% unconditional share in rungs 16a and 17a; that share should not be read as a result
about reputations or selection on b until the follow-up below. The
verdicts are unaffected (unconditional helpers count as cooperative; shuffled arms collapsed). A follow-up step with
offspring placed in random order is planned (rung 17a2).
