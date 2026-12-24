# Rung 17f: results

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
