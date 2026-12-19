# Rung 9b theory screen: conserved transfer (2026-12-04)

Script: `theory.py` in this folder; output: `theory_output.txt`. Run from the repo root with
`./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung9b_conserved_transfer.theory`
(7 min on 16 processes).

**The planned change** (ladder plan, rung 9b): a gift moves energy one-to-one (b = c in energy), so any benefit to
the recipient must come from its state. The plan asks the screen to show that giving is still costly and still a
dilemma. This is also the "shared theory screen" of the risk-pooling note: estimate V(S), the fitness value of a
store, in rung 9a's ecology, and the effective b / c = V′(S_recipient) / V′(S_donor) at the stores where gifts
would happen.

## Points

1. **The game in energy.** With b = c = 0.5: T = 0.5, R = 0, P = 0, S = −0.5. Mutual giving pays exactly what
   mutual refusal pays (R = P), so in energy there is nothing for reciprocity to maintain, and the TFT benchmark
   w > c / b = 1 cannot be met. Giving is still costly to the donor (condition 1 holds); whether it is a dilemma
   depends only on how the value of energy differs between donor and recipient.
2. **The ecology without gifts** (rung 9a's rule: σ = 25, bar κ + 25 = 125, refills, softmax over δS; 16 seeds ×
   220,000 steps). With conserved gifts the total store does not depend on giving, so this is the reference
   distribution. Mean store 94.8, sd 30.2 (quantiles 1/10/50/90/99%: 34, 57, 93, 135, 175). Barred share 0.84
   (S < 125). Starvations 0.41 per step, each refilled, plus 1.0 usual birth per step. 5.8% of start-of-step stores
   are below 50. (In rung 9a the test arm's stores sat near 330, because gifts created energy.)
3. **V(S)**, expected future lifetime births of an individual with start-of-step store S (11.5 million samples;
   mean 1.00; local-linear slope, bandwidth 10; bootstrap over seeds):

   | S | 25 | 50 | 75 | 100 | 125 | 150 | 175 | 200 |
   | --- | --- | --- | --- | --- | --- | --- | --- | --- |
   | V | 0.37 | 0.87 | 0.95 | 1.00 | 1.07 | 1.19 | 1.30 | 1.40 |
   | 100 × V′ | 2.58 | 0.48 | 0.19 | 0.22 | 0.35 | 0.48 | 0.45 | 0.37 |

   V is **S-shaped**: steep and concave just above the starvation line (25-75), flat near the mean store, and
   **convex** from about 75 to 150, where the birth bar and the convex softmax weight make energy worth more to
   the richer individual. The convex part is where most stores are.
4. **Effective b / c of a small transfer**, E[V′(S_recipient)] / E[V′(S_donor)] (1 = no gain; TFT benchmark at
   persistence w = 0.9: above 1.11; bootstrap 90% intervals):

   | Who gives to whom | Donor mean S | Recipient mean S | Effective b / c |
   | --- | --- | --- | --- |
   | a. Independent of state (every rung so far: a reciprocator gives on its turn) | 94.7 | 94.7 | 1.000 |
   | b. Donor caught in the previous step, recipient did not (sharing a fresh catch) | 114.1 | 93.8 | 1.015 (1.010-1.022) |
   | c. Recipient below 50 (giving to a partner in need), donor independent of state | 94.7 | 41.2 | 3.36 (3.31-3.40) |
   | d. Donor in the top tenth, recipient in the bottom tenth (upper bound on targeting) | 152.4 | 46.5 | 1.67 (1.65-1.70) |

## What it means for the rung

- **Rung 9b as planned is predicted to fail.** A reciprocator gives on its turn whatever the stores, so donor and
  recipient stores are drawn from the same distribution and the effective b / c is exactly 1: R = P in fitness as
  well as in energy. Reciprocators could then at best drift against ALLD, which still gains T on every first
  meeting. The screen does not need a run to show this.
- **Sharing a fresh catch is not risk pooling in this ecology** (1.015). A catch of 20 lifts a store from about 94
  to about 114, both in the flat-to-convex middle of V. The risk-pooling idea needs V concave where gifts happen;
  here it is concave only close to the starvation line, which few individuals reach.
- **Giving to a partner in need is worth a lot** (3.36, above the b / c = 3 that every rung so far imposed). The
  benefit comes from the starvation line, not from the catches. Case d (1.67) is lower than c because the richest
  donors sit in the convex part, where their own energy is worth most.
- **So the benefit can come from the ecology, but only if the gift depends on the recipient's state.** That is a
  new ingredient (the donor sees, or the recipient signals, need, as in vampire bats' begging; Carter & Wilkinson
  2013), not part of "conserved transfer".

## Options for the rung (the user decides)

1. **Split rung 9b in two (proposed).**
   - 9b1, gifts on need: a donor's turn produces a gift only when the recipient's store is below a need line
     (candidate 50; the line and what the record holds when no gift is asked for to be set in the screen), with
     b = 1.5 and c = 0.5 kept. One ingredient: when gifts happen.
   - 9b2, conserved transfer: the same with b = c. Any benefit then comes only from the recipient's state, which
     this screen puts at about 3.4 in the no-gift reference.
2. **Run 9b as planned** as a registered negative result (predicted fail, since R = P), then go to option 1. This
   costs a run of several hours to confirm what follows from point 1.
3. **Make sharing a catch worth it** by changing the ecology (a storage cap, spoilage, rarer and larger catches, a
   lower birth bar), each its own registered ingredient, as the risk-pooling note listed. The screen gives no
   candidate yet that makes V concave around the mean store.
4. **Defer conserved transfer**: keep b > c, go to rung 10 (population size follows food), and revisit once births
   come at a threshold instead of from the softmax, whose convex weight works against transfers.

## What the screen does not show

V(S) is estimated without gifts. Need-based gifts would themselves remove low stores and with them part of the
benefit; how much is not estimated. The transfer (0.5 per give, about 1.5 per step at three gives) is treated as
small; V′ changes over about 10 store units near the line, so larger transfers would be worth less per unit.
Partners, memory, strategies and selection between types are not represented: an effective b / c above the TFT
benchmark is necessary for reciprocity to pay, not sufficient. Need is rare (5.8% of stores below 50), so a
need-based rule gives few chances to reciprocate, which the screen also does not model.

## Addendum: pilot of gifts on need (2026-12-04, after the user chose option 1)

Script: `pilot_need.py`; outputs `pilot_need_output.txt` (batch 1) and `pilot_need_output_batch2.txt` (batch 2).
Not a registered run: 4 seeds per cell (90001-90004, outside every registered range), 50,000 steps, rung 9a's
model and test configuration (σ = 25, bar 125, b = 1.5, c = 0.5) with one change: a donor acts only if its
partner's start-of-step store is below the need line ν; otherwise that turn has no act, draw, record or payoff.
"Cooperation" below is gives / donor acts pooled over the last 1,000 steps (acts happen only toward needy
partners).

| Cell | Arm | Final ALLD (4 seeds) | Final reciprocal share | Cooperation, last 1,000 steps | Stores below ν |
| --- | --- | --- | --- | --- | --- |
| ν = 50, w = 0.9 | Test | 0.09-0.22 | 0.73-0.83 | 0.39-0.58 | 1.0-1.3% |
| | Shuffled | 0.08-0.24 | 0.66-0.88 | 0.42-0.71 | 0.9-1.1% |
| | Unconditional start | 0.06-0.13 | 0.09-0.20 (ALLC 0.69-0.84) | 0.57-0.71 | 0.8-0.9% |
| ν = 75, w = 0.9 | Test | 0.60-0.86 | 0.13-0.39 | 0.05-0.16 | 7.5-9.9% |
| | Shuffled | 0.37-0.93 | 0.07-0.58 | 0.03-0.32 | 5.3-10.1% |
| ν = 50, w = 0.99 | Test | 0.05-0.08 | 0.87-0.91 | 0.39-0.43 | 1.3-1.5% |
| | Shuffled | 0.11-0.27 | 0.63-0.84 | 0.28-0.50 | 1.1-1.2% |
| ν = 50, w = 0.999 | Test | 0.04-0.10 | 0.84-0.93 | 0.25-0.38 | 1.6-1.9% |
| | Shuffled | 0.08-0.21 | 0.76-0.89 | 0.29-0.52 | 1.1-1.5% |

- **At the ladder's persistence (w = 0.9) gifts on need are close to neutral at ν = 50:** test and control end
  alike, and a population of unconditional givers keeps 69-84% ALLC after 50,000 steps. Only about 1% of stores
  are below the line, so within a pair's expected 10 steps a partner is rarely in need, and a gift given in need
  rarely comes back to the giver. At ν = 75 need is common (8%) and ALLD takes over in both arms.
- **Longer partnerships (w = 0.99, 0.999) separate the arms somewhat** (final ALLD 0.04-0.10 in the test arm
  against 0.08-0.27 in the control, 4 seeds each), but the cooperation rate among acts toward needy partners stays
  at 0.25-0.43 in the test arm, below the ladder's endpoint of 0.60. A likely reading (not tested): with rare acts,
  a 5% failed help is remembered for a long time and sets off mutual refusals between reciprocators. Changing the
  persistence would itself be an ingredient.
- **What it means:** with gifts tied to need, the state-dependent benefit of point 4 (3.36) exists, but in this
  fixed, well-mixed population need is too rare, and pairs too short, for reciprocity to collect it; the test and
  control are not separated at w = 0.9, and the registered endpoints are not met at any setting tried. A 9b1
  registered as proposed would be expected to fail. Four seeds per cell show direction, not rates.

## Re-screen on rung 10's ecology (2026-12-05, after rung 10 was met)

Script: `theory_rung10.py` in this folder; output: `theory_rung10_output.txt`. Run from the repo root with
`./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung9b_conserved_transfer.theory_rung10`
(7 min on 16 processes). The user chose on 2026-12-04 to repeat this screen once births come at a threshold; rung 10
(births at S ≥ 125, no refills, upkeep u per individual-step, fixed food 2,000 per step) was met on 2026-12-05.
Revised the same day after a Codex review (gpt-6.1-sol, medium; summary at the end of this section).

**What was run:** rung 10's store dynamics without gifts: S ← (1 − δ) S + food − u, starvation below 25 not
refilled, then every survivor with S ≥ 125 gives birth once (pays 100, newborn at 100). 16 seeds × 120,000 steps per
upkeep, measured after 20,000. V(S) = expected future births of an individual with start-of-step store S
(local-linear slope, bandwidth 5, also 2.5 and 10; bootstrap over seeds, 20 resamples). With b = c a gift creates
no energy, but it can still change who starves and who gives birth, and through that N, the food per individual
and the store distribution: the no-gift run is a **baseline**, not the distribution a population with conserved
gifts would settle at. **Why several upkeeps:** rung 10's u = 3 was chosen to cancel the most energy gifts can
create (3 (b − c) per individual-step). With b = c gifts create nothing, so rung 10's energy bound (total store
≤ 200,000, so N ≤ 8,000) holds for any u ≥ 0, and its no-extinction argument (a catch recipient at 25 that gives
1.5 ends at 0.99 × 25 + 20 − u − 1.5 ≥ 25) for u ≤ 18.25; u = 0, 1 and 3 were screened.

