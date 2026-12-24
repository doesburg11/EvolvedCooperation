# Rung 17g: does strictness last because refusing saves the refuser the cost? (pre-registration, 2026-12-24)

**Status:** approved by the user on 2026-12-24 ("run the refusal cost rung in the grid model"); registered before any
registered run. A design check (3,000 states from two starts with the full charge, to see how often the charge applies) was
made before registering and is disclosed below. Code: `model.py`, `refuse_run.py`, `run_refusal.py`, `tests/`.

## Why

- **Goal:** level 1 with a dilemma in PredPreyGrass (cooperation starting rare arises and lasts while defectors keep
  arising; inside a mixed group a defector does better). This rung explains; it cannot reach a level.
- **How:** the paper note PredPreyGrass `research_notes/large_gain_aimed_help/README.md` (section 2) found that in every
  earlier screen where strictness could evolve (leaving a slacking partner, memory of the partner's last act, a public
  record of fair splitting) strictness fell, while in this grid model it held. One plausible reason, read from the rules:
  here a refusal by standing costs the refuser no search and saves it the cost of helping, and cheaters keep arriving. The
  evidence page now states a design hypothesis built on that reading (human-cooperation-site `docs/evidence-so-far.md`,
  "What a Design Would Need"). This rung tests the reading: it removes the saving and asks whether strictness and established
  helping still last.
- **Where:** `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17g_refusal_cost`, cloned
  from `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17f_partial_charge` (the latest
  rung, with the Part 2 runner and the reproduction tests).
- **Chance (judgement):** C1 supported ~50%, C2 supported ~75% (below); level 1 in PredPreyGrass from this step ≤1%.

## Setting

Rung 17c's model at 320 cells, help worth 3 times its cost (b = 3, c = 1, k = 10 acts per individual per state), no charge
on bystanders (rung 17f's model with moved False; rcost 0 reproduces rung 17e's arm R exactly, tested). Unconditional
defectors and half-helpers arrive every 200 states, with mutation, as in rungs 17c to 17f. Assessment by standing: a donor is
seen as good if it helped or if the receiver was in bad standing (unchanged).

**The charge (the one change):** a *refusal by standing* is a decision that standing changed: the donor consulted the
receiver's standing, saw it bad, and did not intend to help, although with the same draw it would have helped a receiver in
good standing (Bg ≤ u < G, with G the inherited chance to help those in good standing and Bg those in bad standing). Each
such refusal costs the refuser rcost × c / k from its store (and k times the amount actually paid in its energy account, as
the help it withheld would have). Defectors (who would not help anyone) are never charged; nothing else changes. At rcost = 1 a refusal by
standing costs exactly what helping would have, so strictness saves the refuser nothing. If the store holds less than the
charge, it pays what it holds; the rest is unpaid, counted, and not charged anywhere. No random number is drawn for the charge.

**Design check (disclosed, made before registering):** from Part 2 starts 0 and 1 with rcost = 1, over 3,000 states:
about 337 to 359 charged refusals per state (about a tenth of all decisions, most of them of cooperators seen in bad
standing after an observation or assessment error), about 34 to 36 energy per state charged, population 320, mean G 1.0,
mean Bg 0.035 and 0.076. The help acts create about (b − c) / k × 2,850 ≈ 570 energy per state, so the charge is small next
to the gain to the population. The check did not look beyond 3,000 states.

## Arms and runs

