# Rung 17h: results

## Verdict (2026-12-25, 03:40 CET): invalid (unpaid charges in A1 just above the bar)

**Registered result: C1 invalid, C2 invalid.** In arm A1 (refusals charged the full cost of helping), 1.025% of the charges
due were left unpaid over 200,000 states (bar: at most 1%). That breaches validity, and as registered both claims are
invalid, with no reading. A05 left 0.27% unpaid; no run died out in any arm. The interim check at state 100,000 had passed
(A05 0.18%, A1 0.30% unpaid). Run: `./run_all.sh` under `systemd-run --user` (unit `ir-rung17h`), 2026-12-25 00:09 to
03:40 CET, 100.7 CPU-hours; code at commit 78b4839 (code hash f7d66740b50e4922; inherited from 82652e6); raw output
`~/simulation_results/ir_rung17h/`; summaries `data/interim.json`, `data/analysis.json`. The registration has a hard stop
(one attempt).

**Where the unpaid charges came from (descriptive):** almost all of it was debt lost at death (written off: 0). In A1 runs
whose helping lasted, 0.20% was unpaid; in runs whose helping did not last, 1.08% (A05: 0.15% and 0.77%). One plausible
reading: once helping has fallen, the population shrinks (A1 mean 143 in the second half, against 320) and debtors die
before they can pay. The design check looked only at populations where helping held, so the bar was again not checked in
the state the test was likely to produce.

## Numbers (computed by the registered analysis; reported, not a verdict, since the run is invalid)

| Arm (charge on a refusal by standing) | Lasted, of 100 | Fallen below the floor (median state of first fall) | Mean G, states 100,000-200,000 | Mean Bg (help to those in bad standing) | Mean population | Unpaid |
|---|---|---|---|---|---|---|
| A0 (0) | 100 | 0 | 1.00 | 0.068 | 320 | (no charge) |
| A05 (0.5 × cost) | 71 | 29 (138,100) | 0.84 | 0.197 | 279 | 0.27% |
| A1 (1 × cost) | 3 | 97 (92,800) | 0.29 | 0.188 | 143 | 1.025% |

- C1's quantities: gap 97 (bar 20); discordant pairs 97 to 0, one-sided sign test p about 6e-30 (bar 0.01).
- C2's quantity: paired difference in mean Bg, A1 − A0, 95% bootstrap interval 0.100 to 0.140 (bar: above 0).
- These would meet both claims' bars; because validity failed, by the registered rule they are not a result.
- Rung 17g (no debt, other seeds, invalid at state 100,000) showed the same direction: 54, 5 and 1 runs fallen by then.
- Debt paid later: 2.0% (A1) and 1.6% (A05) of the charges due.

**Reading (descriptive, no registered reading applies):** with refusals charged what helping costs, established helping fell
in 97 of 100 runs and help to those in bad standing rose; without the charge it lasted in all 100. This is compatible with
the hypothesis that strictness, and with it established helping, lasts in this model because refusing saves the refuser the
cost. Two tests of it were invalid by their own rules, so it is not tested; and the charge also takes energy from the
refusers, so the arms differ in more than the saving.

## Prediction vs outcome

| Prediction (registered, informed by rung 17g) | Outcome |
|---|---|
| C1 supported ~85% | invalid (its quantities far past the bars) |
| C2 supported ~90% | invalid (its quantity past the bar) |
| Lasting A0 about 97, A05 about 90, A1 about 40 | 100, 71, 3 |
| Validity: unpaid 0.16-0.32% in the design check | 0.27% (A05), 1.025% (A1) |
| Level 1 in PredPreyGrass from this ≤1% | not reached (no test of a design) |

The forecast of the effect was too cautious; the validity forecast missed again, for the same kind of reason as in rung 17g
(a bar checked only where helping held).

## Partial results looked at

The interim numbers (`data/interim.json`: fallen below the floor by state 100,000: 0, 5, 55) were seen when the run had
finished. They change no registered test, bar or setting.
