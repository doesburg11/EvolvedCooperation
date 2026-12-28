"""Does helping still arise from none in rung 17c's world when neighbours are unrelated? (diag_why_arising_fails,
set "emerge", asked for by the user 2026-12-26; PredPreyGrass research_notes/why_arising_fails section 3e.)

Rung 17c's runs (rung17c_emergence/emergence.py, run_block, copied here with one change): the model is model_swap.py
(rung 20a's model copied, team None, pdisp 0) with pswap, instead of rung 17c's model. Everything else is rung 17c's:
start all defectors, mutation on, an immigrant defector every 200 states (unconditional and half-helping in turn),
blocks of 20,000 states reseeded at absolute boundaries, arm T (standing intact), seeds 2000-2199.

Arms:
  S0  pswap 0, seeds 2000-2019 only: must reproduce rung 17c's stored T runs bit for bit (mean g of every state), so
      that rung 17c's own 200 T runs are the same-code reference;
  S1  pswap 1.0 (every newborn, after placement beside the parent, exchanges cells with a random other individual),
      seeds 2000-2199.
Horizon HORIZON = 160,000 states (8 blocks). Measures (rung 17c's definitions, w = mean of mean g over 1,000 states):
first rise (w >= 0.5), established (w >= 0.9), w >= 0.5 at the horizon, extinction.

Reference (computed from rung 17c's raw runs before this run): by 160,000, T had 107 of 200 runs with a first rise, 75
established, 96 with w >= 0.5 at 160,000; X (shuffled) 0, 0, 0.

Predictions for S1 (2026-12-26, written before running): at most 20 of 200 runs with a first rise ~60%; at most 5
established ~60%; fewer established than rung 17c's T (75 of 200) by Fisher's exact test at p < 0.001 ~80%.
A fourth check, not a prediction: S0 identical to rung 17c on all 20 seeds (if not, the run is invalid).

Output: data/emerge_swap.jsonl (one line per run), summary printed and written to data/emerge_swap.json.

Set "dose" (asked for by the user 2026-12-26, after the S0/S1 results; predictions written before running it): the
same runs with the swap applied to a share of newborns, arms S0.25, S0.5 and S0.75 (pswap 0.25, 0.5, 0.75), seeds
2000-2199 each, same horizon. Together with rung 17c's runs (pswap 0) and S1 (pswap 1) they give the count of runs
established by state 160,000 against pswap; the relatedness of neighbours at each pswap comes from probe.py set
"swapdose" (weak help, mutation off). Predictions (2026-12-26, before running):
  - established runs do not increase with pswap across 0, 0.25, 0.5, 0.75, 1 (75, S0.25, S0.5, S0.75, 0) ~75%;
  - S0.25 at least 20 established ~55%;
  - S0.5 at most 10 established ~60%;
  - the share of established runs falls below half of rung 17c's (below 38) at a relatedness (probe set "swapdose",
    arm T) between 0.2 and 0.4 ~50%.
Output: data/emerge_swap_dose.jsonl and data/emerge_swap_dose.json. Run: `emerge_swap 28 dose`.

Set "fine" (asked for by the user 2026-12-26, after the dose results: a quarter mixed had already lowered relatedness
from 0.46 to 0.14 and established runs from 75 to 1): arms S0.05 and S0.1 (pswap 0.05, 0.1), seeds 2000-2199 each,
same horizon; relatedness from probe.py set "swapfine". Predictions (2026-12-26, before running):
  - established runs do not increase with pswap across 0, 0.05, 0.1, 0.25 (75, S0.05, S0.1, 1) ~75%;
  - S0.05 has fewer established runs than rung 17c's 75 (exact McNemar paired by seed, p < 0.05) ~55%;
  - S0.1 has at most 37 established (below half of rung 17c's) ~55%;
  - the count first falls below half of rung 17c's between two shares whose relatedness both lie in 0.2-0.4 (the
    dose set's fourth prediction, same rule in analyse_dose.py) ~35%.
Output: data/emerge_swap_fine.jsonl and data/emerge_swap_fine.json. Run: `emerge_swap 28 fine`.

Set "match" (asked for by the user 2026-12-26: separate relatedness from the swap's other changes): arm M1, pswap 1.0
with model_swap's swapmatch: every newborn swaps cells with the individual most like it (same strategy block, nearest
genes), so individuals move as in S1 while the map of strategies and genes stays nearly as it was. Seeds 2000-2199,
same horizon; relatedness of neighbours from probe.py set "swapmatch". Also S1c: S1 rerun on seeds 2000-2019 with the
swap counters, which must reproduce the stored S1 rows (validity) and give S1's counters for comparison. Counters per
run (model_swap swstat): individuals moved and their mean move, and per occupied cell the change in strategy block and
the mean |change| of the gene keys G and Bg; they show how far M1 kept the trait map and how much it moved
individuals, compared with S1. Reading fixed before the run (after the Codex review of the design): M1 differs from S1
in more than relatedness (shorter moves among clustered clones, newborns alone in their strategy block do not swap),
so the reading is hedged: with 38 or more established, arising was largely kept under M1's combination of a kept
trait map and moved individuals; this weighs against the swap's other changes being enough on their own, without
excluding them (M1 does not reproduce all of S1's moves: who moves and with whom differ); with at most 10, arising
stayed uncommon even with the trait map nearly kept, and relatedness is not shown to be the main reason; 11-37: not
decided by the count. The counters are judged in analyse_match.py, pooled over runs (sums over runs, then ratios), M1
on S1C_SEEDS against S1c on the same seeds: no reading is drawn if S1c's rows differ from the stored S1 rows in any
outcome field, if S1c's pooled |G key change| per occupied cell is 0, or if M1's is at least half of S1c's. The
counters measure the trait map just before and after each swap (pre-mutation keys), not the relatedness of
neighbours over the whole run. Predictions (2026-12-26, before running):
  - M1 at least 38 established ~45%;
  - M1 more established than S1 (exact McNemar paired by seed, two-sided, p < 0.001) ~65%;
  - M1 fewer established than rung 17c's 75 (exact McNemar paired by seed, two-sided, p < 0.05) ~50%;
  - M1's mean |G key change| per cell below a fifth of S1c's ~70%.
Output: data/emerge_swap_match.jsonl and data/emerge_swap_match.json. Run: `emerge_swap 28 match`.

Set "copy" (asked for by the user 2026-12-27, reopening the closed probe for this set only; PredPreyGrass
research_notes/like_with_like_in_ppg section 4b): can copying a neighbour's genes stand in for descent? Every arm has
S1's mixing (pswap 1.0: every newborn exchanges cells with a random individual; S1 had 0 of 200 established, relatedness
about 0) and, after each state's spatial step, lifetime copying (model_swap imit_p, imit_neutral): each individual,
with probability p, picks a random occupied Moore neighbour and copies its genes (G, Bg).
  C0.25, C0.5, C1  neutral copying (whatever the neighbour's energy) at p 0.25, 0.5, 1.0, standing intact (T);
  C1X              as C1 with standing shuffled (rung 17c's X arm): copying without a working protection;
  E1               rung 17b's rule (copy only a neighbour with more carried energy, with probability min(1, d / 4))
                   at p 1.0, standing intact;
  S1v              S1 rerun on seeds 2000-2019 (no copying): must equal the stored S1 rows (validity).
Seeds 2000-2199 per copy arm, horizon 160,000 states. A timing check before registering (seed 2100, 2,000 states, not
an outcome) gave 0.95 copies per individual-state in C1 and 0.05 in E1. The paper analogy of the note (a copy counts
as a local birth) asked for about 1.1 copies per individual-state for relatedness 0.3 with births scattered.
Relatedness of neighbours and the probe's selection gradient from probe.py set "copy".
Registered reading of C1 (analyse_copy.py), fixed before the run and revised after the Codex design review (also
before the run): 38 or more established (half of rung 17c's 75): arising largely restored with copying and standing
intact; 11-37: partly restored; at most 10 with C1 above S1 by the McNemar test (p < 0.05): a small but detectable
improvement; otherwise no detectable improvement. Stated with it: whether the probe's relatedness for C1 reached 0.30
(measured in the probe, not in the emergence runs). C1X is reported on its own and against C1 (paired McNemar); it
does not veto the reading, and without a no-copy X arm in this set (rung 17c's X had 0 of 200 without the swap) it
does not show what copying alone does. Not tested here: why copying does or does not work (one untested idea: genes
spreading mostly by neutral copying dilutes selection through births). The S1v reruns run first and gate the copy
arms. A diagnostic, not a level test.
Predictions (2026-12-27, before running):
  1. probe r for C1 (arm T) at least 0.30 ~40%;
  2. probe r rises with the copying rate (C0.25 < C0.5 < C1) ~85%;
  3. C1 at least 20 established ~20%;
  4. C1 more established than S1 (exact two-sided McNemar paired by seed, p < 0.05) ~40%;
  5. C1X at most 2 established ~85%;
  6. E1 at most 5 established ~85% (its copy rate is about half the birth rate).
Output: data/emerge_swap_copy.jsonl and data/emerge_swap_copy.json. Run: `emerge_swap 28 copy`.

Set "copyx" (asked for by the user 2026-12-27, after set "copy": E1 gave 35 of 200 established against 0 without
copying, 0 to 1 predicted). Question: does copying a richer neighbour bring arising back without a working protection, and
did like come to sit next to like during the runs? Arms (pswap 1.0 and rung 17b's rule at p 1.0 as in E1):
  E1X   as E1 with standing shuffled (rung 17c's X arm), seeds 2000-2199;
  E1v   E1 rerun on seeds 2000-2199 with relatedness recorded: must equal the stored E1 rows in every outcome field
        (validity; the measurement reads the state and draws no random numbers);
  S0r   rung 17c's own runs (no swap, no copying) on seeds 2000-2019 with relatedness recorded: must equal rung 17c's
        stored T runs (identical_to_17c), as the reference for relatedness during runs with like next to like.
Relatedness during runs (all three arms): at every immigration boundary (every 200 states, just before
immigrants enter, and at the final state), the within-state regression of the mean help gene G of occupied Moore neighbours on own G
(probe.nb_stats, the probe's measure), pooled within states as in probe.slope, by phase of the population mean G at that
moment: rare (below 0.2), rising (0.2 to 0.9), common (0.9 or more); pooled over all runs of an arm, and for the rare
phase also over established runs only. States in which all genes are equal add nothing. The estimand is pooled
pre-immigration neighbour assortment while the population mean G was below 0.2 (states weighted by their gene
variation, not an equal-run average); a value below 0.30 does not rule out short-lived assortment between samples, a
value above it does not show that assortment caused establishment, and the established-only subset conditions on the
outcome. S0r is a descriptive benchmark (it differs from E1 in both swap and copying).
Registered reading of E1X (analyse_copyx.py, fixed before the run; revised after the Codex design review, before the
run), only if E1v reproduces E1: 0-5 established: "establishment was strongly reduced when standing was shuffled";
6-17: "establishment persisted at a reduced frequency under shuffled standing"; 18 or more: "at least half of E1's
count persisted under shuffled standing" (with the direction against E1 stated). E1 against E1X tests shuffling standing
given richer-neighbour copying; without a no-copy shuffled arm with the swap it does not show what copying does under
shuffled standing, and shuffling removes standing's information but need not remove every effect of the mechanism.
Stated with it: the paired McNemar test E1 against E1X, and whether E1's rare-phase relatedness reached 0.30.
Predictions (2026-12-27, before running):
  1. E1v equals the stored E1 rows on all 200 seeds and S0r equals rung 17c's stored runs on all 20 ~95%;
  2. E1X at most 5 established ~75%;
  3. E1 more established than E1X (exact two-sided McNemar paired by seed, p < 0.01) ~80% (implied by 2: with 35
     established in E1 and at most 5 in E1X, p < 0.01 whatever the overlap);
  4. E1's rare-phase relatedness during runs (all runs pooled) at least 0.30 ~30%;
  5. E1's rare-phase relatedness below S0r's (both pooled over all runs) ~75%;
  6. probe set "copyx" (weak band, everyone with a gene): E1 with standing shuffled has grad below 0 ~70% (the sign of
     the probe's estimate, not selection throughout the emergence runs).
Prediction 4 is unevaluable if E1's rare-phase estimate is undefined, prediction 5 if E1's or S0r's is; prediction 1
is unevaluable if a rerun arm is incomplete without a mismatch.
Output: data/emerge_swap_copyx.jsonl and data/emerge_swap_copyx.json. Run: `emerge_swap 28 copyx`.

Set "pre" (asked for by the user 2026-12-28, after set "mech" in measure_copy.py: with richer-neighbour copying about a
fifth of fed helpers lost a birth to the net cost of helping and kept 3-4 more units, and 62% of the copy channel was
credited to such sources; a correlation). Intervention: the energy the copy step compares (model_swap imit_sig). In
rung 17b's rule ("post", E1) a survivor shows the energy it keeps after paying kappa = 4 per funded birth, so a birth
lost to the cost of helping raises it. Arms (pswap 1.0, rung 17b's rule otherwise, standing intact, seeds 2000-2199):
  P0.25  signal "pre" (store before births: a funded birth weighs 0 instead of -4), p 0.25;
  I0.25  signal "income" (store before births minus lam times carried energy: neither births nor energy kept from
         earlier states enter), p 0.25;
  P1     signal "pre" at p 1.0 (E1's p);
  E1r    E1 rerun on seeds 2000-2019: must equal the stored E1 rows (gate; the other arms start only if it does).
The copy rate changes with the signal: a timing check before registering (seeds 2100-2102, 4,000 states, not an
outcome) gave 0.056-0.077 copies per individual-state for E1, 0.21 for "pre" and "income" at p 1.0, and 0.052-0.054
for both at p 0.25 (E1 over its whole runs in set "copy": 0.05).
[Correction after the run, 2026-12-28: E1's whole-run rate in set "copy" is 0.13, not 0.05 (as in the note's section
3i). Over whole runs P0.25 copied 0.055, P1 0.23; see analyse_pre.py output and the note's section 3m.] So P0.25 and I0.25 are matched to E1 on the copy rate
(and differ from it in p), P1 on p (and differs in the rate); a match of whole-run rates does not match the rates of
particular groups (rare helpers, newborns, parents). P1 and P0.25 are co-primary (revised after the Codex design review,
before the run: each differs from E1 in one further thing, the rate or p). "pre" removes the birth deduction for every
parent, not only for births lost to helping: a reduction would show dependence on how births are charged in the copy
signal, not that births lost to helping explain the gain; it also ranks by food, help received and carried energy, with
differences of 4 or more saturating the copy probability more often. "pre" keeps half of the energy kept in the previous
state (lam 0.5), so it removes the credit of a birth lost in the current state but not its carry-over; "income" removes
both, and also every other carried difference (energy kept for any reason), so it is not a one-variable change.
Probe set "pre" (probe.py): the copyx world rerun (gate: each world, arm and seed once, rows equal
data/probe_copyx.json) and the three signals, arms T and X, weak band. Each probe world has its own seeds (the seed
depends on the world's index), so worlds are independent samples and the SE of a difference of two worlds' mean grad is
the root sum of squares of their SEs.
Registered reading (analyse_pre.py, fixed before the run; revised after the Codex design review, before the run), only
if both gates pass; on P1 and P0.25 against the stored E1 (35 of 200), exact two-sided McNemar paired by seed:
  both at most 10 established (then p < 0.01 whatever the overlap): "establishment by richer-neighbour copying was
    strongly reduced when funded births stopped counting against the copy signal, at E1's copy probability (P1) and at a
    probability chosen to match E1's copy rate (P0.25; realised rates reported, not tested): consistent with route b
    depending, in this world, on how births are charged in the copy signal; births lost to helping are not separated
    from other births";
  either 25 or more: "route b persisted in at least one arm without births charged in the copy signal";
  otherwise both below E1 with p < 0.05: "reduced in both arms"; otherwise "mixed or not shown to be reduced".
I0.25 is reported with its count, McNemar against E1 and the same per-arm bands; it does not change the reading. Each
arm's copies per individual-state are reported next to E1's (stored rows). Not tested: whether a copy rule that compared
help given would let helping arise (no arm copies by help).
Predictions (2026-12-28, before running):
  1. both gates pass (E1r equals the stored E1 rows on all 20 seeds; the probe's copyx rows equal data/probe_copyx.json)
     ~95%;
  2. P0.25 at most 10 established ~60%;
  3. E1 more established than P0.25 (exact two-sided McNemar, p < 0.01) ~60%;
  4. I0.25 at most 10 established ~65%;
  5. P1 at most 10 established ~55%;
  6. probe, standing shuffled (X): grad below 0 for P0.25 ~55% and for I0.25 ~65% (one prediction each);
  7. probe, standing intact (T): P0.25's grad below the copyx world's T grad (rerun in the same set) by more than 3
     SE of the difference ~85%.
Output: data/emerge_swap_pre.jsonl and data/emerge_swap_pre.json. Run: `emerge_swap 28 pre`; probe: `probe 28 pre`.

Set "rate" (asked for by the user 2026-12-28, after set "pre"; PredPreyGrass note section 3n): the old rule at matched
copy rates. Set "pre" changed the copy signal and, with it, the realised copy rate (copies per individual-state over
whole runs: E1 0.127 at p 1.0; "pre" 0.233 at p 1.0 and 0.0547 at p 0.25). This set compares the two signals at each
other's realised rates, running each signal at the other's realised rate, changing only the copy probability p (no other parameter). It matches the
aggregate whole-run rate only: when copying happens (while helping is rare or later), who copies whom, and the direct
effect of a lower p are not matched, so it tests whether a difference persists at similar aggregate copy rates, not a
clean separation of signal and rate (revised after the Codex design review, before the run):
  E@p  signal "post" (E1's rule) at p chosen so that its whole-run copy rate matches P0.25's realised rate (0.0547);
  P@p  signal "pre" at p chosen so that its whole-run copy rate matches E1's realised rate (0.127).
Not done: raising E1's rate to P1's (0.233) would need p above 1 or a smaller scale in min(1, d / scale), which changes
the rule's shape; so the pair at P1's rate is not tested.
Choice of p, fixed before any run (no outcome on the test seeds is seen before both p are fixed; `main_rate` runs the
calibration and the test in one job): calibration on seeds 2200-2219 (not test seeds), full runs to state 160,000, E@ at
p 0.35 and 0.5, P@ at p 0.45 and 0.65; per signal, the rate pooled over the 20 seeds at each p; p* by the straight line
through the two points (extrapolated if needed) to the target rate, clipped to [0.05, 1.0] and rounded to 0.01. Then
E@p* and P@p* on seeds 2000-2199. The calibration's outcomes are recorded and reported, not tested; whether each p* was
interpolated, extrapolated or clipped is reported. The targets come from the stored runs on the test seeds themselves
(their outcomes are known), so the McNemar p-values are those of a follow-up diagnostic, not independent confirmation.
Match check: a test arm is "matched" if its realised whole-run rate is within 20% of its target (the relative
differences are reported); a pair whose arm is not matched gets no pair reading (reported descriptively only).
Registered reading (analyse_rate.py), exact two-sided McNemar paired by seed, against stored rows (E1:
data/emerge_swap_copy.jsonl; P0.25: data/emerge_swap_pre.jsonl):
  pair low  (rate about 0.055): E@p* against P0.25 (0 of 200);
  pair high (rate about 0.127): E1 (35 of 200) against P@p*;
  per pair (if matched): "difference persisted" if old above new with p < 0.01, "reversed" if new above old with
    p < 0.01, else "no difference shown" (not a test of equivalence);
  overall: both persisted: "at similar whole-run copy rates the old signal (energy kept after births) gave more
    establishment than the store before births, in both pairs: matching the aggregate copy rate did not remove the
    difference; consistent with the copy signal mattering beyond the aggregate rate; the timing of copying and births
    lost to helping are not separated";
  both no difference shown: "at similar whole-run copy rates no difference was shown in either pair (not a test of
    equivalence): the drop in set pre was not shown to depend on the signal beyond the aggregate copy rate";
  any other combination (including a reversal): "split" with the two pair readings named; a pair not matched: "incomplete" with the matched pair's reading.
  (Revised after the Codex design review, before the run: per-pair readings; the earlier "at most 10" bar was redundant
  against P0.25's 0, where 8 or more established already give p < 0.01. After the targeted re-review: a reversal gets its
  own pair reading; "clipped" is judged on the unrounded p.)
Secondary (reported, no reading): E@p* against E1 and P@p* against P1 and P0.25 (rate effects within one signal).
Predictions (2026-12-28, before running):
  1. E@p* matched ~75%; P@p* matched ~80%;
  2. E@p* above P0.25 with p < 0.01 ~65%;
  3. E1 above P@p* with p < 0.01 ~75%;
  4. P@p* at most 10 established ~65%;
  5. E@p* below E1 with p < 0.05 ~55%;
  6. registered reading "both persisted" ~50%.
Predictions 2 and 3 are scored as written, whether or not the pair is matched; the analysis also reports whether each
was eligible for a pair reading.
Output: data/emerge_swap_rate.jsonl, data/emerge_swap_rate.json. Run: `emerge_swap 24 rate`.
"""