### Points

1. **The baseline ecology** (means over 16 seeds; seeds differ by at most 2 in N):

   | u | N | Mean store (sd) | Births = starvations per step | Turnovers per 50,000 steps |
   | --- | --- | --- | --- | --- |
   | 0 | 2,805 | 67.7 (21.4) | 4.10 | 73 |
   | 1 | 1,037 | 73.6 (23.6) | 8.20 | 395 |
   | 3 | 478 | 74.9 (24.5) | 8.98 | 940 |

   These match the no-gift rows of rung 10's screen. Under conserved gifts N and the store distribution can differ
   from these values (for example, a gift that keeps a recipient above the line also keeps its upkeep and its
   share of the food in the population); by how much is not estimated.
2. **V′ mostly decreases over the stores the population holds** (100 × V′, bandwidth 5; rung 9a's values from point
   3 above, bandwidth 10, for comparison):

   | S | 25 | 37.5 | 50 | 62.5 | 75 | 87.5 | 100 | 112.5 | 125 |
   | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
   | u = 0 | 4.62 | 2.10 | 0.85 | 0.53 | 0.45 | 0.47 | 0.57 | 0.86 | 1.20 |
   | u = 1 | 2.83 | 2.08 | 1.33 | 0.98 | 0.77 | 0.67 | 0.68 | 0.65 | 0.99 |
   | u = 3 | 2.07 | 1.82 | 1.39 | 1.11 | 0.92 | 0.80 | 0.75 | 0.66 | 0.87 |
   | Rung 9a | 2.58 | | 0.48 | | 0.19 | | 0.22 | | 0.35 |

   With u = 1 and u = 3 the smoothed V′ falls from the starvation line to about 110 (V mostly concave there; at
   u = 1 the small rise from 87.5 to 100 is within the bootstrap intervals) and rises just below the birth bar.
   99% of stores are at or below 120. With u = 0, V′ falls to about 75 and rises from there to 125. These are
   pointwise smoothed slopes, not a test of curvature. The comparison with rung 9a is descriptive: threshold
   births, the end of refills and random deaths, the population size and the upkeep all changed together, and the
   bandwidth differs, so the screen does not attribute the change in shape to any one of them.
