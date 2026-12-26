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
PSWAP = {"S0": 0.0, "S0.05": 0.05, "S0.1": 0.1, "S0.25": 0.25, "S0.5": 0.5, "S0.75": 0.75, "S1": 1.0}
REF = dict(first_rise=107, established=75, high_at_end=96, runs=200)


def kw(gens, pswap):
    k = L._kw(gens)
    k.update(pdisp=0.0, pswap=float(pswap))
    return k


def run_block(arm, seed, run, pswap, block=E.BLOCK, states=E.STATES):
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
                            return_state=True, **kw(gens, pswap))
            c0 = np.asarray(out[0])[0]
            if not (c0[0] == E.N and c0[1] == 0 and c0[2] == E.N):
                raise RuntimeError("start does not match rung 17c")
        else:
            out = MS.run_sp(R17.Q, R17.O, R17.E, R17.A, E.MU, None, V._arm(arm), E.block_seed(seed, j), E.GRID,
                            return_state=True, init=state, reseed=first, **kw(gens, pswap))
        first = False
        gs = np.asarray(out[22])
        run["mean_g"][t:t + gens] = gs[1:, 0]
        run["n"].append(float(np.asarray(out[0])[-1][2]))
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
    while run["next_block"] * E.BLOCK < HORIZON and run["extinct_at"] < 0:
        run_block("T", seed, run, pswap, states=HORIZON)
    res = dict(arm=arm_name, seed=seed, pswap=pswap, cpu_s=time.process_time() - t0,
               n_mean=float(np.mean(run["n"])), **summarise_g(run["mean_g"], run["extinct_at"]))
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
    else:
        main(w)