from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.stats import fisher_exact

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import model_swap as MS

V, L, R17 = E.V, E.L, E.R17
HORIZON = 160_000
P_INCOME = 0.25                                   # set "pre": copy probability of the income signal (= probe.P_INCOME)
SEEDS = tuple(range(2000, 2200))
S0_SEEDS = SEEDS[:20]
RAW17C = Path.home() / "simulation_results" / "ir_rung17c"
DATA = Path(__file__).resolve().parent / "data"
PSWAP = {"S0": 0.0, "S0.05": 0.05, "S0.1": 0.1, "S0.25": 0.25, "S0.5": 0.5, "S0.75": 0.75, "S1": 1.0, "M1": 1.0, "S1c": 1.0,
         "C0.25": 1.0, "C0.5": 1.0, "C1": 1.0, "C1X": 1.0, "E1": 1.0, "S1v": 1.0,
         "E1X": 1.0, "E1v": 1.0, "S0r": 0.0, "E1r": 1.0, "P1": 1.0, "P0.25": 1.0, "I0.25": 1.0}
IMIT = {"C0.25": (0.25, True), "C0.5": (0.5, True), "C1": (1.0, True), "C1X": (1.0, True), "E1": (1.0, False), "E1X": (1.0, False),
        "E1v": (1.0, False), "E1r": (1.0, False),
        "P1": (1.0, False, "pre"), "P0.25": (0.25, False, "pre"), "I0.25": (P_INCOME, False, "income")}  # third: imit_sig
