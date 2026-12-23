# Rung 17d: how much must help be worth? Results

**Status: FINISHED 2026-12-23 (20:36 CET). C1 supported, C2 supported** (verdict below). Pre-registration: [`PREREGISTRATION.md`](PREREGISTRATION.md), approved by the
user on 2026-12-23 ("run the full design").

## Run

- Code: `threshold.py`, `run_threshold.py`, `run_all.sh`, `tests/` (20 tests, pytest exit code 0), pushed before the
  run. Experiment hash `699bd691a077d6f8`, checked on every checkpoint and summary.
- Inherited files are byte-identical to rung 17c's verdict commit `09f0e2c` (checked by the runner at every stage).
- Command: `systemd-run --user --unit ir-rung17d ... rung17d_benefit_threshold/run_all.sh`.
- Raw output: `~/simulation_results/ir_rung17d/` (one checkpoint per run). Summaries: `data/`.

## Reviews before the run

- **Draft (Codex, gpt-6.3-astra, medium):** four material findings, fixed; targeted re-review: two further points,
  fixed (see the pre-registration).
- **Code (same model and effort):** four material findings, fixed, including a pre-run correction of the budget rule
  (disclosed in the pre-registration, section "Budget check"). **Targeted re-review:** one further point (Part B's CPU
  time was missing from the budget total), fixed with a test.
- A smoke test ran every stage (first look, budget check, analysis) on synthetic checkpoints before the launch.

## Part B (dilemma), registered, finished 2026-12-23 at 13:58 CET

| b / c | Discriminators' share at state 200 (mean, upper bound) | All discriminators | All defectors | Lower bound of the difference | Dilemma |
|---|---|---|---|---|---|
| 3 | 0.00, 0.00 | 320.0 | 97.0 | 222.7 | yes |
| 2.5 | 0.00, 0.00 | 320.0 | 97.0 | 222.7 | yes |
| 2 | 0.00, 0.00 | 229.2 | 97.0 | 131.3 | yes |
| 1.5 | 0.00, 0.00 | 112.0 | 97.0 | 14.5 | yes |
| 1.25 | 0.00, 0.00 | 98.4 | 97.0 | 1.1 | yes |

No run died out. Defectors win inside mixed groups at every b / c; the gain to a group of helpers shrinks from 223
individuals at 3 to about 1 at 1.25, still above zero.

## First look (Part 1 at state 60,000)

Written by the runner on 2026-12-23 at 14:13 CET (`data/look.json`); seg1 ran 13:58-14:13 CET. Looked at by the
assistant and reported to the user; it informs the user only, and nothing registered was changed because of it.

| | b / c = 2.5, T | 2.5, X | 2, T | 2, X |
|---|---|---|---|---|
| Runs with a first rise (w ≥ 0.5) | 2 of 100 | 0 | 3 of 100 | 0 |
| w ≥ 0.5 at state 60,000 | 1 | 0 | 1 | 0 |
| Established (w ≥ 0.9) | 0 | 0 | 0 | 0 |
| Died out | 0 | 0 | 0 | 0 |

For comparison, rung 17c at b / c = 3 had 35 of 200 first rises and 10 of 200 established at this point.

**Cost:** 7.1 CPU-hours for Part 1 so far; about 71 projected for Part 1 at the current rate. With Part 2 (about 60-80
expected) the total comes to about 130-150 CPU-hours, below the budget of 250.

**New prediction:** C1 supported about 80%, C2 about 93% (no new evidence on Part 2), both about 70%: unchanged.
**Advice to the user:** continue. No rule applies, and the run is cheap.

## Status look (2026-12-23, 16:45 CET, not registered)

At the user's request for a status, the assistant read the checkpoints while the run went on (read-only script,
nothing registered changed). Part 1 had reached state 300,000 in all 400 runs; Part 2 had 36-46 of 100 runs finished
per setting.

| | Count |
|---|---|
| Part 1, established by 300,000: b / c 2.5 T, X | 18 of 100, 0 |
| Part 1, established by 300,000: b / c 2 T, X | 2 of 100, 0 |
| Part 2, lasts (finished runs): b / c 3, 2.5, 2 | 36 of 36, 33 of 38, 16 of 44 |
| Part 2, lasts (finished runs): b / c 1.5, 1.25 | 0 of 46, 0 of 45 |
| Died out, anywhere | 0 |

CPU so far: 39 h for Part 1, 42 h for Part 2; about 180 CPU-hours expected in total (budget 250).

**New prediction:** C1 supported about 90% (was 80%: 2 of the 20 allowed are used at half time), C2 about 97%
(was 93%: the reference holds and neither 1.5 nor 1.25 has a lasting run), both about 87%. **Advice:** continue.

## Second status look (2026-12-23, 19:58 CET, not registered)

Read-only, nothing changed. The budget check passed at 18:41 (`data/budget.json`: 137 CPU-h spent, 182 projected,
budget 250). Part 2 finished; lasting runs out of 100: 99 at b / c 3, 87 at 2.5, 37 at 2, 0 at 1.5, 0 at 1.25; none
died out. Part 1 runs finished at 600,000: established 3 of 76 at b / c 2 (T), 0 of 76 (X); 18 of 67 at 2.5 (T),
0 of 76 (X). New prediction: C1 about 97%, C2 about 99%, both about 96%. Advice: continue.

