"""Set "mech" (asked for by the user 2026-12-28, after the paper check in PredPreyGrass
research_notes/why_arising_fails section 3k): measure, in the stored runs, the candidate reason why weak helping paid
under copying of the richer neighbour with standing shuffled.

Candidate (paper, section 3k): food comes as 0 or 8 units and births cost 4, so a small net cost of helping can push
a fed individual's store below 8. It then pays for 1 birth instead of 2 and keeps about 3 to 4 units instead of 0 to 1.
Copying compares the energy kept after births, so such an individual is copied more and copies others less.

Read only. No model is changed and no random number is added. Inside each worker process, three of model_swap's
functions (generation_sp, remap_sp, imitate) are replaced by Python wrappers that call the original function with the
same arguments and record arrays before and after. run_sp is plain Python and looks them up by module name at each
call, so the run is unchanged. Gates: the probe replay must give each seed's stored probe_copyx row (mean gene every
10 states, dG, grad) exactly; the E1X replay must give each seed's stored emerge_swap_copyx row (outcome fields,
attempts, copies, individual-states) exactly. A test checks that a wrapped run_sp gives run_sp's own output.

Replays: (a) probe world "17c_copyxE1.0_band0-0.2", arms T and X, 200 seeds each (probe.job); (b) emerge_swap arm E1X,
seeds 2000-2199, 160,000 states (emerge_swap.job). In (b) states are split by phase, by the mean G of the individuals at play (after any
immigration; set "copyx" classified the state before immigration, which can differ at a threshold): rare below 0.2,
rising 0.2-0.9, common from 0.9.

Per state, for the individuals alive at play (G = their help gene; at play every individual has the gene it carries):
- fed: food eaten is 8 (food is 0 or 8 in this world; checked);
- store0 = food + lam * carried energy (the store before play); births0 = floor(store0 / 4), the births it would pay
  for without help given or received;
- lost = floor(store after play / 4) below births0: net help paid took an affordable birth away (counted from the
  store alone, so births withheld because free cells ran out do not count; funded births are recorded separately);
  gained = above births0. Only a fed individual can lose one (an unfed store is below 2, so births0 is 0);
- kept = energy kept after births (Epost);
- for survivors, the copies received and whether their own genes were replaced. The copy step copies from a snapshot
  (synchronous) and only from a richer occupied neighbour, so a copy is credited to the occupied neighbours of the
  copier whose snapshot genes equal its new genes and who carry more energy than it did; with several such
  neighbours the credit is shared equally (counted as ambiguous). Copies between equal genes are invisible and
  change nothing. This is an attribution rule, an estimate of the source, not the source itself.
Slopes of these on G are pooled within states (centred sums, as probe.slope) and, in the probe, also per seed.
Decomposition of the change in mean G in a state: births channel (mean of the new state's genes before copying minus
mean G at play; mutation is off in the probe) plus copy channel (mean after copying minus before). The copy channel is
split by the copy's credited source: a fed survivor that lost a birth to net help this state ("lost_src"), another
survivor, a newborn, or unmatched; the part from ambiguous copies is also kept.
In the probe, summed over the probe states and divided by the starting variance of G, the two channels give the
probe's gradient (up to the probe's use of the last 10 states' mean; both are reported).

Statistics. Per probe seed, a channel is its sum over the probe states divided by that seed's starting variance of
G (gradient units, as the probe's grad); a slope is the seed's pooled ratio of centred sums (seeds whose denominator
is 0 are left out). Across seeds: mean and SE = sample SD / sqrt(seeds used).
Predictions (written 2026-12-28 before running, after one test seed of the X arm was looked at (lost slope 1.03, kept
5.0, births channel -13.6, copy channel +11.8, 7.5 of it from lost_src); for the probe's X arm unless stated):
  m1 births channel mean below 0 and copy channel mean above 0, each beyond 2 SE ~70%;
  m2 slope of lost on G among the fed: mean above 0 beyond 3 SE ~90%;
  m3 slope of kept energy on G among the fed: mean above 0 beyond 3 SE ~85%;
  m4 sum over X seeds of the copy channel above 0, and the lost_src part above half of it (net contributions) ~55%;
  m5 the free-space cap on births binds (budgeted births above free cells) in under 1% of states, in each probe arm
     and in E1X separately ~85%;
  m6 in E1X, phase "rare": mean per-seed slopes of lost and of kept energy among the fed above 0 beyond 3 SE, and the
     per-seed sum of the copy channel (raw, not normalised) above 0 beyond 2 SE ~60%.
Reading: if m2, m3 and m4 hold, the measurement is consistent with the candidate carrying much of the copy channel,
under the attribution rule. If m2 and m3 hold and m4 fails, the lump effect is there, but under the attribution rule
it does not carry more than half of a positive copy channel (or the channel is not positive); this does not show what
carries the rest. If m2 holds and m3 fails,
lost births do not show up as more energy kept, against the candidate's step 1. If m2 fails, the candidate is not
supported in these runs. None of this tests a level.
Gate (all must hold, else no reading): replays equal the stored rows; every probe seed records 400 states and every
E1X seed 160,000 (summed over phases; all stored E1X runs survived, so an extinction fails the gate); no food value other than 0 or 8; no unmatched
copy; the split sums to the copy channel within 1e-9 in every seed.
Output: data/measure_copy.json.
"""

