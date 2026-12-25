# Rung 17i: results

## Verdict (2026-12-25, 15:32 CET): C1, C2 and C3 supported; valid

**Registered result: C1 supported, C2 supported, C3 supported.** Validity held: no run died out in any arm, and up to each
run's first fall 0.14% (A05), 0.18% (A1) and 0.29% (Am) of the charges due were left unpaid (bar: at most 1%; this
measure was chosen after seeing rung 17h, disclosed in the registration). Run: `./run_all.sh` under `systemd-run --user`
(unit `ir-rung17i`), 2026-12-25 10:39 to 15:32 CET, 141.7 CPU-hours; code at commit aa0bf10 (code hash 327122d0767f3df8;
inherited from c40520e); raw output `~/simulation_results/ir_rung17i/`; summaries `data/interim.json`, `data/analysis.json`.
The interim check at state 100,000 had passed (unpaid 0.17%, 0.19%, 0.30%). The registration has a hard stop (one attempt).

- **C1** (A0 vs A1): helping lasted in 99 and 4 runs, gap 95 (bar 20); discordant pairs 95 to 0, one-sided sign test
  p = 2.5e-29 (bar 0.01).
- **C2** (help to those in bad standing, A1 − A0, paired): mean Bg 0.219 against 0.065; 95% bootstrap interval of the
  difference 0.131 to 0.177 (100 pairs; bar: above 0).
- **C3** (Am vs A1): helping lasted in 100 and 4 runs, gap 96 (bar 20); discordant pairs 96 to 0, p = 1.3e-29 (bar 0.01).

**Registered reading (C1, C2 and C3 supported):** consistent with established helping lasting in this model because a
refusal by standing saves the refuser the cost of helping: removing the saving made it collapse, while taking about as much
energy without removing the saving did not. This supports the third part of the design hypothesis on the evidence page as a
requirement worth checking in any design. As registered, it does not show that the saving is the only cause: Am also
charges defectors and helpers, A1 only conditional refusers, so the arms differ in who pays as well as in the saving.

## Numbers

| Arm | Lasted, of 100 | Fallen below the floor (median state of first fall) | Mean G, states 100,000-200,000 | Mean Bg (help to those in bad standing) | Mean population | Charge per state before the first fall | Unpaid up to the first fall (whole run) |
|---|---|---|---|---|---|---|---|
| A0 (no charge) | 99 | 1 (31,300) | 0.99 | 0.065 | 318 | 0 | (no charge) |
| A05 (0.5 × cost on refusals by standing) | 78 | 22 (143,600) | 0.90 | 0.214 | 293 | 14.8 | 0.14% (0.23%) |
| A1 (1 × cost on refusals by standing) | 4 | 96 (100,200) | 0.30 | 0.219 | 145 | 28.2 | 0.18% (0.88%) |
| Am (1 × cost on every meeting seen bad) | 100 | 0 | 1.00 | 0.073 | 320 | 37.2 | 0.29% (0.29%) |

- **The drain was not smaller in Am:** before the first fall Am took 37.2 per state against A1's 28.2 (about 30% more; the
  design check, at the start, had shown 1-10% more). Over whole runs Am's charges were 2.5 times A1's, since A1's charges
  fell with its helping.
- **Am against A0:** lasting 100 against 99 (gap −1, reported, no claim); strictness about the same (0.073 against 0.065).
  The energy taken in Am was not associated with a detectable drop in lasting or strictness over 200,000 states (no
  registered test of Am against A0).
- After a fall, helping came back above the floor at some later state in 20 A1 runs and 3 A05 runs; it lasted to the end in 4 and
  78 by the registered rule.
- Debt paid later: 2.0% (A1), 1.6% (A05), 2.1% (Am) of the charges due; written off: 0. Unpaid after the first fall, which
  does not count by the registered measure, is why A1's whole-run share (0.88%) is higher.
- Rungs 17g and 17h (other seeds, invalid by the earlier measure) showed the same direction: 54/5/1 fallen by state 100,000
  in 17g; lasted 100/71/3 in 17h.

## Prediction vs outcome

| Prediction (registered, informed by rungs 17g and 17h) | Outcome |
|---|---|
| Valid ~90% | valid (unpaid at most 0.29% up to first fall) |
| C1 supported ~90% | supported |
| C2 supported ~90% | supported |
| C3 supported ~85% (60% in the proposal, raised after the design check) | supported |
| Lasting A0 about 98, A05 about 70, A1 about 5, Am about 85 | 99, 78, 4, 100 |
| Level 1 in PredPreyGrass from this ≤1% | not reached (no test of a design) |

The forecast was close for A0, A05 and A1 and too cautious for Am: the drain alone weakened helping less than I expected.
The validity forecast held, unlike in rungs 17g and 17h, but only with a measure chosen after seeing rung 17h.

## Partial results looked at

The interim numbers (`data/interim.json`: fallen below the floor by state 100,000: 1, 4, 47, 0) were looked at during the
run, at the user's status request (13:31), and gave a new prediction (valid ~95%, C1 ~95%, C3 ~93%). They changed no
registered test, bar or setting.

## Review

Codex (gpt-reserve, medium, 2026-12-25), of this write-up, the READMEs, the site pages and the research note against the
computed numbers and the registration: verdicts applied as registered; no number inconsistent. Fixed: "the same energy" on
the site changed to "about as much energy" (Am took about 30% more); "cost helping nothing measurable" changed to "not
associated with a detectable drop" (no registered Am-A0 test); the short README summaries now say the unpaid measure was
chosen after seeing rung 17h; a broken link on the site repaired.