3. **Need is common in the baseline:** the share of start-of-step stores below a need line ν, and the share of
   individuals below 50 in at least one of 10 consecutive start-of-step stores (10 steps is a pair's expected
   duration from the persistence draw alone, w = 0.9; deaths shorten partnerships, most at u = 3):

   | u | Below 35 | Below 50 | Below 75 | Below 50 within 10 steps |
   | --- | --- | --- | --- | --- |
   | 0 | 0.064 | 0.229 | 0.630 | 0.301 |
   | 1 | 0.065 | 0.190 | 0.499 | 0.357 |
   | 3 | 0.069 | 0.193 | 0.474 | 0.491 |

   (An individual that starves always starts its last step below 35 at these upkeeps, so deaths within the
   window do not hide need.) This measures one individual's need, not an opportunity to reciprocate, which needs
   both partners to be in need, in turn, before the pair ends; that is not measured. The first screen's no-gift
   reference had 5.8% of stores below 50, and its pilot (gifts with b > c, stores near 330) about 1%.
4. **Effective b / c of a small transfer** (E[V′(S_recipient)] / E[V′(S_donor)] at bandwidth 5, with the range over
   bandwidths 2.5-10 where it differs by more than 0.02; 1 = no gain; reference value from the two-strategy TFT
   benchmark at w = 0.9: 1.11):

   | Who gives to whom | u = 0 | u = 1 | u = 3 | Rung 9a |
   | --- | --- | --- | --- | --- |
   | a. Independent of state (every rung so far) | 1.000 | 1.000 | 1.000 | 1.000 |
   | b. Donor caught in the previous step, recipient did not | 1.24 | 1.11 (1.09-1.12) | 1.09 | 1.015 |
   | b2. Donor caught in the previous step, any recipient (the donor sees only its own catch) | 1.23 | 1.10 (1.08-1.11) | 1.08 | |
   | c. Recipient below 35 | 4.05 (2.86-4.81) | 2.52 (2.12-2.69) | 1.89 (1.73-1.93) | |
   | c. Recipient below 50 | 2.28 (1.98-2.40) | 1.95 (1.79-2.00) | 1.66 (1.57-1.67) | 3.36 |
   | c. Recipient below 75 | 1.24 | 1.33 (1.30-1.34) | 1.29 (1.27-1.29) | |
   | d. Donor in the top tenth, recipient in the bottom tenth | 4.52 (3.45-5.13) | 3.55 (3.02-3.77) | 2.77 (2.48-2.84) | 1.67 |

   The bootstrap intervals over seeds (at most ± 0.07) are narrower than the bandwidth ranges, so the bandwidth
   is the larger uncertainty, mostly for recipients near the line.