from __future__ import annotations

import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import model_swap as MS
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import probe as P
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import emerge_swap as ES

DATA = Path(__file__).resolve().parent / "data"
PROBE_WORLD = "17c_copyxE1.0_band0-0.2"
KAPPA, LAM, FED = 4.0, 0.5, 8.0
SLOPES = ("lost_fed", "gained_fed", "births_fed", "kept_fed", "kept_unfed", "starved_unfed", "net_fed", "net_all",
          "recv_surv", "replaced_surv")
SPLIT = ("lost_src", "other_surv_src", "newborn_src", "unmatched")

ORIG = dict(generation_sp=MS.generation_sp, remap_sp=MS.remap_sp, imitate=MS.imitate, run_sp=MS.run_sp)
ACC = {}
PEND = {}
ON = [True]


def new_acc():
    return dict(slope={k: [0.0, 0.0] for k in SLOPES}, states=0, states_var=0, cap_bound=0, fed=0, fed_lost=0,
                fed_gained=0, alive=0, copies=0, copies_by_newborn=0, d_birth=0.0, d_copy=0.0,
                d_split={k: 0.0 for k in SPLIT}, food_bad=0, unmatched_n=0, ambiguous_n=0, d_ambiguous=0.0,
                fed_funded_below_aff=0)


def phase_acc():
    """The accumulator of the current state: one per phase if ACC has phases, else ACC itself."""
    if "phases" not in ACC:
        return ACC
    mg = PEND["mg"]
    name = next(nm for lo, hi, nm in ES.PHASES if lo <= mg < hi)
    return ACC["phases"][name]


def add_slope(a, key, x, y):
    n = len(x)
    if n < 2:
        return
    sx, sy = x.sum(), y.sum()
    den = (x * x).sum() - sx * sx / n
    if den <= 1e-15:
        return
    a["slope"][key][0] += (x * y).sum() - sx * sy / n
    a["slope"][key][1] += den


def w_run_sp(*args, **kw):
    """Probe mode: record only the probe chunks (calls with init), not the burn-in."""
    ON[0] = kw.get("init") is not None
    try:
        return ORIG["run_sp"](*args, **kw)
    finally:
        ON[0] = True


def w_generation_sp(*args):
    if not ON[0]:
        PEND.clear()
        return ORIG["generation_sp"](*args)
    Ecar, G, cost = np.asarray(args[20]).copy(), np.asarray(args[42]).copy(), args[26]
    fs_row = cost[10]
    out = ORIG["generation_sp"](*args)
    Erep, food, funded, Epost, starved = (np.asarray(v).copy() for v in (args[21], cost[4], cost[2], cost[0], cost[7]))
    store0 = food + LAM * Ecar
    PEND.clear()
    PEND.update(G=G, food=food, store0=store0, Erep=Erep, funded=funded, Epost=Epost, starved=starved,
                mg=float(G.mean()) if len(G) else 0.0, cap_bound=bool(fs_row[4] > fs_row[5]))
    return out


def w_remap_sp(*args):
    out = ORIG["remap_sp"](*args)
    if PEND:
        PEND.update(s_old=np.asarray(args[13]).copy(), s_new=np.asarray(args[14]).copy())
    return out


