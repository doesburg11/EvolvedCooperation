# Rung 17e: does helping by reputation need a gain to the population? Results

**Status: FINISHED 2026-12-24 (01:01 CET). C1 supported, C2 supported** (verdict below). Pre-registration:
[`PREREGISTRATION.md`](PREREGISTRATION.md), approved by the user on 2026-12-23 ("run the registered design"). One
attempt; hard stop after it.

## Run

- Code: `model.py`, `moved_run.py`, `run_moved.py`, `run_all.sh`, `tests/` (28 tests, pytest exit code 0, also run by
  `run_all.sh` before the stages), pushed before the run at commit `7fc2f1b`. Experiment hash `a054f877f29ad3a9`, checked
  on every checkpoint and summary.
- Inherited files are byte-identical to rung 17d's verdict commit `0a96fda` (checked by the runner at every stage).
- Command: `systemd-run --user --unit=ir-rung17e --collect /bin/bash .../rung17e_moved_benefit/run_all.sh`.
- Run 22:12 CET (2026-12-23) to 01:01 CET (2026-12-24), 2 h 49 min; 81.7 CPU-hours (budget 200; the budget check at
  state 300,000 projected 81.8, no stop). No user stop. No run died out anywhere. Nothing was left unpaid in any run.
- Raw output: `~/simulation_results/ir_rung17e/` (one checkpoint per run). Summaries: `data/partB.json`,
  `data/budget.json`, `data/analysis.json`.

## Reviews before the run

Listed in the pre-registration: three reviews of the draft, one of the registration after the pilot, one of the model
code, one of the runner (Codex, gpt-6.2-sol, medium; four material findings fixed, targeted re-review confirmed the fixes).

## Status looks (not registered)

At the user's requests for a status the assistant read the checkpoints while the run went on (read-only, nothing
registered changed). At 23:10 CET: 60 of 100 R runs finished, all lasting, none fell; M and Part 1 not started.
Prediction kept (C1 85%, C2 92%, both about 80%); advice: continue. At 00:34 CET only the progress (Part 2 finished,
Part 1 past the budget check) was read for an ETA, no outcomes.

## Part B (validity check), finished 2026-12-23 at 22:14 CET

| | Value |
|---|---|
| All discriminators, mean population (states 501-1,000, 10 runs) | 95.4 |
| All defectors (10 runs) | 96.8 |
| Difference, 95% interval (registered bound ±15) | −1.7 to −1.2 |
| Unpaid share, pooled (at most 1%) | 0 |
| **Gate** | **passed** |
| Discriminators' share at state 200 in mixed shuffled runs: mean, upper bound | 0.41, 0.62 |

Without the charge (rung 17d at b / c = 3): 320 against 97. With it, a world of helpers was slightly *smaller* than a
world of defectors. Reported, not criteria: the within-group disadvantage was **not shown** (upper bound 0.62, not below
0.5; pilot mean 0.30), and the group benefit was not shown either (as intended). So this setting is "no dilemma" on both
halves of the framework's test. That was expected for the group half; that defectors were not shown to win inside mixed
groups under the charge was not predicted and is one open point: helpers who are charged as bystanders too, and defectors
who pay as bystanders without being helped, may change the within-group comparison (not tested here).

## Verdict (registered, analysis at 01:01 CET)

**C1 (under the bystander charge, helping is established from none in at most 20 of 100 T runs): SUPPORTED.** Part 1 is
classified **fails to arise**: 12 of 100 T runs established within 600,000 states (95% interval 7-20%); 0 of 100 X runs
(shuffled reputations) ever established. No run died out; nothing unpaid.

**C2 (removing the gain lowers how often established helping lasts): SUPPORTED.** Part 2 is valid (R lasts in 99 of
100, at least 90 needed; no run died out; nothing unpaid). R lasted in 99 runs, M in 56: a gap of **43** (at least 20
needed). Discordant pairs: 44 starts where R lasted and M did not, 1 the other way; exact one-sided sign test p = 1.3 ×
10⁻¹² (below 0.01 needed).

**Population rule against X:** for T (states 200,001-300,000) the difference to X is −0.6 to −0.2 individuals, and for
M (states 100,001-200,000, cross-experiment: M and X start differently) +0.8 to +1.2; both upper limits are at most +15.
By the registered rule this would qualify a "lasts" or "arises" as "with no gain to the population above about 15
individuals (against X)"; neither arm was so classified (M undecided, T fails to arise), so here the rule only bounds the
gain. All 100 X runs were alive at state 300,000; no census was
left out.

### Part 2: established helping, 200,000 states, paired by start (100 runs each)