### What it means

- **Rung 9b as planned has no first-order benefit here** (case a = 1 at every upkeep): when a reciprocator gives on
  its turn whatever the stores, donor and recipient stores come from the same baseline distribution, so a small
  conserved gift has no expected fitness gain (R = P to first order), as in the first screen. This is a baseline
  null, not a proof of failure once strategies reshape the stores.
- **Sharing after one's own catch is now a small benefit** (1.08-1.24, against 1.015 in rung 9a): the first sign
  of risk pooling on this ladder. At u = 1 and 3 it is at or below the TFT reference value of 1.11; at u = 0 it is
  above it. The reference value is not a derived threshold for this five-strategy model with failed help and
  mutation.
- **Gifts on need are worth about 1.6-2.4 at ν = 50**, and individual need is far more common in the baseline than
  in the first pilot (19-23% of stores below 50, against about 1%). Whether that gives partners enough chances to
  return gifts before the pair ends is not measured. The ratio at ν = 50 is lower than rung 9a's 3.36 because the
  recipients' mean V′ is now smaller relative to the donors' (in rung 9a V′ at the mean store, about 95, was only
  0.2 per 100; here V′ at the mean store is 0.45-0.92).
- **The upkeep can now be chosen more freely**: u = 3 keeps rung 10 as registered (N ≈ 480 in the baseline, cheap
  runs; need within 10 steps most common); u = 0 removes rung 10's artificial ingredient and gives the largest
  ratios (catch 1.23-1.24, need about 2.3), but N ≈ 2,800 (runs about twice as long as rung 10's test arm).
  Changing u is itself a change against rung 10.
- **Both state-dependent rules are new ingredients** (the donor sees its own last catch, or the partner's need), not
  part of "conserved transfer" itself, as the first screen concluded.

### What the re-screen does not show

V(S) is estimated without gifts: gifts would change starvations, births, N and the store distribution, and
need-based gifts would remove low stores and with them part of the benefit. Transfers are treated as small (0.5 per
give, at most 1.5 per step; V′ changes over about 10 store units near the line); finite 0.5-unit perturbations were
not simulated. Partners, memory, strategies, failed help and mutation are not represented. The first pilot found
that with rare acts a failed help can set off long runs of mutual refusal; how often acts and returns happen under
each rule here is not simulated.

### Codex review of the re-screen (2026-12-05, gpt-6.1-sol, medium)

The simulation was checked against rung 10's production model (identical stores and ids over 500 steps at each
upkeep) and the tables against the output; no simulation or number error. Fixed: conserved gifts do not leave N or
the store distribution unchanged (they change starvations and births), so the no-gift run is now called a baseline
and the claim that need stays at 19-23% was removed; the need window measures one individual's need, not
opportunities to reciprocate, and its "undercount" remark was wrong (a starving individual always started below
35); the TFT value is a reference, not a necessary condition; case a is a first-order baseline null; "concave over
almost every store" softened and the rung 9a comparison marked descriptive; the explanation of the lower need ratio
corrected (recipients' V′ relative to donors'); bandwidth sensitivity (2.5-10) added, which is larger than the
bootstrap intervals; a donor-catch-only case (b2) added; the no-extinction claim limited to u ≤ 18.25.
Codex's recommendation: pilot gifts on need at ν = 50 and u = 3 first, measuring within-pair returns, partnership
ends and the resulting need and N; catch sharing at u = 0 as a secondary pilot.

## Addendum: pilot on rung 10's model (2026-12-05, after the re-screen)

Script: `pilot_rung10.py`; outputs `pilot_rung10_output.txt` (log and summary) and `pilot_rung10_output.jsonl`
(one row per run). Not a registered run: 4 seeds per cell (90101-90104, outside every registered range), 50,000
steps, rung 10's model and test configuration with **conserved gifts**: a give takes 0.5 from the donor and adds
0.5 to the recipient. The strategies' decision rules are unchanged from rungs 3-10 (WSLS still scores a cycle as
1.5 × the partner's act − 0.5 × its own, against 1.0; in energy R = P, so energy payoffs could not tell mutual
giving from mutual refusal). A gate decides whether a donor turn happens at all; a closed gate means no act, draw,
record or payoff. Check before the run: with the recipient getting 1.5 instead of 0.5 and no gate, the pilot's loop
reproduced rung 10 exactly over 400 steps (strategies, stores, history, random stream) in the test and shuffled
classes; the energy balance held in every step of every run (largest residual below 10⁻¹⁵).