STAND = {"C1X": "X", "E1X": "X"}                             # standing arm of rung 17c (default "T")
E1R_SEEDS = SEEDS[:20]                            # set "pre": E1 rerun (gate)
PRE_ARMS = ("P0.25", "I0.25", "P1")                   # set "pre": the arms with another copy signal
CAL_SEEDS = tuple(range(2200, 2220))              # set "rate": calibration seeds (not test seeds)
CAL_P = {"E": (0.35, 0.5), "P": (0.45, 0.65)}     # set "rate": calibration copy probabilities per signal
RATE_SIG = {"E": "post", "P": "pre"}
RATE_TARGET_FROM = {"E": ("emerge_swap_pre.jsonl", "P0.25"), "P": ("emerge_swap_copy.jsonl", "E1")}
MATCH_TOL = 0.2
S1V_SEEDS = SEEDS[:20]                            # set "copy": S1 rerun (no copying) must equal the stored S1 rows
MATCHED = {"M1"}                                  # arms with model_swap's swapmatch
COUNTED = {"M1", "S1c"}                           # arms that record swap counters (S1c: S1 rerun on S1C_SEEDS)
S1C_SEEDS = SEEDS[:20]
RELATED = {"E1X", "E1v", "S0r"}                   # set "copyx": arms recording relatedness during the run
PHASES = ((0.0, 0.2, "rare"), (0.2, 0.9, "rising"), (0.9, 1.01, "common"))
REF = dict(first_rise=107, established=75, high_at_end=96, runs=200)