| | R (no charge) | M (charge) |
|---|---|---|
| Lasts | **99** | **56** |
| Classification (reported) | lasts | undecided |
| Runs with a fall below w 0.5 | 1 | 44 |
| Median state of the first fall (quartiles) | 95,893 | 133,705 (116,149-165,328) |
| w back above 0.5 after the fall | 0 | 6 (none met the lasting rule) |
| w at the end in runs that fell | - | 0.00-0.30 |
| Lowest w in lasting runs | - | 0.57 |
| Mean population | 319 | 95 |
| Help acts charged (all runs) | - | 9.2 × 10⁹ |
| Share of payments made by helpers (g ≥ 0.5) | - | 98.7% |

In M helping held for a long time and then fell: the first falls came late (median about 134,000 states, against 7,500
at b / c 1.5 and 1.25 in rung 17d), and runs that fell went down to almost no helping. Because helpers were most of the
population, they also paid almost all of the charge (98.7%).

### Part 1: from no helping at all (600,000 states, 100 runs per arm)

| | T | X |
|---|---|---|
| Established (w ≥ 0.9) | **12** (7-20%) | 0 |
| Classification | fails to arise | |
| Holds (rung 17c's rule, reported only) | 5 | |
| Runs with a first rise (w ≥ 0.5) | 27 | 6 |
| False starts (total) | 32 | |
| Median state of establishment | 346,752 | |
| Highest w in any run | 1.00 | 0.74 |
| Mean population, states 200,001-300,000 (median of runs) | 93.1 | 93.6 |
| Died out | 0 | 0 |

For comparison, rung 17c at b / c = 3 without the charge (an earlier batch, same rules): 190 of 200 established, 177 of
200 held. Rung 17d at b / c = 2 (gain 132 individuals, no charge): 5 of 100 established.

### Prediction against outcome

| Event | Predicted (registration) | Outcome |
|---|---|---|
| Part B valid | 97% | yes (−1.7 to −1.2) |
| Part 2 valid | 97% | yes (R 99 of 100) |
| C1 supported | 85% | yes (12 of 100) |
| C2 supported | 92% | yes (gap 43) |
| Classification of M: lasts / undecided / fails to last | 5% / 70% / 25% | undecided (56 of 100) |
| **C1 and C2 both supported** | **about 80%** | **yes** |

The pilot (6 of 10 lasting over 100,000 states; 0 of 10 established over 160,000) pointed the right way. In the main run
M lasted in 56 of 100 over twice the length (pilot: 6 of 10 over 100,000 states), and 12 T runs became established, 7 of them after state 300,000,
beyond the pilot's 160,000.

### What it means (as registered, with the registered caution)

**C1:** under the bystander charge, helping became established from none in few runs (12 of 100), against 190 of 200 in
rung 17c without the charge (an earlier batch; pilot on the same seeds: 0 of 10 against 6 of 10). The charge removes the
gain to the population within Part B's bound of ±15 individuals, but also changes donors' stores and encounters.
Consistent with arising needing the gain in this model; not shown.

**C2:** under the charge, established helping lasted in fewer runs than without it, paired by start (gap 43 of 100).
Consistent with persistence depending partly on the gain in this model, with the same caution.

**If C1 and C2 are both supported** (they are), as registered: a reputation test in a PPG design that only moves energy
(rescue gifts) is not proposed on the strength of its ratio between giver and receiver; designs whose cooperation brings
in more food remain open. It says nothing about other ways of moving a benefit (for example, payment by neighbours).

**Not registered, for the record:** with no gain to the population above about 15 individuals against X (M: +0.8 to
+1.2), established helping still lasted 200,000 states in 56 of 100 runs, and helping became established from none in 12. In rung 17d a smaller ratio with a small
gain (b / c 1.5: 112 against 97 individuals) lasted in 0 of 100. One plausible reading is that in this model the ratio
between receiver and helper supports persistence to a large extent with the gain held to at most about 15 individuals, and that the gain adds to it.
This is speculative: the comparison is across experiments and changes more than one thing (the value of help, the gain,
and with the charge also stores and encounters). No level label changes: this is a
test of what the mechanism needs inside the closed ladder, in a setting with no dilemma shown, not a design that could
pass a level.

## Review after the run

**Verdict and wording (Codex, gpt-6.2-sol, medium, 2026-12-24):** both verdicts confirmed by the registered rules; the
numbers it could check against `data/analysis.json` agree. Three material wording points, fixed: the +15 bound had been
written as no gain at all, and the unregistered reading was not hedged enough (now marked speculative, with its
confounds); the evidence-page sentence went beyond this model; the site caption stated the lasting rule loosely and left
out the p < 0.01 bar. Minor: the comparison with the pilot, "became established" instead of "arose", and the discordant
pairs counted as lasting outcomes, not falls. Targeted re-review: fixed, apart from "even without the gain", replaced.