## Verdict (registered, 2026-12-23, analysis at 20:36 CET)

Run 13:58-20:36 CET (6 h 38 min), 186 CPU-hours (budget 250; the budget check at state 300,000 projected 182, no
stop). No user stop. No run died out anywhere. Summaries: `data/analysis.json` (written by the runner at commit
`7788e4d`, experiment hash `699bd691a077d6f8`).

**C1 (at b / c = 2, helping does not become established from none): SUPPORTED.** Part 1 at 2 is classified
**fails to arise**: 5 of 100 T runs established within 600,000 states (95% interval 2-11%; at most 20 allowed); 0 of
100 X runs (shuffled reputations) ever established. No run died out (T and X).

**C2 (after a cut from 3 to 1.5 or to 1.25, established helping does not last): SUPPORTED.** Part 2 is valid (the
reference at 3 lasts in 99 of 100 runs, at least 90 needed); helping lasted 200,000 states in 0 of 100 runs at 1.5 and
0 of 100 at 1.25 (95% interval 0-3.7% each; at most 20 allowed). No run died out.

### Part 1: from no helping at all (600,000 states, 100 runs per arm)

| | b / c = 2.5, T | 2.5, X | 2, T | 2, X |
|---|---|---|---|---|
| Established (w ≥ 0.9) | **39** (30-49%) | 0 | **5** (2-11%) | 0 |
| Classification | undecided | | fails to arise | |
| Holds (rung 17c's rule, reported only) | 28 | | 1 | |
| Runs with a first rise (w ≥ 0.5) | 70 | | 34 | |
| False starts (falls back after a first rise, total) | 81 | | 53 | |
| Median state of establishment | 325,021 | | 302,697 | |
| Highest w in any X run | | 0.52 | | 0.58 |
| Died out | 0 | 0 | 0 | 0 |

For comparison, rung 17c at b / c = 3 with the same rules: 177 of 200 held to state 600,000.

### Part 2: established helping, benefit cut (200,000 states, 100 runs each, T only)

| b / c | 3 (reference) | 2.5 | 2 | 1.5 | 1.25 |
|---|---|---|---|---|---|
| Lasts | **99** | **87** | **37** | **0** | **0** |
| Classification | lasts | lasts | undecided | fails to last | fails to last |
| Runs with a fall below w 0.5 | 1 | 13 | 63 | 100 | 100 |
| Median state of the first fall | 95,893 | 61,742 | 86,697 | 7,784 | 7,423 |
| w back above 0.5 after the fall (entry check 7) | 0 | 1 | 5 | 22 | 18 |
| Mean population | 319 | 302 | 140 | 95 | 94 |

At 1.5 and 1.25 helping fell in every run, half of them within about 7,500 states; in about a fifth w later rose above
0.5 again, but none of those runs met the lasting rule. The populations of 94-95 are close to the 97 of an all-defector
world (Part B).

### Part B (dilemma)

Table above: dilemma "yes" at every b / c (defectors win inside mixed groups; a group of helpers is larger than a group
of defectors, by a lower bound of 1.1 individuals at 1.25).

### Prediction against outcome

| Event | Predicted (registration) | Outcome |
|---|---|---|
| Part 1 at 2 fails to arise | 80% | yes (5 of 100) |
| Part 1 at 2.5: fails / undecided / arises | 50% / 40% / 10% | undecided (39 of 100) |
| Part 2 valid | 97% | yes (99 of 100) |
| Part 2 at 2.5: fails / undecided / lasts | 25% / 40% / 35% | lasts (87 of 100) |
| Part 2 at 2: fails / undecided / lasts | 55% / 43% / 2% | undecided (37 of 100) |
| Part 2 at 1.5 and 1.25 both fail | 93% | yes (0 and 0) |
| Part B group-benefit test not passed at 1.25 | 60% | missed: passed (lower bound 1.1) |
| C1 and C2 both supported | about 70% | yes |

The forecast was too pessimistic about 2.5: helping arose there more often (39 against a pilot 0 of 10 within 160,000
states) and lasted in 87 of 100 runs. The pilot's shorter runs may have missed later arisings: in the main run most establishments came after state
160,000 (median about 325,000).

### What it means (as registered)

In this model, at b / c = 2, helping by reputation became established from none in 5 of 100 runs within 600,000
states, and after a cut from 3 to 1.5 or 1.25 helping lasted 200,000 states in none of 100 runs. The value modelled for
predator-prey-grass (about 1.2-1.33, rung 18b) lies below 1.5 and 2 and around 1.25. This is **consistent with** a
too-small benefit being enough to explain why reputation did not work in predator-prey-grass, **but does not show
it**: the two worlds differ in much more than the benefit. If failure at 2 also implies failure at every lower value
(an assumption, not tested), C1 also suggests that the simple model's threshold of about 1.6, used in rung 18b's
screen, understates what arising from none needs in this model. Between 2 and 2.5 the picture changes (arising 5 to
39 of 100, lasting 37 to 87 of 100), but no threshold was registered or is claimed. No level label changes; no count in
the re-grade changes.