| Cell | Arm | Met | Final ALLD | Final reciprocal | Cooperation, last 1,000 steps | Donor acts per individual-step, last 10,000 steps | N |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Any (no gate), u = 3 | Test | 0/4 | 0.73-0.92 | 0.08-0.26 | 0.01-0.04 | 3.00 | 477-478 |
| | Shuffled | 0/4 | 0.97-0.99 | 0.01-0.03 | 0.01 | 3.00 | 477-478 |
| Need (recipient below 50), u = 3 | Test | 0/4 | 0.87-0.93 | 0.05-0.11 | 0.05-0.09 | 0.58-0.59 | 479 |
| | Shuffled | 0/4 | 0.94-0.97 | 0.02-0.06 | 0.05-0.07 | 0.58-0.59 | 479 |
| Catch (donor caught last step), u = 3 | Test | 0/4 | 0.87-0.92 | 0.07-0.11 | 0.06-0.11 | 0.57 | 477-478 |
| | Shuffled | 0/4 | 0.87-0.92 | 0.07-0.11 | 0.06-0.08 | 0.57 | 477-478 |
| Catch, u = 0 | Test | 0/4 | 0.95-0.96 | 0.03-0.04 | 0.03-0.04 | 0.11 | 2,803-2,806 |
| | Shuffled | 0/4 | 0.94-0.96 | 0.03-0.05 | 0.03-0.04 | 0.10-0.11 | 2,804-2,809 |