def w_imitate(G, Bg, E, pos, grid, W, H, p, scale, row, neutral=False):
    G0, B0 = np.array(G), np.array(Bg)
    out = ORIG["imitate"](G, Bg, E, pos, grid, W, H, p, scale, row, neutral)
    if PEND and "s_old" in PEND:
        record(G0, B0, np.asarray(G), np.asarray(Bg), np.asarray(E), np.asarray(pos), np.asarray(grid), int(W),
               int(H))
    PEND.clear()
    return out


def record(G0, B0, G1, B1, Enew, pos, grid, W, H):
    """One state's records (module docstring). Reads arrays only."""
    a = phase_acc()
    Gp, food, store0, Erep, funded, Epost, starved = (PEND[k] for k in
                                                      ("G", "food", "store0", "Erep", "funded", "Epost", "starved"))
    s_old, s_new = PEND["s_old"], PEND["s_new"]
    n_old, n_new = len(Gp), len(G0)
    a["states"] += 1
    a["cap_bound"] += int(PEND["cap_bound"])
    a["food_bad"] += int(((food != 0) & (food != FED)).sum())
    fed = food == FED
    births0 = np.floor(store0 / KAPPA + 1e-12)
    aff = np.floor(Erep / KAPPA + 1e-12)
    lost, gained = aff < births0, aff > births0
    a["fed_funded_below_aff"] += int((fed & (funded < aff)).sum())
    net = Erep - store0
    a["alive"] += n_old
    a["fed"] += int(fed.sum())
    a["fed_lost"] += int((fed & lost).sum())
    a["fed_gained"] += int((fed & gained).sum())
    # copy events: genes changed; source = matching occupied neighbour(s)
    surv_old_of_new = -np.ones(n_new, np.int64)
    surv_old_of_new[s_new] = s_old
    changed = np.flatnonzero((G1 != G0) | (B1 != B0))
    recv = np.zeros(n_new)
    nb = np.empty(8, np.int64)
    split = {k: 0.0 for k in SPLIT}
    for i in changed:
        m = MS.neighbours(pos[i], W, H, nb)
        js = [int(grid[nb[u]]) for u in range(m) if grid[nb[u]] >= 0 and Enew[grid[nb[u]]] > Enew[i]
              and G0[grid[nb[u]]] == G1[i] and B0[grid[nb[u]]] == B1[i]]
        d = (G1[i] - G0[i]) / n_new
        if surv_old_of_new[i] < 0:
            a["copies_by_newborn"] += 1
        if not js:
            split["unmatched"] += d
            a["unmatched_n"] += 1
            continue
        if len(js) > 1:
            a["ambiguous_n"] += 1
            a["d_ambiguous"] += d
        for j in js:
            recv[j] += 1.0 / len(js)
            o = surv_old_of_new[j]
            key = "newborn_src" if o < 0 else ("lost_src" if (fed[o] and lost[o]) else "other_surv_src")
            split[key] += d / len(js)
    a["copies"] += len(changed)
    a["d_birth"] += float(G0.mean() - Gp.mean())
    a["d_copy"] += float(G1.mean() - G0.mean())
    for k in SPLIT:
        a["d_split"][k] += split[k]
    if len(np.unique(Gp)) < 2:
        return
    a["states_var"] += 1
    unfed = ~fed
    add_slope(a, "lost_fed", Gp[fed], lost[fed].astype(float))
    add_slope(a, "gained_fed", Gp[fed], gained[fed].astype(float))
    add_slope(a, "births_fed", Gp[fed], funded[fed].astype(float))
    add_slope(a, "kept_fed", Gp[fed], Epost[fed])
    nst = unfed & ~starved
    add_slope(a, "kept_unfed", Gp[nst], Epost[nst])
    add_slope(a, "starved_unfed", Gp[unfed], starved[unfed].astype(float))
    add_slope(a, "net_fed", Gp[fed], net[fed])
    add_slope(a, "net_all", Gp, net)
    add_slope(a, "recv_surv", G0[s_new], recv[s_new])
    add_slope(a, "replaced_surv", G0[s_new], ((G1 != G0) | (B1 != B0))[s_new].astype(float))


