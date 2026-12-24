# Rung 17f: results

## Verdict (2026-12-24, 14:54 CET): NO-GO

**Registered decision: NO-GO.** At no GO share (f 0.8, 0.7, 0.6; gains +16, +30, +51%) did helping both become established
from none in most runs and last; every share was valid and complete. As registered, the candidate (aimed help that lowers
upkeep) is dropped and the search stays closed. Run: `./run_all.sh` under `systemd-run --user` (unit `ir-rung17f`),
09:49 to 14:54 CET, 147.4 CPU-hours (budget 400; registered estimate about 190); code at commit fa66519 (code hash
703357acff0d515e; inherited from 64c578e); raw output `~/simulation_results/ir_rung17f/`; summary `data/analysis.json`.

| Share f (gain) | Part 1 T established, of 100 | X never established, of 50 | Part 1 | Part 2 M lasted, of 100 | Part 2 | GO |
|---|---|---|---|---|---|---|
| 0.8 (+16%) | 11 | 50 | fails to arise | 73 | undecided | no |
| 0.7 (+30%) | 17 | 50 | fails to arise | 78 | undecided | no |
| 0.6 (+51%) | 31 | 50 | undecided | 75 | undecided | no |
| 0.5 (+87%, reported only) | 31 | 50 | undecided | 68 | undecided | (not counted) |
| reference f = 1 (rung 17e, gain about 0) | 12 | 100 of 100 | fails to arise | 56 | | |
| reference f = 0 (rung 17c / 17e's R, +231%) | 190 of 200 | | arises | 99 | | |

No run died out; nothing was left unpaid (unpaid share 0 in every arm). Further numbers (reported, not registered tests):

| Share f | T runs that held by rung 17c's rule | Part 2 runs fallen below 0.5 (median state of first fall) | Mean population, T / X (Part 1 window) | Mean population, M |
|---|---|---|---|---|
| 0.8 | 2 | 27 (123,600) | 94.2 / 94.1 | 105.6 |
| 0.7 | 8 | 20 (145,400) | 95.2 / 94.1 | 116.1 |
| 0.6 | 12 | 24 (132,700) | 99.9 / 94.5 | 127.4 |
| 0.5 | 9 | 32 (140,500) | 102.8 / 95.1 | 144.6 |

**Reading (the registered one):** at gains up to about +50%, helping did not both arise in most runs and last in this model.
This is consistent with reputation here needing a gain larger than the candidate plausibly gives (hand estimate +15-20%);
it is not shown, because the charge also changes the helpers' stores and who meets whom. At a gain of about +87% (share
0.5), Part 1 and Part 2 were both undecided.

**Not registered, descriptive:** arising rose with the gain from 11 (+16%) to 31 (+51% and +87%), against 12 at no gain and
190 of 200 at +231%. Lasting did not rise with the gain: 68 to 78 of 100 at every partial share, between 56 (full charge)
and 99 (no charge); the largest gain had the fewest. With about 100 runs per share, differences of this size between
shares can be chance. One plausible reading is that the charge itself (collecting energy from bystanders, which
also lowers their stores) wears established helping down, more than the size of the remaining gain does; this was not
tested, since share and gain change together.

**Prediction vs outcome:** registered forecast GO about 20% (first look: about 10%; halfway look: 0%); outcome NO-GO.
Forecast per share, T established 20 / 35 / 50 / 70 and M lasting 75 / 85 / 90 / 95 (f 0.8 / 0.7 / 0.6 / 0.5); outcome
11 / 17 / 31 / 31 and 73 / 78 / 75 / 68. The forecast was too optimistic at every share, most for lasting at large gains.

## Part B (2026-12-24, 09:49 CET): valid at every share

| Share f | 0.8 | 0.7 | 0.6 | 0.5 |
|---|---|---|---|---|
| All discriminators (mean population, 10 runs) | 112.2 | 125.7 | 145.8 | 181.2 |
| Gain over all defectors (96.7) | +16% | +30% | +51% | +87% |
| Discriminators' share at state 200 in mixed shuffled runs (upper 95% bound) | 0.05 (0.15) | 0.22 (0.41) | 0.05 (0.15) | 0.00 (0.00) |
| Unpaid share | 0 | 0 | 0 | 0 |

The gains match the calibration; the within-group disadvantage holds at every share. Source: `data/partB.json`.

## First look (registered, at about 10%: 2026-12-24 10:28 CET, 19.3 CPU-hours)

Partial results were looked at, as registered; they inform the user's decision only and change nothing registered.
At that point only Part 2 had started (about 55 of 100 runs per share, most of them at their end); Part 1 had not started.

| Share f (gain) | Part 2 runs started | at 200,000 | fallen below 0.5 so far | rough lasting share among finished |
|---|---|---|---|---|
| 0.8 (+16%) | 55 | 50 | 15 | about 70% |
| 0.7 (+30%) | 55 | 49 | 8 | about 84% |
| 0.6 (+51%) | 55 | 47 | 13 | about 72% |
| 0.5 (+87%) | 54 | 47 | 16 | about 66% |

For comparison: full charge (rung 17e) 56 of 100 lasted; no charge 99 of 100. Lasting did not rise with the gain in
this partial look (0.5, with the largest gain, had the most falls); about 50 runs per share, so differences of this size can
be chance.

**New prediction at the first look:** GO about 10% (registered: 20%). Only share 0.7 is on course for at least 80 of 100
lasting (perhaps half the time), and it would also need helping to arise from none in at least 51 of 100 runs at a gain of
+30% (registered forecast there: 35). Advice given to the user: see the session report of the same time; the user decides.
Source: `data/first_look.json`.

## Look at the halfway point (not registered: 2026-12-24 13:00 CET, about 91 CPU-hours)

Partial results were looked at again, read only, after the user chose to continue; this changes nothing registered.
Part 2 had finished (all 100 runs per share at 200,000); Part 1 was at state 300,000 of 600,000.

| Share f (gain) | Part 2 lasted (final) | Part 1 T established by 300,000 | Part 1 X established by 300,000 |
|---|---|---|---|
| 0.8 (+16%) | 73 / 100 | 6 / 100 | 0 / 50 |
| 0.7 (+30%) | 78 / 100 | 8 / 100 | 0 / 50 |
| 0.6 (+51%) | 75 / 100 | 21 / 100 | 0 / 50 |
| 0.5 (+87%) | 68 / 100 | 20 / 100 | 0 / 50 |

No GO share reached 80 of 100 lasting, and Part 2 is final, so GO can no longer be reached (new prediction: GO 0%).
The run was left to finish, because a stop now would turn the registered NO-GO into "incomplete" and inconclusive, and
the rest of Part 1 (about two hours) gives the arising counts at 600,000.
