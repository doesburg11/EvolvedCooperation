# Altruistic punishment: results

## 1. Steps 1-2 (2026-12-11)

Pre-registration: [PREREG.md](PREREG.md) (written after the user's go-ahead, revised once after a Codex review
before any registered run). Code, tests and run output: commit `87d1364`. Run on 30 cores, Python 3.11.13 /
NumPy 2.3.3 (versions in `data/*/meta.json`).

```bash
.conda/bin/python -m ecological_models.altruistic_punishment.run step1 --out ecological_models/altruistic_punishment/data/step1
.conda/bin/python -m ecological_models.altruistic_punishment.run step2 --out ecological_models/altruistic_punishment/data/step2 \
    --step1-verdict ecological_models/altruistic_punishment/data/step1/verdict.json
```

Step 1: 260 runs in 33 s (23:26-23:27 CET). Step 2: 360 runs in about 20 s (23:27-23:28 CET). Raw output:
`data/step1/`, `data/step2/` (`runs.csv` per run, `series.npz` every 10 periods, `verdict.json`).
Before the Codex review, three single-seed timing runs were made (step 1 n = 32 and 128, step 2 n = 32
common). No parameter was changed after them. The Codex re-review's one remaining point (the kill rule's
runtime projection can underestimate by up to about 2× because fast runs finish first) was not fixed:
every run took at most 8 s, so a 4-hour limit could not bind.

### Step 1: Boyd et al. (2003) replication: **REPLICATED**

Long-run cooperation (C + P frequency, periods 1,001-2,000), mean of 20 seeds:

| n | NOPUN | PUN |
| --- | --- | --- |
| 4 | 0.61 | 0.82 |
| 8 | 0.36 | 0.82 |
| 16 | 0.14 | 0.79 |
| 32 | 0.10 | 0.69 |
| 64 | 0.09 | 0.51 |
| 128 | 0.09 | 0.30 |

- **R1 met:** without punishment, cooperation at n = 4 (0.61) exceeds n = 32 (0.10) by more than 0.1, and
  stays ≤ 0.3 at n = 32, 64 and 128 (0.10, 0.09, 0.09).
- **R2 met:** with punishment, 0.69 at n = 32 (+0.59 over NOPUN) and 0.51 at n = 64 (+0.42). The n = 64
  value clears the 0.5 bar by only 0.01.
- Descriptive, FIX (punishers pay a fixed cost) at n = 32: 0.09, as low as no punishment, in line with the
  paper's Fig. 4: punishment helps only because its cost falls as defectors become rare.

The curves match the paper's qualitative claims (Fig. 1). The paper gives no table, so the numbers cannot
be compared directly; W0 = 1 is a reconstruction choice.

### Step 2: grass commons: level 2 **NOT MET**, level 1 from a foothold **NOT MET**

Neutral reference (N2, same batch, n = 32): long-run defector share D_ref = 0.334 (common start) and 0.333
(foothold), as expected from drift with three types. Bar for "keeps defectors out": D ≤ D_ref − 0.1
(about 0.234) both long-run and over the last 200 periods.

| Cell (n = 32) | Seeds keeping D out | Keeps P ≥ 0.25 | Mean D | Mean P | Mean C | Mean grass |
| --- | --- | --- | --- | --- | --- | --- |
| P2 common | 9 (jointly with P) | 20 | 0.230 | 0.432 | 0.338 | 0.40 |
| X2 common | 0 | 0 | 0.702 | 0.149 | 0.149 | 0.22 |
| P2 foothold | 11 | 20 | 0.227 | 0.439 | 0.334 | 0.40 |
| X2 foothold | 0 | 0 | 0.702 | 0.149 | 0.149 | 0.22 |
| N2 common / foothold | - | 20 / 20 | 0.334 / 0.333 | 0.333 | 0.333 | 0.50 |
| Z2 common (no group selection) | 0 | 20 | 0.287 | 0.392 | 0.321 | 0.38 |
| P2 allD start | 11 | 20 | 0.230 | 0.435 | 0.336 | 0.40 |

- **Level 2:** (a) P2 keeps defectors out *and* keeps punishment in 9/20 seeds (15 needed): **fails**.
  (c) X2 keeps defectors out in 0/20 (≤ 5 needed): holds. Verdict **NOT MET**.
- **Level 1 from a foothold:** P2 11/20 (15 needed), X2 0/20. Verdict **NOT MET**.

What the numbers show, descriptively:

- **The miss is narrow.** Every one of the 20 P2 seeds holds defectors below the neutral reference (D
  0.20-0.26 against 0.334) and keeps punishers at about 0.43 against a bar of 0.25. The registered margin
  (0.1 below neutral) is met by 12/20 seeds long-run and 11/20 over the last 200 periods, 9/20 in both.
- **Large difference from the mechanism-off control:** mean D, P2 minus X2 (common start, paired by seed):
  −0.47, bootstrap 95% interval [−0.48, −0.46]. With punishment off, defectors reach 0.70 and grass falls
  to 0.22; with it on, grass stays at 0.40.
- **The start hardly matters with punishment on:** from all-defector groups with mutation only (P2 allD),
  the population reaches the same state as from all-punisher groups (D 0.230 both). Descriptive only; the
  registered level-1 test used the foothold start.
- **Group conflict adds to punishment:** without it (Z2, coin-flip conflicts) D is 0.287, between P2 (0.230)
  and neutral (0.334).
- **Smaller groups pass, larger fail (descriptive):** at n = 8, P2 keeps defectors out in 17/20 (common)
  and 17/20 (foothold); at n = 64 in 0/20 (D 0.30). X2 0/20 at both.
- **One plausible reading of the narrow miss** (not tested): with mutation at 1% per period switching to
  either other type, even the best cells keep a defector share near 0.18-0.20 (step 1 PUN at n = 4 and 8:
  D 0.18; step 2 at n = 8: 0.20). So the bar of 0.1 below the neutral 0.334 (0.234) sat close to that floor.
  Boyd et al.'s own base model in step 1 sits at D = 0.31 at n = 32, which would also miss this bar; the
  commons version did better on this measure (0.23). The bar was set before running and stands.
- **X2 runs sharing a seed coalesce:** X2 from the common, foothold and allD starts reach identical states
  between periods 450 and 1,000 in each seed (shared random numbers and strongly contracting dynamics), so
  their long-run numbers are identical. Not a bug, but the X2 starts are not independent replicates of each
  other.

### Prediction vs outcome

| Prediction (PREREG.md) | Outcome |
| --- | --- |
| Step 1 REPLICATED ~80% | REPLICATED (n = 64 by 0.01) |
| Step 2 level 2 MET ~35% | NOT MET (9/20 vs 15; narrow) |
| Step 2 level 1 from a foothold ~20% | NOT MET (11/20 vs 15) |

### Decision

Steps 1 and 2 have run once each and the registered hard stop is reached. In this model, punishment strongly
lowers defection relative to its mechanism-off control and keeps punishers common, but the registered level-2
bar was not met. Neither a rerun with other parameters (for example a lower mutation rate, which the paper
reports raises cooperation) nor step 3 (energy-threshold births in place of imitation) is run without a new
agreement with the user.
