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
SEEDS = tuple(range(2000, 2200))
S0_SEEDS = SEEDS[:20]
RAW17C = Path.home() / "simulation_results" / "ir_rung17c"
DATA = Path(__file__).resolve().parent / "data"
PSWAP = {"S0": 0.0, "S0.05": 0.05, "S0.1": 0.1, "S0.25": 0.25, "S0.5": 0.5, "S0.75": 0.75, "S1": 1.0, "M1": 1.0, "S1c": 1.0,
         "C0.25": 1.0, "C0.5": 1.0, "C1": 1.0, "C1X": 1.0, "E1": 1.0, "S1v": 1.0}
IMIT = {"C0.25": (0.25, True), "C0.5": (0.5, True), "C1": (1.0, True), "C1X": (1.0, True), "E1": (1.0, False)}
STAND = {"C1X": "X"}                              # standing arm of rung 17c (default "T")
S1V_SEEDS = SEEDS[:20]                            # set "copy": S1 rerun (no copying) must equal the stored S1 rows
MATCHED = {"M1"}                                  # arms with model_swap's swapmatch
COUNTED = {"M1", "S1c"}                           # arms that record swap counters (S1c: S1 rerun on S1C_SEEDS)
S1C_SEEDS = SEEDS[:20]
REF = dict(first_rise=107, established=75, high_at_end=96, runs=200)


def kw(gens, pswap, swapmatch=False, imit=None):
    k = L._kw(gens)
    k.update(pdisp=0.0, pswap=float(pswap))
    if swapmatch:
        k["swapmatch"] = True
    if imit is not None:                          # set "copy": (imit_p, neutral)
        k.update(imit_p=float(imit[0]), imit_neutral=bool(imit[1]))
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
    pswap = PSWAP[arm_name]
    t0 = time.process_time()
    run = dict(state=None, next_block=0, extinct_at=-1, mean_g=np.full(HORIZON, np.nan, np.float32), n=[])
    swst = np.zeros(7) if arm_name in COUNTED else None
    imit = IMIT.get(arm_name)
    if imit is not None:
        run.update(attempts=0, copies=0, ind_states=0)
    while run["next_block"] * E.BLOCK < HORIZON and run["extinct_at"] < 0:
        run_block(STAND.get(arm_name, "T"), seed, run, pswap, states=HORIZON, swapmatch=arm_name in MATCHED,
                  swstat=swst, imit=imit)
    res = dict(arm=arm_name, seed=seed, pswap=pswap, cpu_s=time.process_time() - t0,
               n_mean=float(np.mean(run["n"])), **summarise_g(run["mean_g"], run["extinct_at"]))
    if imit is not None:
        res.update(imit_p=imit[0], imit_neutral=imit[1], standing=STAND.get(arm_name, "T"),
                   attempts=run["attempts"], copies=run["copies"], ind_states=run["ind_states"])
    if swst is not None:
        res["swstat"] = swst.tolist()
    if arm_name == "S0":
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
    else:
        main(w)
