# Rung 17h: does strictness last because refusing saves the refuser the cost? With unpaid charges carried as a debt (pre-registration, 2026-12-25)

**Status:** approved by the user on 2026-12-24 ("run the repaired refusal-cost rerun with debt"); registered before any
registered run. This repeats rung 17g, which was invalid by its own rule (more than 1% of the charges unpaid). **Rung 17g's
numbers at state 100,000 were seen before this registration** (descriptive: helping fell below the floor in 54 of 100 runs
with the full charge, 1 without; `../rung17g_refusal_cost/RESULTS.md`). The forecast below uses them. The claims, arms,
bars, measures and length are rung 17g's, unchanged; only the payment rule and the seeds change. A design check
(disclosed below) was made before registering. Code: `model.py`, `refuse_run.py`, `run_refusal.py`, `tests/`.

## Why

- **Goal:** level 1 with a dilemma in PredPreyGrass (cooperation starting rare arises and lasts while defectors keep
  arising; inside a mixed group a defector does better). This rung explains; it cannot reach a level.
- **How:** the evidence page's design hypothesis (human-cooperation-site `docs/evidence-so-far.md`, "What a Design Would
  Need") has a third part: a protection in which refusing a cheater pays the one who refuses. Rung 17g was meant to test it
  in the grid model, where strictness held, by removing the saving a refusal brings; it was invalid. A valid test turns
  that part into a tested requirement for any later design, or weakens it.
- **Where:** `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17h_refusal_debt`,
  cloned from `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17g_refusal_cost` (only
  the payment rule changes).