def rate_arm(name):
    """Set "rate": arm "E@0.43" is signal post at p 0.43, "P@0.55" signal pre at p 0.55; None for other names."""
    if "@" not in name:
        return None
    sig, p = name.split("@")
    p = float(p)
    if sig not in RATE_SIG or not 0.0 < p <= 1.0:
        raise ValueError(f"bad rate arm {name}")
    return (p, False, RATE_SIG[sig])


def pooled_rate(rows):
    return sum(r["copies"] for r in rows) / sum(r["ind_states"] for r in rows)


def choose_p(p_pair, rates, target):
    """Straight line through (p, rate) at the two calibration p, solved for the target; clipped, rounded to 0.01."""
    (p0, p1), (r0, r1) = p_pair, rates
    if r1 == r0:
        raise RuntimeError("calibration rates equal: no p")
    p = p0 + (target - r0) * (p1 - p0) / (r1 - r0)
    return round(min(1.0, max(0.05, p)), 2)


def kw(gens, pswap, swapmatch=False, imit=None):
    k = L._kw(gens)
    k.update(pdisp=0.0, pswap=float(pswap))
    if swapmatch:
        k["swapmatch"] = True
    if imit is not None:                          # set "copy": (imit_p, neutral); set "pre": (imit_p, neutral, sig)
        k.update(imit_p=float(imit[0]), imit_neutral=bool(imit[1]))
        if len(imit) > 2 and imit[2] != "post":
            k["imit_sig"] = str(imit[2])
    return k


