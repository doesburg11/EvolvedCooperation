# Rung 6b theory screen: bounded memory (2026-12-01)

Calculation only, no simulation: `theory.py` in this folder, written and run 2026-12-01, before any rung-6b code
and before the rung-6b pre-registration was agreed. Run from the repo root (about 3 min, as its own process):

```bash
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung6b_bounded_memory.theory
```

## What it computes

Rung 6a's recursion (N = 2,000, 50,000 steps = 25 turnovers, alternating donation game b = 1.5, c = 0.5,
6 turns per step, failed help e = 0.05, mutation μ = 0.01; approximations as in
`../rung1_shuffled/THEORY_SCREEN_RUNG1.md`). The change: each individual keeps records of at most M partners and
forgets the least recently met one when a new partner would exceed M.

The recursion has no memory store. A pair's history runs while the pair lasts, and every new pair starts from the
optimistic default. Bounded memory can enter it only through two numbers:

- **r, the chance that a newly formed pair resumes a remembered history** (a re-meeting). The test arm's
  continuation probability becomes keep + (1 − keep) r; in the p0 arm it is r. "Newly formed" means drawn from
  the pool of freed individuals, which includes two former partners drawn together again.
  - With full memory (rungs 1-6a), r = s q / (1 − s (1 − q)): q is the per-step chance of starting a pair with a
    given other individual, s = (1 − 1/N)² the chance that neither is replaced in a step. In the test arm both
    must be freed from their pairs, q = (1 − p)² / ((1 − p) N − 1); in the p0 arm everyone re-pairs every step,
    q = 1/(N − 1). This treats meetings and survivals as independent hazards. In the model, persistent pairs
    cluster meetings, the freed pool varies in size and one replacement cannot remove both members, so 0.048 is
    an approximation, not a benchmark.
  - With bounded memory, the partner just left is always remembered and always in the freed pool, so it is drawn
    again with probability a = E[1/(1 + 2K)], K ~ Binomial(N/2 − 1, 1 − p) the number of other freed pairs:
    a = 0.0050 in the test arm (1/(N − 1) = 0.0005 in p0). Each of the other M − 1 remembered partners is drawn
    with probability about 1/(N − 1). So r ≈ a + (M − 1)/(N − 1). (A first draft gave r ≤ M/(N − 1) as a bound;
    the Codex review showed that the immediate re-pairing alone exceeds it in the test arm.)
- **ν, the control's share of individuals with no other remembered partner** to redirect a read to. With M ≥ 2,
  least-recently-met eviction never removes the most recent former partner, so ν is taken as with full memory.
  This neglects the cases in which all of the last M − 1 former partners have been replaced while an older,
  already forgotten one would still be available: an approximation, rougher at M = 2 than at M = 5. With M = 1
  only the current partner is kept, ν = 1, and every reciprocal read in the control intends to give (failed help
  still applies).

| r | Test arm | p0 arm |
| --- | --- | --- |
| Full memory (rung 6a) | 0.048 | 0.333 |
| M = 1 | 0.0050 | 0.0005 |
| M = 5 | 0.0070 | 0.0025 |
| M = 50 | 0.030 | 0.025 |

All values are approximations.

## Results

Shares after 25 turnovers (step 50,000), μ = 0.01:

| Arm | Memory | ALLC | ALLD | TFT | GTFT | WSLS | Reciprocal | Cooperation | Endpoints |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Test | r = 0 (rung 6a's screen) | 0.043 | 0.007 | 0.068 | 0.700 | 0.182 | 0.950 | 0.816 | met |
| Test | M = 5 (r = 0.0070) | 0.043 | 0.007 | 0.068 | 0.700 | 0.182 | 0.950 | 0.816 | met |
| Test | full (r = 0.048) | 0.043 | 0.007 | 0.067 | 0.703 | 0.181 | 0.951 | 0.816 | met |
| p0 | M = 5 (r = 0.0025) | 0.048 | 0.007 | 0.334 | 0.342 | 0.269 | 0.945 | 0.874 | met |
| p0 | full (r = 0.333; rung 6a) | 0.050 | 0.007 | 0.262 | 0.401 | 0.280 | 0.943 | 0.849 | met |
| Shuffled | M ≥ 2 (as rung 6a) | 0.003 | 0.726 | 0.256 | 0.010 | 0.005 | 0.271 | 0.012 | not met |
| Shuffled | M = 1 (ν = 1) | 0.003 | 0.987 | 0.003 | 0.003 | 0.003 | 0.010 | 0.013 | not met |

## Reading

- **In this screen, bounded memory changes nothing that matters.** The test arm relies on the pair's ongoing
  history, and the current partner is always in memory. Even full memory gives only 5% re-meetings in the test
  arm, and with or without them the end shares differ by less than 0.003. So the screen predicts the test arm as
  in rung 6a.
- **The p0 arm loses its re-meetings** (a third of all meetings with full memory, almost none with M = 5) and
  is still met: every pair starts from the default, the reciprocators give to each other, and they stop giving
  to ALLD after its first refusal within the step. TFT ends higher than with full memory (0.33 against 0.26);
  the screen does not isolate why.
- **The control needs M ≥ 2.** With M = 1 it has no other record to redirect to, so it no longer reads "the
  actor's own record of a random other partner" and becomes an ablation in which reciprocators always intend to
  give. It still collapses
  (ALLD 0.99), but it is no longer the registered control. With M ≥ 2 the screen sees the same control as in rung
  6a.
- **What the screen cannot see:**
  - With M = 5, a control read is redirected to one of at most 4 recent records, so successive reads are
    correlated. The screen treats each read as an independent draw from the population.
  - Memory is now kept by each individual separately. After a re-meeting, one member may have forgotten the
    other while the other still remembers. With r ≈ 0.007 this should be rare.
  - Drift, record lag and the other limits of rungs 1-6a.
- **Choice of M.** The screen gives no threshold for the test arm (any M ≥ 1 keeps the current partner), and the
  control needs M ≥ 2. M = 5 is proposed: small enough that few re-meetings are remembered (r ≈ 0.007 in the
  test arm and 0.0025 in p0, against 0.048 and 0.333 with full memory), and large enough that the control still
  redirects among a few records rather than to one fixed one.
- **What the rung tests.** Partner-specific reads against redirected reads within a bounded personal memory.
  It does not show that the current partner's record alone suffices: M = 5 still keeps a few former partners.