(Ranges over the 4 seeds. N: mean over the last 10,000 steps; share of stores below 50 there 0.19-0.20 at u = 3 and
0.23 at u = 0, close to the no-gift baseline. The script also counts pairs with gifts in both directions, but that
count merges a pair that splits and immediately re-pairs into one partnership (found in the Codex review), so it is
not reported.)

- **No rule kept reciprocity.** ALLD took over in all 32 runs (final 0.73-0.99), the endpoints were met in none,
  and cooperation among the acts that happened was 0.01-0.11 over the last 1,000 steps.
- **Test and control separated only slightly**, most with no gate (final ALLD 0.73-0.92 against 0.97-0.99, TFT up
  to 0.25 in one test run), a little under need, and not at all under the catch rules.
- **Population size and need were close to the no-gift baseline** (N 477-479 at u = 3 and 2,803-2,809 at u = 0;
  19-23% of stores below 50).
- **Partnerships and acts:** at u = 3, pairs broken by a death were about 28% of the pairs formed (3% at u = 0).
  Under the catch rule at u = 0 a donor turn happened at only 0.11 per individual-step, because few individuals get a catch in a
  given step at N ≈ 2,800 (100 catches per step).
- **What it means:** in this well-mixed model with conserved gifts, none of the three rules let reciprocity hold
  against defectors at the ladder's partner persistence, although the baseline screen gave the need and catch rules
  an effective b / c of 1.08-1.66 for the piloted gates (catch 1.08 at u = 3 and 1.23 at u = 0, need below 50 1.66
  at u = 3). Which omission of the screen accounts for the gap (ALLD's gain on
  every first meeting, short partnerships, rare returns, failed help, mutation) was not tested. Four seeds per cell
  show direction, not rates. On this pilot, as with the first one, a rung 9b registered with any of these rules
  would be expected to fail.