def run_block(arm, seed, run, pswap, block=E.BLOCK, states=E.STATES, swapmatch=False, swstat=None, imit=None):
    """rung17c_emergence/emergence.py run_block, copied; only the model (MS) and its keywords (pswap) differ."""
    if run["extinct_at"] >= 0 or run["next_block"] * block >= states:
        return run
    j = run["next_block"]
    t = j * block
    end = min(t + block, states)
    rng = E.imm_rng(seed, j)
    state = run["state"]
    first = True
    while t < end:
        gens = min(E.IMM_EVERY, end - t)
        if state is None:
            if t != 0:
                raise RuntimeError("missing state")
            out = MS.run_sp(R17.Q, R17.O, R17.E, R17.A, E.MU, E.START, V._arm(arm), E.block_seed(seed, j), E.GRID,
                            return_state=True, **kw(gens, pswap, swapmatch, imit), swstat=swstat)
            c0 = np.asarray(out[0])[0]
            if not (c0[0] == E.N and c0[1] == 0 and c0[2] == E.N):
                raise RuntimeError("start does not match rung 17c")
        else:
            out = MS.run_sp(R17.Q, R17.O, R17.E, R17.A, E.MU, None, V._arm(arm), E.block_seed(seed, j), E.GRID,
                            return_state=True, init=state, reseed=first, **kw(gens, pswap, swapmatch, imit),
                            swstat=swstat)
        first = False
        gs = np.asarray(out[22])
        run["mean_g"][t:t + gens] = gs[1:, 0]
        run["n"].append(float(np.asarray(out[0])[-1][2]))
        if "copies" in run:                       # set "copy": attempts, copies, individual-states
            im = np.asarray(out[26])
            run["attempts"] += int(im[:, 0].sum())
            run["copies"] += int(im[:, 1].sum())
            run["ind_states"] += int(np.asarray(out[0])[1:, 2].sum())
        if out[10] >= 0:
            run["extinct_at"] = t + int(out[10])
            state = None
            break
        t += gens
        st = L.state_of(out)
        if "rel" in run:                          # set "copyx": relatedness of neighbours, read only
            record_rel(run["rel"], st)
        if t >= states:
            state = st
            break
        k = t // E.IMM_EVERY - 1
        if k == 0:
            st = (0, 0) + st[2:]
        kind = "D0" if k % 2 == 0 else "Dhalf"
        st, _ = V.immigrate(st, kind, rng)
        state = st
    run["state"] = state
    run["next_block"] = j + 1 if run["extinct_at"] < 0 else states // block
    return run


