# Rung 1 theory screen: shuffled memory (2026-11-30)

Calculation only, no simulation: `theory.py` in this folder, written and run 2026-11-30, before any rung-1 model
code. Revised the same day after a Codex review (gpt-6.1-sol, medium; see the end). Run from the repo root
(about 20 s):

```bash
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung1_shuffled.theory
```

## What it computes

A deterministic recursion over the five strategy counts for 5,000 async Moran steps at the rung-0 settings
(N = 200, 3 rounds per pair per step, persistence 0.9, temperature 1.0, PD 1.7/1/0/−0.5, start ALLD 0.05,
TFT 0.32, GTFT 0.36, WSLS 0.27). It covers three arms: the test, the shuffled-memory control, and the reported
p0 arm (with a sensitivity variant). Each step, a type's weight in parent choice is its count × E[exp(payoff)];
the dying individual is uniform.

Approximations:

1. **Partners:** drawn from the current frequencies (excluding self).
2. **Test arm:** a pair's history continues each step with probability 0.9 × (1 − 1/200)² = 0.891 (pair kept,
   neither member replaced), so history lengths are geometric. A new pair starts from the default state, which
   is equivalent to a CC record for every strategy. Re-meeting a former partner is ignored; this can only
   understate the reciprocators' advantage. The exact distribution of 3-round payoffs per pair state is
   enumerated, including GTFT's random forgiveness.
3. **p0 arm:** a new partner every step, but records of former partners are kept until replacement. A meeting
   continues a remembered history with probability r = s q / (1 − s (1 − q)), q = 1/199, s = (1 − 1/200)²,
   summed over the most recent meeting, which gives r = 0.333 (the chance that the two met before and neither was
   replaced since). This stationary value is
   used from step 0, which overstates memory early on, and is treated as a geometric continuation of the pair's
   history. A sensitivity variant uses r = 0 (former partners forgotten).
4. **Shuffled arm:**
   - Each read is a fresh draw, so actions are treated as independent across rounds and of the current partner.
     This ignores that an individual with a single eligible record reads the same frozen record all step.
   - A record's partner action is C at the population-average rate. For WSLS, the record's own and partner
     actions are treated as independent (the joint action-payoff record is not tracked).
   - The rates are solved as a fixed point each step, so records adjust instantly. In the model, records are
     last acts of former partners and lag; the direction of that effect on the speed of collapse is not known.
   - The partner is fixed for the 3 rounds of a step, so payoff moments are computed per partner class (type,
     naive or not) and then averaged.
   - A share ν of individuals has met no one but the current partner and uses the default (C). It follows
     ν' = 0.9 ν (1 − 1/N) + 1/N (a newborn has met no one, whether or not its pair is kept), starting at 1;
     the stationary value is 0.048.
5. **Selection:** the parent weight is a ratio of expectations (count × E[exp(payoff)]), not the expected
   softmax of each realized population. Counts are continuous, so there is no drift; at N = 200, drift matters
   when a type is down to a few individuals.

## Results

Expected payoff per step at the starting mix, with E[exp(payoff)] in brackets:

| Type | Test arm | p0 arm (r = 0.333) | p0 arm (r = 0) | Shuffled arm (stationary ν) |
| --- | --- | --- | --- | --- |
| ALLD | 1.276 (9.56) | 1.941 (14.87) | 2.392 (18.83) | 3.054 (55.65) |
| TFT | 2.847 (19.12) | 2.832 (19.11) | 2.824 (19.11) | 1.896 (18.88) |
| GTFT | 2.828 (19.11) | 2.818 (19.11) | 2.812 (19.10) | 1.715 (15.19) |
| WSLS | 2.811 (19.10) | 2.805 (19.10) | 2.799 (19.09) | 2.057 (22.64) |

ALLD's payoff per step against each partner type: test arm TFT 0.19, GTFT 1.41, WSLS 2.60; p0 (r = 0) TFT 1.70,
GTFT 2.55, WSLS 3.40 (T, P, T: WSLS returns to C after mutual defection).

Under shuffling, experienced reciprocators at the starting mix cooperate with probability 0.60 (TFT), 0.70 (GTFT)
and 0.51 (WSLS). This is far below the 0.95 that the share of reciprocators would suggest. A D record makes TFT
defect toward a random other individual, which creates a D record there, so defection spreads through the
records. With pure TFT and 5% ALLD, cooperation at the fixed point is 0 when every individual has a record to
read (ν = 0), and 0.48 at the stationary naive share (ν = 0.048). So the naive individuals' default C is what
keeps it above zero.