- **Codex review (2026-12-05, gpt-6.1-sol, medium):** the replaced turn loop reproduces every skipped prefix of
  rungs 10, 9a, 7b and 3 and the shuffled control's per-turn hooks; the catch gate (previous step's catches, by
  individual, newborns excluded) and the need gate (start-of-step store < 50) are correct; every reported number
  checked against the per-run output. Fixed: the "both ways" pair count dropped (it merges immediate re-pairs),
  ranges instead of single values for acts and N, the screen's ratios limited to the piloted gates, and wording
  ("close to" the baseline, no causal reading of N and need, cooperation over the last 1,000 steps).

## Addendum: pilot on rung 13d's model (2026-12-08, after rung 13d was met)

Script: `pilot_rung13d.py`; outputs `pilot_rung13d_output.txt` (log and summary) and `pilot_rung13d_output.jsonl`
(one row per run). Not a registered run: 3 seeds per cell (15990-15992, outside every registered range), 50,000
steps, rung 13d's model and four arms (memory intact / shuffled × random / parent-cell births) with **conserved
gifts**: a give takes G from the donor and adds G to the recipient. The strategies' decision rules are unchanged,
as in the pilot on rung 10's model. A gate decides whether a donor turn happens at all; a closed gate means no
action decision, action draw, update of the action record or payoff (pairs are still formed, so partner records
are created and refreshed as before). Check before the run: with the recipient getting 1.5 for a cost of 0.5 and no gate,
the pilot's loop reproduced rung 13d's registered model exactly over 300 steps in all four arms (strategies,
stores, identities, prey, grass, history, random streams); the energy balance held in every step of every run
(largest residual about 10⁻¹⁵).

Rules: "any" (no gate, G = 0.5; rung 9b as planned, failed in both earlier pilots, repeated here on the spatial
predator-prey base); "share" (the donor caught a prey in the previous step and the recipient's start-of-step store
is below 50, G = 3.0, so up to 9 of a catch's 20 units in a step; the two conditions had only been piloted
separately, at G = 0.5); "richer" (the donor's start-of-step store is above the recipient's, G = 0.5; not piloted
before).

**Kill rule (written in the script before the run):** the pilot points to a rung only if, in at least one cell,
both test arms meet E1 in 3/3 runs and both shuffled arms fail E1 and E2 in 3/3. Otherwise rung 9b is recorded as
not viable on this base with these rules, no further gift rule is tried, and the next step needs the user.