def record_rel(rel, st):
    """Add one state's neighbour-relatedness sums (probe.nb_stats, centred as in probe.slope) to its phase by mean G.
    Reads the state only."""
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import probe as P
    G, pos = np.asarray(st[7]), np.asarray(st[4])
    if len(G) < 2 or len(np.unique(G)) < 2:
        return
    _, nu, sx, sy, sxy, sxx = P.nb_stats(pos, G)
    if nu < 2:
        return
    mg = float(G.mean())
    ph = next(name for lo, hi, name in PHASES if lo <= mg < hi)
    r = rel[ph]
    r[0] += sxy - sx * sy / nu
    r[1] += sxx - sx * sx / nu
    r[2] += 1


def summarise_g(mean_g, extinct_at):
    if extinct_at >= 0:
        return dict(extinct_at=int(extinct_at), first_rise=None, established=None, high_at_end=False, w_max=None)
    w = V.window_means(mean_g)
    fr = np.flatnonzero(w >= 0.5)
    es = np.flatnonzero(w >= 0.9)
    off = 1000                                         # w index i is state i + 1000
    return dict(extinct_at=-1, first_rise=int(fr[0] + off) if len(fr) else None,
                established=int(es[0] + off) if len(es) else None, high_at_end=bool(w[-1] >= 0.5),
                w_max=float(w.max()), w_end=float(w[-1]))


def job(a):
    arm_name, seed = a
    pswap = 1.0 if rate_arm(arm_name) is not None else PSWAP[arm_name]
    t0 = time.process_time()
    run = dict(state=None, next_block=0, extinct_at=-1, mean_g=np.full(HORIZON, np.nan, np.float32), n=[])
    swst = np.zeros(7) if arm_name in COUNTED else None
    imit = rate_arm(arm_name) or IMIT.get(arm_name)
    if imit is not None:
        run.update(attempts=0, copies=0, ind_states=0)
    if arm_name in RELATED:
        run["rel"] = {name: [0.0, 0.0, 0] for _, _, name in PHASES}
    while run["next_block"] * E.BLOCK < HORIZON and run["extinct_at"] < 0:
        run_block(STAND.get(arm_name, "T"), seed, run, pswap, states=HORIZON, swapmatch=arm_name in MATCHED,
                  swstat=swst, imit=imit)
    res = dict(arm=arm_name, seed=seed, pswap=pswap, cpu_s=time.process_time() - t0,
               n_mean=float(np.mean(run["n"])), **summarise_g(run["mean_g"], run["extinct_at"]))
    if imit is not None:
        res.update(imit_p=imit[0], imit_neutral=imit[1], imit_sig=imit[2] if len(imit) > 2 else "post",
                   standing=STAND.get(arm_name, "T"),
                   attempts=run["attempts"], copies=run["copies"], ind_states=run["ind_states"])
    if swst is not None:
        res["swstat"] = swst.tolist()
    if "rel" in run:
        res["rel"] = run["rel"]                   # per phase: [sum of centred xy, sum of centred xx, states used]
    if arm_name in ("S0", "S0r"):
        ref = np.load(RAW17C / f"T_{seed}.npz")["mean_g"][:HORIZON]
        res["identical_to_17c"] = bool(np.array_equal(ref, run["mean_g"], equal_nan=True))
    return res


def main_dose(workers=28, arms=("S0.25", "S0.5", "S0.75"), name="dose"):
    DATA.mkdir(exist_ok=True)
    jobs = [(a, s) for a in arms for s in SEEDS]
    out = DATA / f"emerge_swap_{name}.jsonl"
    res = []
    with ProcessPoolExecutor(max_workers=workers) as ex, out.open("w") as f:
        for r in ex.map(job, jobs):
            res.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
    summ = {}
    for a in arms:
        rr = [r for r in res if r["arm"] == a]
        summ[a] = dict(runs=len(rr), extinct=sum(r["extinct_at"] >= 0 for r in rr),
                       first_rise=sum(r["first_rise"] is not None for r in rr),
                       established=sum(r["established"] is not None for r in rr),
                       high_at_end=sum(r["high_at_end"] for r in rr),
                       n_mean=float(np.mean([r["n_mean"] for r in rr])))
    summ["cpu_hours"] = sum(r["cpu_s"] for r in res) / 3600
    (DATA / f"emerge_swap_{name}.json").write_text(json.dumps(dict(horizon=HORIZON, summary=summ), indent=1))
    print(json.dumps(summ, indent=1))


def main_match(workers=28):
    """Set "match": M1 on all seeds, plus S1c (S1 rerun with counters) on S1C_SEEDS, which must match the stored S1
    rows (the counters draw no random numbers)."""
    DATA.mkdir(exist_ok=True)
    jobs = [("S1c", s) for s in S1C_SEEDS] + [("M1", s) for s in SEEDS]
    out = DATA / "emerge_swap_match.jsonl"
    res = []
    with ProcessPoolExecutor(max_workers=workers) as ex, out.open("w") as f:
        for r in ex.map(job, jobs):
            res.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
    m1 = [r for r in res if r["arm"] == "M1"]
    summ = dict(M1=dict(runs=len(m1), extinct=sum(r["extinct_at"] >= 0 for r in m1),
                        first_rise=sum(r["first_rise"] is not None for r in m1),
                        established=sum(r["established"] is not None for r in m1),
                        high_at_end=sum(r["high_at_end"] for r in m1),
                        n_mean=float(np.mean([r["n_mean"] for r in m1]))),
                cpu_hours=sum(r["cpu_s"] for r in res) / 3600)
    (DATA / "emerge_swap_match.json").write_text(json.dumps(dict(horizon=HORIZON, summary=summ), indent=1))
    print(json.dumps(summ, indent=1))