Trajectories (ALLD share; action cooperation rate; for the control also the reciprocal share):

| Step | Test ALLD | Test coop | p0 ALLD | p0 coop | p0 (r = 0) ALLD | Shuffled ALLD | Shuffled recip | Shuffled coop |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0.050 | 0.915 | 0.050 | 0.921 | 0.050 | 0.050 | 0.950 | 0.950 |
| 50 | 0.044 | 0.924 | 0.047 | 0.925 | 0.050 | 0.090 | 0.911 | 0.540 |
| 250 | 0.027 | 0.953 | 0.038 | 0.940 | 0.049 | 0.245 | 0.755 | 0.363 |
| 500 | 0.015 | 0.975 | 0.029 | 0.954 | 0.048 | 0.444 | 0.556 | 0.204 |
| 1000 | 0.004 | 0.993 | 0.017 | 0.973 | 0.047 | 0.680 | 0.320 | 0.067 |
| 2000 | 0.000 | 0.999 | 0.006 | 0.991 | 0.043 | 0.827 | 0.173 | 0.015 |
| 5000 | 0.000 | 1.000 | 0.000 | 1.000 | 0.034 | 0.936 | 0.064 | 0.003 |

Endpoints at step 5,000 (cooperation ≥ 0.60, reciprocal ≥ 0.50, ALLD ≤ 0.25): **test met, p0 met (both
variants), shuffled not met**. The shuffled arm misses all three, by wide margins.

## Reading

- **Direction:** the screen predicts maintenance in the test arm and collapse in the shuffled control, with
  wide margins in the deterministic recursion. It does not give pass rates: drift at N = 200 and the
  approximations above can move individual runs. The simulation decides whether 80/100 against ≤ 20/100 holds.
- **The p0 arm is predicted to maintain cooperation as well.** Two things carry it, neither of which is
  persistence across steps. First, the 3 rounds within a step are already a short repeated game. Second,
  records of former partners are kept, so about a third of meetings resume an old history. With both, ALLD's
  E[exp(payoff)] at the start is 14.9 against about 19.1. If former partners are forgotten (r = 0), ALLD is
  close to neutral (18.8 against 19.1), because it still earns 2.55 per step against GTFT and 3.40 against WSLS.
  So `partner_persistence_probability` is not the experiment's only "w". Rung 3 (alternating acts) must state
  how many turns a pair gets per step and whether records of former partners are kept.
- **What the screen cannot show:** drift at N = 200; the lag of real records in the control; correlations from
  frozen single records and from WSLS's joint records; the exact softmax. The simulation decides.

## Codex review (2026-11-30, gpt-6.1-sol, medium)

Codex found no error in the pair Markov chain, the age weighting, snapshot semantics, WSLS's aspiration rule,
GTFT forgiveness, defaults, summed payoffs or the softmax. Its material points and the changes:

- The p0 arm ignored records of former partners, which the model keeps until replacement. Codex's own
  sensitivity estimate (continuation 0.33) turned ALLD's near-neutral drift into a clear loss. **Changed:** p0
  now uses a remembered-meeting probability r, with r = 0 kept as a sensitivity variant. The earlier
  "near-neutral" reading is withdrawn. The targeted re-review found the first formula for r (0.393) treated
  overlapping events as independent; it now sums over the most recent meeting (r = 0.333).
- The shuffled arm averaged the partner's cooperation before taking the 3-round moment, although the partner is
  fixed for the step. **Changed:** moments are now computed per partner class. Codex's check of this correction
  alone also gave collapse (ALLD 0.93); the revised script gives 0.94.
- Missing approximations (frozen single records, WSLS joint records, ratio of expectations for the softmax), an
  unsupported claim that the real collapse would be slower, and a pass-rate forecast beyond what one
  deterministic trajectory supports. **Changed:** listed above; the claim and the forecast are removed.
- The pure-TFT claim ignored naive individuals, and the naive-share recursion wrongly multiplied newborns by the
  persistence probability. **Changed:** the claim now gives both values (ν = 0 and stationary ν); the recursion
  is corrected (stationary ν 0.048 instead of 0.043).
