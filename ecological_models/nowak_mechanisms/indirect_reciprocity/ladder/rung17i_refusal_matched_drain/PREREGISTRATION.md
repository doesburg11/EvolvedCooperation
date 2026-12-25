# Rung 17i: does strictness last because refusing saves the refuser the cost, or because the charge drains energy? (pre-registration, 2026-12-25)

**Status:** approved by the user on 2026-12-25 ("ok. do both steps": a third attempt at rungs 17g and 17h, with a
validity measure that counts unpaid charges only up to each run's first fall, and with a matched-drain control arm). Registered
before any registered run. **Rungs 17g's and 17h's numbers were seen before this registration**, including where 17h's
unpaid charges came from (debt lost at death after helping had fallen: 0.20% of the charges unpaid in runs that lasted, 1.08% in
runs that fell; `../rung17h_refusal_debt/RESULTS.md`). **The changed validity measure was chosen after seeing that, and it
would have made rung 17h valid**; it is disclosed as data-informed. Its reason: the bar is there to check that an arm really
carried its charge while the outcome was being decided, and a charge left unpaid after a run's first fall cannot have caused
that fall. The arm Am and claim C3 are new. Everything else is rung 17h's, unchanged, with new seeds. Code: `model.py`,
`refuse_run.py`, `run_refusal.py`, `tests/`.

## Why

- **Goal:** level 1 with a dilemma in PredPreyGrass (cooperation starting rare arises and lasts while defectors keep
  arising; inside a mixed group a defector does better). This rung explains; it cannot reach a level.
- **How:** the evidence page's design hypothesis (human-cooperation-site `docs/evidence-so-far.md`, "What a Design Would
  Need") has a third part: a protection in which refusing a cheater pays the one who refuses. Rungs 17g and 17h removed that
  saving with a charge on refusals and saw established helping collapse, but both were invalid, and the charge also took
  energy from the refusers. Arm Am takes about the same energy without removing the saving. If A1 collapses and Am does not,
  the saving is a better explanation in this model than this drain alone, and the requirement can be checked in any later
  design.
- **Where:** `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17i_refusal_matched_drain`,
  cloned from `EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/rung17h_refusal_debt` (the
  charge mode and the validity measure change).
- **Chance (judgement, informed by rungs 17g and 17h and the design check):** valid ~90%; C1 supported ~90%; C2 supported
  ~90%; C3 supported ~85% (raised from the ~60% in the proposal after the design check showed the drain matched within about
  10% and Am's helping unchanged over 6,000 states); level 1 in PredPreyGrass from this step ≤1%.

## Setting

Rung 17h's setting, unchanged: rung 17c's model at 320 cells, help worth 3 times its cost (b = 3, c = 1, k = 10 acts per
individual per state), no charge on bystanders, unconditional defectors and half-helpers arriving every 200 states, with
mutation. A charge that the store cannot pay becomes a debt, paid as soon as the debtor holds energy, lost at death and
written off every 200 states (rung 17h's rule). No random number is drawn for a charge.

**Two charge modes (parameter rmode of the model; rmode 0 is rung 17h's model exactly, tested):**

- **rmode 0 (arms A0, A05, A1): a refusal by standing** costs the refuser rcost × c / k: the donor consulted the receiver's
  standing, saw it bad, and did not intend to help, although with the same draw it would have helped a receiver in good
  standing (Bg ≤ u < G). Defectors are never charged. At rcost 1, refusing saves the refuser nothing.
- **rmode 1 (arm Am, the matched-drain control): every meeting with a receiver seen in bad standing** costs the donor
  c / k (rcost 1), whether it then helps, refuses or is unable, and whatever its genes (defectors who consult are charged
  too). Refusing therefore still saves the full cost of helping, as in A0, while about as much energy is taken as in A1
  when helping is established.

**Design check (disclosed, made before registering):** from Part 2 starts 0 to 3 with rung 17g's seeds (4000 to 4003),
6,000 states, rcost 0 and 1 in rmode 0, rcost 1 in rmode 1:

| Arm (check) | Charge due per state | Unpaid share | Mean G, states 4,000-6,000 | Mean Bg | Population |
|---|---|---|---|---|---|
| A0 | 0 | none | 1.00 | 0.01-0.10 | 320 |
| A1 | 33.2-37.4 | 0.21-0.33% | 0.99-1.00 | 0.04-0.10 | 320 |
| Am | 36.7-37.7 | 0.23-0.34% | 1.00 | 0.01-0.11 | 320 |

Am took 1% to 10% more energy than A1 per state. The check did not run long enough to see falls below the floor.

**What Am does not equalise (named before the run):** Am also charges defectors and helpers, A1 only conditional refusers,
so the two arms differ in who pays as well as in the saving; the drain is matched only approximately (1% to 10% more in Am
in the check), not equalised run by run. C3 can therefore reject the simple account that this amount of energy taken
explains the collapse; it cannot show that the saving is the only cause.

## Arms and runs

Rung 17h's: the first 100 held runs of rung 17c (`run_threshold.p2_sources()`), continued 200,000 states, the same starts
in every arm (paired). **Seeds: 6000 + i** (new; rungs 17g and 17h used 4000 + i and 5000 + i).

| Arm | rcost | rmode | Role |
|---|---|---|---|
| A0 | 0 | 0 | control (same batch and code) |
| A05 | 0.5 | 0 | reported, no claim |
| A1 | 1 | 0 | the test: the saving removed |
| Am | 1 | 1 | the matched-drain control: energy taken, saving kept |

**Lasts** (rung 17d's `p2_summary`, unchanged): the run lives to state 200,000, the smoothed help tendency w stays at or
above 0.5 from state 1,000 on, and mean G over the last 100 states is at least 0.5. **First fall:** the first state at which
w is below 0.5. **Strictness:** mean Bg over the saved rows in states (100,000, 200,000] while alive, per run.

## Registered claims

- **C1 (rung 17h's main claim, unchanged):** lasting(A0) − lasting(A1) ≥ 20 of 100, and a one-sided exact sign test on the
  discordant pairs gives p < 0.01.
- **C2 (rung 17h's mechanism check, unchanged):** the mean over paired starts of Bg(A1) − Bg(A0) has a 95% bootstrap
  interval (10,000 resamples of the pairs, seed 17009; pairs where both runs have rows in the window) entirely above 0.
- **C3 (new, the drain control):** lasting(Am) − lasting(A1) ≥ 20 of 100, and a one-sided exact sign test on the discordant
  pairs (Am vs A1) gives p < 0.01.
- **Validity (changed, data-informed, see Status):** at most 5 runs died out in each arm; in A05, A1 and Am at most 1% of the
  charges due **up to each run's first fall** (or to its end if it never fell; read at the last saved state, every 100th,
  at or before that point) left unpaid. Otherwise all three claims are "invalid". The whole-run unpaid share (rung 17h's
  measure) is reported. A user stop before the end gives "incomplete, no verdict".
- **Reported, no claim:** lasting(A0) − lasting(Am) (how much the drain alone cost), A05, charges per state, census.

**Readings, fixed beforehand (about this model only):**

| Outcome | Reading |
|---|---|
| C1, C2 and C3 supported | Consistent with established helping lasting in this model because a refusal by standing saves the refuser the cost of helping: removing the saving made it collapse, while taking about as much energy without removing the saving did not make it collapse to the same degree. Supports the third part of the design hypothesis as a requirement worth checking in any design. |
| C1 supported, C3 not | Removing the saving and taking the energy were not told apart: the energy taken may explain the collapse. The saving reading is not supported over the drain reading. |
| C1 not supported | Rungs 17g and 17h are not repeated with valid numbers; the saving is not shown to keep helping over 200,000 states. |
| C2 not supported (with C1) | Helping collapsed without a registered rise in help to those in bad standing; the route through strictness is not shown. |
| invalid or incomplete | No reading. |

The three-arm test (A0, A05, A1 with C1 and C2) is the user's step 2; with Am and C3 it is step 1. Both are read from this
one run.

## Interim check, budget, order

- **Order:** tests; all arms to state 100,000 (seg1); the interim check; all arms to 200,000 (seg2); analysis.
  `run_all.sh` runs them in order and stops at the first failure.
- **Interim check (registered, at state 100,000; kill rule for hard failure only):** if an arm already breaches validity
  (measured as above, up to state 100,000), the run stops and the claims are "invalid". It also records how many runs fell
  below the floor so far, per arm; that only informs the user.
- **Expected cost:** rung 17h took 100.7 CPU-hours for three arms; with Am about 130-140 CPU-hours, about 4.5 to 5 hours
  on 30 workers. Under 6 hours, so no first look is registered.
- **User stop:** `data/user_stop.json`; runs halt at the next block.
- Raw output: `~/simulation_results/ir_rung17i/`; summaries in `data/`; a code hash on every checkpoint.
- **Hard stop:** one attempt; no other charges, seeds or settings without a new approval.

## Entry checks (PredPreyGrass `CLAUDE.md` section 3)

As rungs 17g and 17h: a test of a mechanism's requirement in the grid model, not a design that could pass a level. Check 5
(strict at least as good as lenient) is the quantity varied. Check 6 met (G and Bg evolve; unconditional defectors and
half-helpers arrive; mutation). Check 7 reported. Checks 1 to 4 and 8 as in rungs 17c and 17e.

## Forecast (subjective, before any registered run; informed by rungs 17g, 17h and the design check)

Lasting: A0 about 98 of 100, A05 about 70, A1 about 5, Am about 85. Valid ~90%; C1 ~90%, C2 ~90%, C3 ~85%.

## Review

Codex (gpt-reserve, medium, 2026-12-25), of this registration and the diff against rung 17h: rmode 1 implements the
registered control and rmode 0 is unchanged; the cumulative record and the pre-fall measure match the registration; the
data-informed change is disclosed adequately. Fixed: Am's remaining confounds are named above (it charges defectors and
helpers too; the drain is matched only approximately) and the Why wording made comparative; tests added for a checkpoint
round trip with a real summary, rows after extinction (excluded because last_state is at most the extinction state), and an
invalid Am alone.