def main_copy(workers=28):
    """Set "copy": arms C0.25, C0.5, C1, C1X, E1 on all seeds, plus S1v (S1 rerun) on S1V_SEEDS, which must match the
    stored S1 rows (imit_p 0: no draws for copying)."""
    DATA.mkdir(exist_ok=True)
    arms = ("C1", "C1X", "E1", "C0.5", "C0.25")
    out = DATA / "emerge_swap_copy.jsonl"
    stored = {r["seed"]: r for r in (json.loads(x) for x in (DATA / "emerge_swap.jsonl").read_text().splitlines())
              if r["arm"] == "S1"}
    fields = ("extinct_at", "first_rise", "established", "high_at_end", "w_max", "w_end", "n_mean")
    res = []
    with ProcessPoolExecutor(max_workers=workers) as ex, out.open("w") as f:
        for r in ex.map(job, [("S1v", s) for s in S1V_SEEDS]):          # gate: S1v must equal the stored S1 rows
            res.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
        if not all(all(r[k] == stored[r["seed"]][k] for k in fields) for r in res):
            raise RuntimeError("S1v differs from the stored S1 rows: run invalid, copy arms not started")
        for r in ex.map(job, [(a, s) for a in arms for s in SEEDS]):
            res.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
    summ = {}
    for a in arms:
        rr = [r for r in res if r["arm"] == a]
        summ[a] = dict(runs=len(rr), extinct=sum(r["extinct_at"] >= 0 for r in rr),
                       first_rise=sum(r["first_rise"] is not None for r in rr),
                       established=sum(r["established"] is not None for r in rr),
                       high_at_end=sum(r["high_at_end"] for r in rr),
                       n_mean=float(np.mean([r["n_mean"] for r in rr])),
                       copies_per_ind_state=sum(r["copies"] for r in rr) / max(1, sum(r["ind_states"] for r in rr)))
    summ["cpu_hours"] = sum(r["cpu_s"] for r in res) / 3600
    (DATA / "emerge_swap_copy.json").write_text(json.dumps(dict(horizon=HORIZON, summary=summ), indent=1))
    print(json.dumps(summ, indent=1))


def main_copyx(workers=28):
    """Set "copyx": E1v (gate: must equal the stored E1 rows) and S0r (must equal rung 17c's stored runs) first, then
    E1X on all seeds."""
    DATA.mkdir(exist_ok=True)
    out = DATA / "emerge_swap_copyx.jsonl"
    e1_rows = [r for r in (json.loads(x) for x in (DATA / "emerge_swap_copy.jsonl").read_text().splitlines())
               if r["arm"] == "E1"]
    if sorted(r["seed"] for r in e1_rows) != list(SEEDS) or sum(r["established"] is not None for r in e1_rows) != 35:
        raise RuntimeError("stored E1 rows are not seeds 2000-2199 once with 35 established: not started")
    stored = {r["seed"]: r for r in e1_rows}
    fields = ("extinct_at", "first_rise", "established", "high_at_end", "w_max", "w_end", "n_mean", "copies",
              "attempts", "ind_states")
    res = []
    with ProcessPoolExecutor(max_workers=workers) as ex, out.open("w") as f:
        for r in ex.map(job, [("S0r", s) for s in S0_SEEDS] + [("E1v", s) for s in SEEDS]):
            res.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
        bad = [r["seed"] for r in res if (r["arm"] == "E1v" and any(r[k] != stored[r["seed"]][k] for k in fields))
               or (r["arm"] == "S0r" and not r["identical_to_17c"])]
        if bad:
            raise RuntimeError(f"E1v or S0r differ from the stored runs (seeds {bad[:5]}): run invalid, E1X not started")
        for r in ex.map(job, [("E1X", s) for s in SEEDS]):
            res.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
    summ = {}
    for a in ("S0r", "E1v", "E1X"):
        rr = [r for r in res if r["arm"] == a]
        summ[a] = dict(runs=len(rr), extinct=sum(r["extinct_at"] >= 0 for r in rr),
                       first_rise=sum(r["first_rise"] is not None for r in rr),
                       established=sum(r["established"] is not None for r in rr),
                       high_at_end=sum(r["high_at_end"] for r in rr),
                       n_mean=float(np.mean([r["n_mean"] for r in rr])))
    summ["cpu_hours"] = sum(r["cpu_s"] for r in res) / 3600
    (DATA / "emerge_swap_copyx.json").write_text(json.dumps(dict(horizon=HORIZON, summary=summ), indent=1))
    print(json.dumps(summ, indent=1))


def main_pre(workers=28):
    """Set "pre": E1r (E1 rerun on seeds 2000-2019; gate: must equal the stored E1 rows) first, then the PRE_ARMS on
    all seeds."""
    DATA.mkdir(exist_ok=True)
    out = DATA / "emerge_swap_pre.jsonl"
    e1_rows = [r for r in (json.loads(x) for x in (DATA / "emerge_swap_copy.jsonl").read_text().splitlines())
               if r["arm"] == "E1"]
    if sorted(r["seed"] for r in e1_rows) != list(SEEDS) or sum(r["established"] is not None for r in e1_rows) != 35:
        raise RuntimeError("stored E1 rows are not seeds 2000-2199 once with 35 established: not started")
    stored = {r["seed"]: r for r in e1_rows}
    fields = ("extinct_at", "first_rise", "established", "high_at_end", "w_max", "w_end", "n_mean", "copies",
              "attempts", "ind_states")
    res = []
    with ProcessPoolExecutor(max_workers=workers) as ex, out.open("w") as f:
        for r in ex.map(job, [("E1r", s) for s in E1R_SEEDS]):
            res.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
        bad = [r["seed"] for r in res if any(r[k] != stored[r["seed"]][k] for k in fields)]
        if bad:
            raise RuntimeError(f"E1r differs from the stored E1 rows (seeds {bad[:5]}): run invalid, P1 not started")
        for r in ex.map(job, [(a, s) for a in PRE_ARMS for s in SEEDS]):
            res.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
    summ = {}
    for a in ("E1r",) + PRE_ARMS:
        rr = [r for r in res if r["arm"] == a]
        summ[a] = dict(runs=len(rr), extinct=sum(r["extinct_at"] >= 0 for r in rr),
                       first_rise=sum(r["first_rise"] is not None for r in rr),
                       established=sum(r["established"] is not None for r in rr),
                       high_at_end=sum(r["high_at_end"] for r in rr),
                       n_mean=float(np.mean([r["n_mean"] for r in rr])),
                       copies_per_ind_state=sum(r["copies"] for r in rr) / max(1, sum(r["ind_states"] for r in rr)))
    summ["cpu_hours"] = sum(r["cpu_s"] for r in res) / 3600
    (DATA / "emerge_swap_pre.json").write_text(json.dumps(dict(horizon=HORIZON, summary=summ), indent=1))
    print(json.dumps(summ, indent=1))


