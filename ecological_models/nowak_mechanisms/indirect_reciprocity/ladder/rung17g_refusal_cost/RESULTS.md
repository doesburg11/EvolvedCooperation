# Rung 17g: results

## Verdict (2026-12-24, 19:33 CET): invalid, stopped by the registered interim check

**Registered result: C1 invalid, C2 invalid.** The interim check at state 100,000 found more than 1% of the charges due
left unpaid in both charged arms (A05 1.80%, A1 2.18%; bar 1%). That breaches validity, and as registered the run stopped
there with no reading. No run died out (0 in every arm). Run: `./run_all.sh` under `systemd-run --user` (unit
`ir-rung17g`), 17:45 to 19:33 CET, 51.4 CPU-hours to the interim check; code at commit 6c6e545 (code hash f4b867df5f1a2330;
inherited from 0a4c0e2); raw output `~/simulation_results/ir_rung17g/` (checkpoints at state 100,000); summary
`data/interim.json`. Seg2 and the analysis did not run. The registration has a hard stop (one attempt), so no repair is run
without a new approval.

**Why the bar was breached (descriptive):** unpaid charges were spread over all runs, not concentrated where helping fell:
every one of the 100 runs in each charged arm left more than 1% unpaid, and runs whose helping held left 1.8% (A05) and 1.9%
(A1) unpaid, against 2.9% and 2.5% in runs that fell. One plausible reading is that some refusers hold an almost empty store
at any time (for example just after giving birth), so the charge cannot be collected in full. The design check before
registering did not measure the unpaid share, so the 1% bar was set without evidence of what the model gives. An unpaid
charge makes the applied charge smaller than registered (about 98% of it), not larger.

## Numbers at the interim check (not registered tests; looked at after the stop)

The interim check registered only validity and the count of runs below the floor (the latter "only informs the user").
The rest of this table was computed afterwards from the same checkpoints, to state 100,000. None of it is a verdict.

| Arm (charge on a refusal by standing) | Runs fallen below the floor by 100,000, of 100 (median state of first fall) | Mean G, states 50,000-100,000 | Mean Bg (help to those in bad standing), 50,000-100,000 | Mean population, 50,000-100,000 | Unpaid share |
|---|---|---|---|---|---|
| A0 (0) | 1 (95,900) | 1.00 | 0.064 | 320 | (no charge) |
| A05 (0.5 × cost) | 5 (58,600) | 0.97 | 0.158 | 312 | 1.80% |
| A1 (1 × cost) | 54 (67,600) | 0.73 | 0.235 | 252 | 2.18% |

- Paired by start: 53 starts fell in A1 but not in A0, none the other way (an exact sign test on these pairs would give
  p about 1e-16; not the registered test, which is at 200,000 and was not reached).
- A run that falls below the floor cannot count as lasting at 200,000 (rung 17d's `p2_summary`), so at most 46 A1 runs could
  still have lasted. How many A0 runs would have lasted is unknown (they could still fall), so C1 cannot be inferred.
- Help to those in bad standing (mean Bg, paired A1 − A0, states 50,000-100,000): +0.17 (paired bootstrap 95% interval
  0.15 to 0.19); A05 − A0: +0.09. In the first 20,000 states mean Bg was 0.066, 0.076 and 0.091.
- Forecast before the run (lasting at 200,000): A0 about 99, A05 about 85, A1 about 65. Not fallen by 100,000: 99, 95, 46.

**Reading (descriptive, no registered reading applies):** the direction is the one the note predicted, and large: with a
refusal by standing costing what helping costs, help to those in bad standing rose and established helping fell below the
floor in about half the runs by state 100,000, against 1 in 100 without the charge. The pattern is descriptively compatible
with the hypothesis that strictness, and with it established helping, lasts in this model because refusing saves the refuser
the cost. This invalid, half-length run cannot test that explanation, and the charge also takes energy from the refusers (the
population fell from 320 to about 252 in A1), so the arms differ in more than the saving.

## Prediction vs outcome

| Prediction (registered) | Outcome |
|---|---|
| C1 supported ~50% | invalid (direction as predicted, descriptive only) |
| C2 supported ~75% | invalid (direction as predicted, descriptive only) |
| Level 1 in PredPreyGrass from this ≤1% | not reached (no test of a design) |
| Validity: not forecast; the 1% unpaid bar was assumed easy | breached in both charged arms (1.8%, 2.2%) |

The miss is in the registration, not in the forecast of the outcome: the validity bar was not checked in the design check.

## Partial results looked at

The interim numbers above were looked at after the stop. They change no registered test, bar or setting.

## Review

Codex (gpt-reserve, medium, 2026-12-24) checked this verdict against the registration and `data/interim.json`: the verdict
(both claims invalid, stopped at the interim check) is correct. Fixed: a claim that the registered gap would already have
been met (wrong, since A0 runs could still fall) and causal wording in the descriptive reading.