def install(probe_mode=False):
    MS.generation_sp, MS.remap_sp, MS.imitate = w_generation_sp, w_remap_sp, w_imitate
    if probe_mode:
        MS.run_sp = w_run_sp


def uninstall():
    MS.generation_sp, MS.remap_sp, MS.imitate = ORIG["generation_sp"], ORIG["remap_sp"], ORIG["imitate"]
    MS.run_sp = ORIG["run_sp"]
    ON[0] = True


def job_probe(a):
    world, arm, i = a
    install(probe_mode=True)
    ACC.clear()
    ACC.update(new_acc())
    try:
        res = P.job((world, arm, i))
    finally:
        uninstall()
    res["mech"] = json.loads(json.dumps(ACC))
    return res


def job_emerge(seed):
    install()
    ACC.clear()
    ACC["phases"] = {nm: new_acc() for _, _, nm in ES.PHASES}
    try:
        res = ES.job(("E1X", seed))
    finally:
        uninstall()
    res["mech"] = json.loads(json.dumps(ACC))
    return res


def ok_acc(m, n_states):
    """Measurement invariants of one probe seed (module docstring, Gate)."""
    return (m["states"] == n_states and m["food_bad"] == 0 and m["unmatched_n"] == 0
            and abs(sum(m["d_split"].values()) - m["d_copy"]) < 1e-9)


def main(workers=28):
    t0 = time.time()
    stored_p = json.loads((DATA / "probe_copyx.json").read_text())["runs"]
    stored_e = {r["seed"]: r for r in map(json.loads, (DATA / "emerge_swap_copyx.jsonl").read_text().splitlines())
                if r["arm"] == "E1X"}
    if sorted(stored_e) != list(ES.SEEDS):
        raise RuntimeError("stored E1X rows are not seeds 2000-2199")
    jobs_p = [(PROBE_WORLD, arm, i) for arm in ("T", "X") for i in range(P.SEEDS)]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        fe = [ex.submit(job_emerge, s) for s in ES.SEEDS]
        res_p = list(ex.map(job_probe, jobs_p))
        print(f"probe done {time.time() - t0:.0f} s", flush=True)
        res_e = [f.result() for f in fe]
    keys_p = ("seed", "arm", "dG", "grad", "mean_g_every_chunk", "extinct_in")
    sp = {(r["arm"], r["seed"]): r for r in stored_p if r["world"] == PROBE_WORLD}
    mis_p = [(r["arm"], r["seed"]) for r in res_p if any(r.get(k) != sp[(r["arm"], r["seed"])].get(k) for k in keys_p)]
    keys_e = ("extinct_at", "first_rise", "established", "high_at_end", "w_max", "w_end", "attempts", "copies",
              "ind_states")
    mis_e = [r["seed"] for r in res_e if any(r.get(k) != stored_e[r["seed"]].get(k) for k in keys_e)]
    inv = [f"probe {r['arm']} {r['seed']}" for r in res_p if not ok_acc(r["mech"], P.PROBE)]
    for r in res_e:
        st = stored_e[r["seed"]]
        n_exp = ES.HORIZON if st["extinct_at"] < 0 else -1      # stored E1X runs all survived (gate)
        ph = r["mech"]["phases"]
        tot = {k: sum(p_[k] for p_ in ph.values()) for k in ("states", "food_bad", "unmatched_n")}
        bad = any(abs(sum(p_["d_split"].values()) - p_["d_copy"]) > 1e-9 for p_ in ph.values())
        if tot["states"] != n_exp or tot["food_bad"] or tot["unmatched_n"] or bad:
            inv.append(f"E1X {r['seed']}")
    gate = dict(probe_rows=len(res_p), probe_mismatches=mis_p, emerge_rows=len(res_e), emerge_mismatches=mis_e,
                invariant_failures=inv,
                passed=not mis_p and not mis_e and not inv and len(res_p) == 2 * P.SEEDS and len(res_e) == len(ES.SEEDS))
    out = DATA / "measure_copy.json"
    out.write_text(json.dumps(dict(gate=gate, wall_s=time.time() - t0, probe=res_p,
                                   emerge=[dict(seed=r["seed"], mech=r["mech"], w_max=r["w_max"]) for r in res_e])))
    print(json.dumps(gate), f"{time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 28)
