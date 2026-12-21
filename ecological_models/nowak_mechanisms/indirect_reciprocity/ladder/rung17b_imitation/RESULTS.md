# Rung 17b: lifetime imitation and the spread of discrimination from rare, results (2026-12-02)

Pre-registration: `PREREGISTRATION.md` (agreed 2026-12-02 before the model change or any registered run; commit
2e781ec). Code commits 686982f, eb3ea16. Rung 17a2's setting, started from 2% discriminators (genes (1, 0)) and 98%
defectors (0, 0); arm A without imitation, arm B with imitation at P = 0.2 per individual-step (copy the genes of a
random occupied neighbour with more carried energy, with probability min(1, d / 4)), paired with A by seed; arm C
shuffled with P = 0.2. Seeds 5700-5799, 4,000 steps, 300 runs. The runner returned its verdict only after
`validate()` succeeded. CPU 38.1 hours (projected 28.9 at launch; gate 200; watcher 320); wall time about 2 hours
(another job shared the machine). Summary: `results.json`; run log and per-run records in `data/` (not committed).

## Verdict: not met

| | A: P = 0 | B: P = 0.2 | C: shuffled, P = 0.2 |
| --- | --- | --- | --- |
| Discriminator takeover (late window) | 73/100 | 71/100 | 0/100 (gate ≤ 20) |
| Extinct runs | 0 | 0 | 0 |

Pair table (A, B): both 56, neither 12, B only (n_BA) 15, A only (n_AB) 17. Exact one-sided McNemar p = 0.70
(bar p < 0.05).

## Reported, not tested

| | A | B | C |
| --- | --- | --- | --- |
| Takeover at state 1,000 | 73 | 71 | 0 |
| Median first state with mean g ≥ 0.8 (runs reaching it) | 45 (73) | 41 (71) | – (0) |
| Late window: mean g / mean b | 0.743 / 0.025 | 0.752 / 0.029 | 0.162 / 0.052 |
| Late window classes: discriminator / unconditional / defector | 0.73 / 0 / 0.27 | 0.71 / 0 / 0.29 | 0.000 / 0 / 1.000 |
| Imitation attempts / copies per individual-step | 0 / 0 | 0.200 / 0.047 | 0.200 / 0.016 |
| Population, late window mean (smallest ever) | 1,621 (180) | 1,598 (171) | 625 (179) |

**Reading (hedged).** Imitation was active (about one copy per 21 individual-steps in B) but did not raise the
takeover probability from a 2% start: the observed difference was −2 runs, with discordant pairs split 15 / 17. All runs
that met the late-window takeover criterion had also met it at the state-1,000 endpoint (median first state with mean g
≥ 0.8: 45 in A, 41 in B), and runs that did not take over were defector populations through the late window. These
results do not establish when imitation affects the outcome. Takeover in A (73/100) was higher than the four-seed screens suggested (about 50%). The shuffled arm
never took over, consistent with the spread requiring reputations linked to the actual recipient in this setting;
this control does not by itself establish that mechanism. With
32 discordant pairs power was roughly 97-100% for a 25-point improvement but only about 36-51% for a 10-point one
(pre-registered estimate); this result does not show that imitation has no effect, only that no improvement was detected.

**Forecasts (made before data).** Met: 25% (not met). Takeover in A between 30 and 70 runs: 70% (no, 73). C above
20/100: 3% (no, 0).

**Limits.** One imitation design (energy-biased copying of heritable values, P = 0.2, scale κ = 4), one start (2%),
one model. Carried energy reflects food luck, age and reproductive spending as well as strategy payoff. Not
maintenance, emergence from zero, recovery or stability.

**What follows.** Hard stop: rung 17b (imitation by energy) is closed on this model; no other P, scales, starts or
seeds. Any next rung (e.g. the port to PPG) needs a proposal and the user's agreement.

## Level-3 follow-up (2026-12-20)

Rung 17b's start (2% discriminators) without imitation, with 40 neutral markers and a single-change shuffled arm:
**arises passed** (discriminators out-grew markers in 62/100 runs, 0/100 with shuffled reputations); the test's own
dilemma measure was inconclusive (markers mostly lost by drift). Registration and results in
[`../../../../level3_arises/`](../../../../level3_arises/RESULTS.md) (code in `../level3_markers/`). The verdict above is unchanged.