- **Chance (judgement, informed by rung 17g's numbers):** C1 supported ~85%, C2 supported ~90%; level 1 in PredPreyGrass
  from this step ≤1%.

## Setting

Rung 17g's setting, unchanged: rung 17c's model at 320 cells, help worth 3 times its cost (b = 3, c = 1, k = 10 acts per
individual per state), no charge on bystanders, unconditional defectors and half-helpers arriving every 200 states, with
mutation. A *refusal by standing* (the donor consulted the receiver's standing, saw it bad, and did not intend to help,
although with the same draw it would have helped a receiver in good standing: Bg ≤ u < G) costs the refuser rcost × c / k.
Defectors (who would not help anyone) are never charged. No random number is drawn for the charge.

**The one change from rung 17g: the debt.** If the refuser's store holds less than the charge, it pays what it holds and
the rest becomes a debt. A debt is paid from the debtor's store as soon as it holds any: at the start of each state (when
its store is the food it ate plus half its carried energy) and whenever it receives help. Each payment is min(store, debt),
taken from the store and k times from the energy account, as the charge itself. A debt is lost when the debtor dies
(starved or not among the survivors); what is still owed at the end of a model call is written off (the runner calls the
model once per 200 states, between two arrivals of a newcomer, so debts are written off every 200 states and at the
run's end; tested). Both count as unpaid. Newborns owe nothing. With rcost = 0 the simulated runs and their measures are
rung 17g's exactly (tested); only the record of payments has three more columns (paid later, lost, written off).

**Design check (disclosed, made before registering):** from Part 2 starts 0 to 3 (seeds 4000 to 4003), 6,000 states,
rcost 0.5 and 1, both models:

| Model | Unpaid share of the charges due |
|---|---|
| rung 17g (no debt) | 1.6% to 2.3% |
| rung 17h (debt) | 0.16% to 0.32% (almost all lost at death; written off about 0) |

About 1.6% to 2.1% of the charges were paid later from debt. The check looked at the unpaid share and, over the last 2,000
states, at mean G, mean Bg and population; it did not look at falls below the floor.

## Arms and runs

Rung 17g's: the first 100 held runs of rung 17c (`run_threshold.p2_sources()`), continued 200,000 states, the same starts
in every arm (paired). **Seeds: 5000 + i** (new; rung 17g used 4000 + i, so rung 17g's futures are not repeated).

| Arm | rcost | Role |
|---|---|---|
| A0 | 0 | control (same batch and code) |
| A05 | 0.5 | reported, no claim |
| A1 | 1 | the test |

**Lasts** (rung 17d's `p2_summary`, unchanged): the run lives to state 200,000, the smoothed help tendency w stays at or
above 0.5 from state 1,000 on, and mean G over the last 100 states is at least 0.5.
**Strictness:** mean Bg over the saved rows in states (100,000, 200,000] while alive, per run.

## Registered claims (rung 17g's, unchanged)

- **C1 (the main claim):** lasting(A0) − lasting(A1) ≥ 20 of 100, and a one-sided exact sign test on the discordant pairs
  gives p < 0.01. Supported if both hold, otherwise not supported.
- **C2 (the mechanism check):** the mean over paired starts of Bg(A1) − Bg(A0) has a 95% bootstrap interval (10,000
  resamples of the pairs, seed 17008; pairs where both runs have rows in the window) entirely above 0.
- **Validity:** at most 5 runs died out in each arm; in A05 and A1 at most 1% of the charges due left unpaid (lost or
  written off). Otherwise both claims are "invalid". A user stop before the end gives "incomplete, no verdict".

**Readings, fixed beforehand (about this model only):**

| Outcome | Reading |
|---|---|
| C1 and C2 supported | Consistent with strictness, and with it established helping, lasting in this model because a refusal by standing saves the refuser the cost of helping; not shown, since the charge also takes energy from the refusers and the arms differ in that too. Supports the third part of the design hypothesis on the evidence page as a requirement worth checking in any design. |
| C2 supported, C1 not | Strictness weakened without the saving, but established helping still lasted: in this model the saving is not what keeps helping, over 200,000 states. The hypothesis is weakened. |
| C2 not supported | No registered evidence that the charge weakened strictness; the reading behind the hypothesis is not supported by this test. |
| invalid or incomplete | No reading. |

## Interim check, budget, order

- **Order:** tests; all arms to state 100,000 (seg1); the interim check; all arms to 200,000 (seg2); analysis.
  `run_all.sh` runs them in order and stops at the first failure.
- **Interim check (registered, at state 100,000; kill rule for hard failure only):** if an arm already breaches validity,
  the run stops and the claims are "invalid". It also records how many runs fell below the floor so far, per arm; that only
  informs the user.
- **Expected cost:** about 0.25 CPU-hours per run (design check), about 75 CPU-hours, about 3 to 4 hours on 30 workers
  (rung 17g took 1 h 46 to state 100,000). Under 6 hours, so no first look is registered.
- **User stop:** `data/user_stop.json`; runs halt at the next block.
- Raw output: `~/simulation_results/ir_rung17h/`; summaries in `data/`; a code hash on every checkpoint.
- **Hard stop:** one attempt; no other charges, seeds or settings without a new approval.

## Entry checks (PredPreyGrass `CLAUDE.md` section 3)

As rung 17g: a test of a mechanism's requirement in the grid model, not a design that could pass a level. Check 5 (strict
at least as good as lenient) is the quantity varied. Check 6 met (G and Bg evolve; unconditional defectors and half-helpers
arrive; mutation). Check 7 reported. Checks 1 to 4 and 8 as in rungs 17c and 17e.

## Forecast (subjective, before any registered run; informed by rung 17g's numbers)

Lasting: A0 about 97 of 100, A05 about 90, A1 about 40. C1 supported ~85%, C2 supported ~90%.

## Review

Codex (gpt-reserve, medium, 2026-12-25), of this registration and the diff against rung 17g: no error found in the debt
logic (energy account, survivor mapping, extinction, write-off, no random number, rcost = 0). Fixed: where debts are
written off is stated precisely (every 200 states, at the end of each model call) and tested; "exactly" for rcost = 0 now
names what is identical (the payment record has three more columns).