Established helping, continued 200,000 states (rung 17e's Part 2 design): the first 100 held runs of rung 17c
(`run_threshold.p2_sources()`), seeds 4000 + i, the same starts and seeds in every arm (paired).

| Arm | rcost | Role |
|---|---|---|
| A0 | 0 | control (same batch and code; reproduces rung 17e's R) |
| A05 | 0.5 | reported, no claim |
| A1 | 1 | the test |

**Lasts** (rung 17d's `p2_summary`, unchanged): the run lives to state 200,000, the smoothed help tendency w stays at or
above 0.5 from state 1,000 on, and mean G over the last 100 states is at least 0.5.
**Strictness:** mean Bg (the inherited chance to help those in bad standing; low is strict) over the saved rows in states
(100,000, 200,000] while alive, per run.

## Registered claims

- **C1 (the main claim):** with rcost = 1, established helping lasts in fewer runs than without: lasting(A0) − lasting(A1)
  ≥ 20 of 100, and a one-sided exact sign test on the discordant pairs (A0 lasts and A1 not, against the reverse) gives
  p < 0.01. Supported if both hold, otherwise not supported.
- **C2 (the mechanism check):** with rcost = 1 strictness is weaker: the mean over paired starts of Bg(A1) − Bg(A0) has
  a 95% bootstrap interval (10,000 resamples of the pairs, seed 17007; pairs where both runs have rows in the window)
  entirely above 0. Supported or not supported.
- **Validity:** at most 5 runs died out in each arm; in A05 and A1 at most 1% of the charges due left unpaid. Otherwise both
  claims are "invalid". A user stop before the end gives "incomplete, no verdict".

**Readings, fixed beforehand (about this model only):**

| Outcome | Reading |
|---|---|
| C1 and C2 supported | Consistent with strictness, and with it established helping, lasting in this model because a refusal by standing saves the refuser the cost of helping; not shown, since the charge also takes energy (about 6% of the gain, design check) and the arms differ in that too. Supports the design hypothesis on the evidence page as a requirement worth checking in any design. |
| C2 supported, C1 not | Strictness weakened without the saving, but established helping still lasted: in this model the saving is not what keeps helping, over 200,000 states. The hypothesis on the evidence page is weakened. |
| C2 not supported | No registered evidence that the charge weakened strictness: the reading of the note (section 2) is not supported by this test. Other reasons strictness held (for example that the help it withholds from defectors benefits the refuser's neighbours, often relatives) remain possible and are not shown. |
| invalid or incomplete | No reading. |

## Interim check, budget, order

- **Order:** tests; all arms to state 100,000 (seg1); the interim check; all arms to 200,000 (seg2); analysis.
  `run_all.sh` runs them in order and stops at the first failure.
- **Interim check (registered, at state 100,000; kill rule for hard failure only):** if an arm already breaches validity
  (more than 5 runs died out, or more than 1% of the charges unpaid in a charged arm), the run stops and the claims are
  "invalid". It also records how many runs fell below the floor so far, per arm; that only informs the user.
- **Expected cost:** about 0.2 to 0.4 CPU-hours per run (design check; rung 17e's arm R took 41 CPU-hours for 100), so 60
  to 120 CPU-hours, about 2 to 4 hours on 30 workers. Under 6 hours, so no first look is registered.
- **User stop:** `data/user_stop.json`; runs halt at the next block.
- Raw output: `~/simulation_results/ir_rung17g/`; summaries in `data/`; a code hash on every checkpoint.
- **Hard stop:** one attempt; no other charges, seeds or settings without a new approval.

## Entry checks (PredPreyGrass `CLAUDE.md` section 3)

A test of a mechanism's requirement in the grid model, not a design that could pass a level. Check 5 (strict at least as
good as lenient) is the quantity varied: at rcost = 1 strict donors no longer do better than lenient ones by the cost they
save. Check 6 met (G and Bg evolve; unconditional defectors and half-helpers arrive; mutation). Check 7 reported (falls and
recoveries). Checks 1 to 4 and 8 as in rungs 17c and 17e.

## Forecast (subjective, before any registered run)

Lasting: A0 about 99 of 100 (rung 17e's R: 99), A05 about 85, A1 about 65. C1 supported ~50%, C2 supported ~75%.

## Review

Codex (gpt-reserve, medium, 2026-12-24), of this registration, the diffs of `model.py` and `refuse_run.py` against rung 17f,
`run_refusal.py` and the tests. It confirmed the charge conditions, that rcost = 0 draws no random number, C1, validity, the
interim rule and the verdict branches. Fixed: the condition Bg ≤ u is now explicit in the code (`refusal_by_standing`) and
tested; the energy account is charged the amount actually paid (stated); the C2 bootstrap is paired, as the arms share
starts and seeds; the block size of 20,000 states is asserted; the reading if C2 is not supported no longer claims another
reason.