def main_rate(workers=28):
    """Set "rate": calibration on CAL_SEEDS, p* per signal by choose_p, then E@p* and P@p* on SEEDS."""
    DATA.mkdir(exist_ok=True)
    targets = {}
    for sig, (fname, arm) in RATE_TARGET_FROM.items():
        rows = [r for r in (json.loads(x) for x in (DATA / fname).read_text().splitlines()) if r["arm"] == arm]
        if sorted(r["seed"] for r in rows) != list(SEEDS):
            raise RuntimeError(f"stored {arm} rows are not seeds 2000-2199 once: not started")
        targets[sig] = pooled_rate(rows)
    out = DATA / "emerge_swap_rate.jsonl"
    res = []
    with ProcessPoolExecutor(max_workers=workers) as ex, out.open("w") as f:
        cal = [(f"{sig}@{p}", s) for sig in ("E", "P") for p in CAL_P[sig] for s in CAL_SEEDS]
        for r in ex.map(job, cal):
            r["phase"] = "calibration"
            res.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
        chosen = {}
        for sig in ("E", "P"):
            rates = tuple(pooled_rate([r for r in res if r["arm"] == f"{sig}@{p}"]) for p in CAL_P[sig])
            chosen[sig] = dict(p=choose_p(CAL_P[sig], rates, targets[sig]), cal_rates=rates, target=targets[sig])
        f.write(json.dumps(dict(arm="chosen", phase="chosen", chosen=chosen)) + "\n")
        f.flush()
        for r in ex.map(job, [(f"{sig}@{chosen[sig]['p']}", s) for sig in ("E", "P") for s in SEEDS]):
            r["phase"] = "test"
            res.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
    summ = dict(chosen=chosen, arms={})
    for ph, a in sorted({(r["phase"], r["arm"]) for r in res}):       # by phase too: p* may equal a calibration p
        rr = [r for r in res if r["arm"] == a and r["phase"] == ph]
        summ["arms"][f"{ph}/{a}"] = dict(runs=len(rr), extinct=sum(r["extinct_at"] >= 0 for r in rr),
                               first_rise=sum(r["first_rise"] is not None for r in rr),
                               established=sum(r["established"] is not None for r in rr),
                               copies_per_ind_state=pooled_rate(rr), n_mean=float(np.mean([r["n_mean"] for r in rr])))
    summ["cpu_hours"] = sum(r["cpu_s"] for r in res) / 3600
    (DATA / "emerge_swap_rate.json").write_text(json.dumps(dict(horizon=HORIZON, summary=summ), indent=1))
    print(json.dumps(summ, indent=1))


def main(workers=28):
    DATA.mkdir(exist_ok=True)
    jobs = [("S0", s) for s in S0_SEEDS] + [("S1", s) for s in SEEDS]
    out = DATA / "emerge_swap.jsonl"
    res = []
    with ProcessPoolExecutor(max_workers=workers) as ex, out.open("w") as f:
        for r in ex.map(job, jobs):
            res.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
    s0 = [r for r in res if r["arm"] == "S0"]
    s1 = [r for r in res if r["arm"] == "S1"]
    est = sum(r["established"] is not None for r in s1)
    summ = dict(
        s0_identical=f"{sum(r['identical_to_17c'] for r in s0)} of {len(s0)}",
        s1_runs=len(s1), s1_extinct=sum(r["extinct_at"] >= 0 for r in s1),
        s1_first_rise=sum(r["first_rise"] is not None for r in s1), s1_established=est,
        s1_high_at_end=sum(r["high_at_end"] for r in s1),
        s1_w_max_median=float(np.median([r["w_max"] for r in s1 if r["w_max"] is not None])),
        s1_n_mean=float(np.mean([r["n_mean"] for r in s1])),
        s0_n_mean=float(np.mean([r["n_mean"] for r in s0])),
        reference_17c_T=REF,
        fisher_established_p=float(fisher_exact([[est, len(s1) - est],
                                                 [REF["established"], REF["runs"] - REF["established"]]])[1]),
        cpu_hours=sum(r["cpu_s"] for r in res) / 3600)
    (DATA / "emerge_swap.json").write_text(json.dumps(dict(horizon=HORIZON, summary=summ), indent=1))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 28
    if len(sys.argv) > 2 and sys.argv[2] == "dose":
        main_dose(w)
    elif len(sys.argv) > 2 and sys.argv[2] == "fine":
        main_dose(w, arms=("S0.05", "S0.1"), name="fine")
    elif len(sys.argv) > 2 and sys.argv[2] == "match":
        main_match(w)
    elif len(sys.argv) > 2 and sys.argv[2] == "copy":
        main_copy(w)
    elif len(sys.argv) > 2 and sys.argv[2] == "copyx":
        main_copyx(w)
    elif len(sys.argv) > 2 and sys.argv[2] == "pre":
        main_pre(w)
    elif len(sys.argv) > 2 and sys.argv[2] == "rate":
        main_rate(w)
    else:
        main(w)