| Rule | Arm | E1 | Final ALLD | Final reciprocal | Final cooperation | Donor turns per individual-step | N |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Any, G = 0.5 | Test, random | 0/3 | 0.87-0.97 | 0.02-0.13 | 0.00-0.03 | 2.54 | 396-397 |
| | Shuffled, random | 0/3 | 0.92-0.94 | 0.05-0.07 | 0.02-0.03 | 2.54 | 397 |
| | Test, parent-cell | 0/3 | 0.82-0.97 | 0.03-0.16 | 0.01-0.05 | 2.54-2.55 | 399 |
| | Shuffled, parent-cell | 0/3 | 0.96-0.99 | 0.01-0.03 | 0.01-0.02 | 2.54-2.55 | 399 |
| Share, G = 3.0 | Test, random | 0/3 | 0.88-0.95 | 0.03-0.11 | 0.06-0.19 | 0.098 | 397-398 |
| | Shuffled, random | 0/3 (1 died out) | 0.89-0.96 | 0.03-0.07 | 0.00-0.07 | 0.098 | 397-398 |
| | Test, parent-cell | 0/3 | 0.83-0.92 | 0.05-0.15 | 0.00-0.25 | 0.092-0.093 | 399-400 |
| | Shuffled, parent-cell | 0/3 | 0.84-0.92 | 0.05-0.13 | 0.00-0.23 | 0.092-0.093 | 400 |
| Richer, G = 0.5 | Test, random | 0/3 | 0.93-0.96 | 0.03-0.06 | 0.03-0.06 | 1.27 | 397-398 |
| | Shuffled, random | 0/3 | 0.90-0.95 | 0.04-0.10 | 0.03-0.07 | 1.27 | 397-398 |
| | Test, parent-cell | 0/3 | 0.82-0.92 | 0.07-0.17 | 0.05-0.11 | 1.27 | 399-400 |
| | Shuffled, parent-cell | 0/3 (1 died out) | 0.90-0.95 | 0.03-0.08 | 0.04-0.09 | 1.27 | 399 |

(Ranges over the runs that reached step 50,000. E2, cooperation ≥ 0.60, was met in no run. N and donor turns:
means over the last 10,000 steps. Final cooperation is the share of gives among the acts of the last step; under
the share rule a step has few acts, so single values are coarse.)

- **Kill: no rule held the pattern.** No run of any arm met E1 or E2. ALLD ended at 0.82-0.99 in all 34 runs that
  reached step 50,000, and the reciprocal share at 0.17 or less.
- **Neither test arm met the endpoints under any rule,** and the test arms' final strategy and cooperation ranges
  overlapped those of the corresponding shuffled arms. Three seeds do not rule out a small effect of memory.
- **Every arm looked like rung 13d's collapsed controls** (the 34 runs that reached step 50,000, last 10,000
  steps): about 400 predators, about 350-360 prey standing, about
  84 prey caught and 25-28 starved per step, 20-22% of predator stores below 50 and a catch in 18% of
  individual-steps, whatever the rule and the arm.
- **Under the share rule a donor turn was rare** (about 0.1 per individual-step against 2.5 without a gate),
  because it needs a fresh catch on one side and a low store on the other in the same pair.
- **Two runs ended early:** the predators died out at step 37 (share rule, shuffled, random births) and at step 33
  (richer rule, shuffled, parent-cell births), in the crash that follows the start, when the 2,000 starting
  predators eat the prey down. No registered run of rungs 13b to 13d died out there; gifts created energy in
  those. Two of 36 runs show that this start can fail without that energy, not how often.
- **What it means:** on the spatial predator-prey base, as on the two well-mixed bases before, conserved gifts did
  not keep reciprocity against defectors under any rule piloted (five rules over the three pilots; correction 2026-12-19: the first pilot, on rung 9a's
  model, kept the 3 : 1 benefit, so conserved gifts were tested in the rung-10 and rung-13d pilots only). Why is not
  tested; the candidates named after the earlier pilots stand (a defector's gain at every first meeting, short
  partnerships, rare returns, failed help, mutation), and here the gain a single gift can bring is small against
  a catch of 20. Three seeds per cell show direction, not rates. By the kill rule rung 9b is recorded as not
  viable on this base with these rules; no further gift rule is tried, and the next step needs the user. In
  the met rungs 0 to 13d gifts create energy (a cost of 0.5 for a benefit of 1.5); the pilots show that these
  conserved rules failed, not that creating energy is necessary.
- **Codex review (2026-12-08, gpt-6.1-sol, medium):** no bug in the loop or the gates that could change the
  verdict, and the kill confirmed from the per-run output (36 runs, 34 to step 50,000, E1 and E2 zero in all).
  Fixed per the review: two rounded entries for donor turns (2.54-2.55), what a closed gate skips, "did not
  separate" replaced by the overlap of ranges with the three-seed caveat, the ecology figures limited to the runs
  that survived, and the last sentence scoped.
