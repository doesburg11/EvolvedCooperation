"""Step 4 (registered in PREREG_STEP4.md): is there a world where restraint is costly to the individual and still kept?

Stage A (map): over patch width, gap, metabolic cost (forager density) and offspring placement, measure the lifetime
payoff of switching to over-grazing and whether restraint is kept under recurrent mutation. A fixed rule picks at
most three candidate settings. Stage B (confirmation, fresh seeds): the lifetime dilemma test and the step-2 tests
(single-mutant introductions, maintenance, wide-patch control) in each candidate.

    python -m ecological_models.restrained_grazing.costly map --out ecological_models/restrained_grazing/data/step4/map
    python -m ecological_models.restrained_grazing.costly confirm --map <map dir> --out <new dir>
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
import time
from multiprocessing import Pool, TimeoutError as PoolTimeout
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np  # noqa: E402
from numba import njit  # noqa: E402

from ecological_models.restrained_grazing.analysis.within_patch import patch_of  # noqa: E402
from ecological_models.restrained_grazing.model import (  # noqa: E402
    RESTRAINED,
    UNRESTRAINED,
    Params,
    _choose_target,
    _nearest_free,
    _random_free,
    _seed,
    burn_in,
    lineage_trial,
    simulate_step2,
)
from ecological_models.restrained_grazing.run import (  # noqa: E402
    STARTS,
    burnin_counts,
    keeps_down,
    perm_greater,
    takeover,
    trial_summary,
)

# ---- registered settings (PREREG_STEP4.md) ----
WIDTHS = (4, 5, 6, 7, 8)
GAPS = (4, 6, 8, 10)
METABOLIC = (2.0, 1.0)
CONTROL_W = 10
MU = 0.01
M_STEPS = 100_000
BURN = 20_000
L_HORIZON = 50_000  # runs stop earlier, once the tracked foragers are dead
N_BOOT = 10_000
A_BURNINS, A_TRIALS, A_MAINT = 20, 20, 10
B_BURNINS, B_TRIALS, B_MAINT = 40, 50, 20  # lifetime and maintenance
B_T_BURNINS, B_T_TRIALS, B_T_HORIZON = 60, 100, 400_000  # introductions
MAX_CANDIDATES = 3
KILL_HOURS = 8.0

# a setting is (w, g, metabolic, random placement)
SETTINGS = [(w, g, m, rand) for rand in (False, True) for m in METABOLIC for g in GAPS for w in WIDTHS]
CONTROLS = [(CONTROL_W, g, m, rand) for rand in (False, True) for m in METABOLIC for g in GAPS]
ALL = SETTINGS + CONTROLS
RATES = (0.5, 0.99)


@njit(cache=True)
def _run_track(L, has_plant, S0, pos0, E0, typ0, r, K, rates, metabolic, fertility, birth_energy,
         random_placement, steps, seed):
    # analysis copy of model._run (mu = 0, RNG use identical) with ids and parents; stops once every initial
    # forager and every direct offspring of one is dead
    _seed(seed)
    ncell = L * L
    S = S0.copy()
    plant_cells = np.empty(ncell, dtype=np.int64)
    P = 0
    for c in range(ncell):
        if has_plant[c]:
            plant_cells[P] = c
            P += 1
    plant_cells = plant_cells[:P]

    occ = -np.ones(ncell, dtype=np.int64)
    cap = ncell
    pos = np.empty(cap, dtype=np.int64)
    E = np.empty(cap)
    typ = np.empty(cap, dtype=np.int64)
    dead = np.zeros(cap, dtype=np.bool_)
    ident = np.empty(cap, dtype=np.int64)
    maxid = 200_000
    id_births = np.zeros(maxid, dtype=np.int64)
    parent = -np.ones(maxid, dtype=np.int64)
    n0 = pos0.shape[0]
    id_death = -np.ones(maxid, dtype=np.int64)
    next_id = 0
    n = pos0.shape[0]
    for i in range(n):
        ident[i] = next_id
        next_id += 1
        pos[i] = pos0[i]
        E[i] = E0[i]
        typ[i] = typ0[i]
        occ[pos0[i]] = i

    counts = np.zeros((steps, 2), dtype=np.int64)
    births = np.zeros(steps, dtype=np.int64)
    deaths = np.zeros(steps, dtype=np.int64)
    cand = np.empty(9, dtype=np.int64)

    for t in range(steps):
        n_start = n  # R2: newborns of this step are not activated until the next one
        order = np.random.permutation(P + n_start)
        for k in range(order.shape[0]):
            a = order[k]
            if a < P:
                c = plant_cells[a]
                s = S[c]
                S[c] = s + r * s * (K - s) / K
                continue
            i = a - P
            rate = rates[typ[i]]
            # 1. move (R3)
            target = _choose_target(i, pos[i], occ, S, has_plant, L, rate, metabolic, cand)
            if target != pos[i]:
                occ[pos[i]] = -1
                occ[target] = i
                pos[i] = target
            # 2. eat
            c = pos[i]
            if has_plant[c]:
                take = rate * S[c]
                S[c] -= take
                E[i] += take
            # 3. pay
            E[i] -= metabolic
            # 4. birth (R4)
            if E[i] > fertility:
                if random_placement:
                    cc = _random_free(occ, L)
                else:
                    cc = _nearest_free(c // L, c % L, occ, L)
                if cc >= 0:
                    E[i] -= birth_energy
                    pos[n] = cc
                    E[n] = birth_energy
                    typ[n] = typ[i]
                    pid = ident[i]
                    id_births[pid] += 1
                    if next_id >= maxid:
                        raise ValueError("id store full")
                    ident[n] = next_id
                    parent[next_id] = pid
                    next_id += 1
                    dead[n] = False
                    occ[cc] = n
                    n += 1
                    births[t] += 1
            # 5. death, removed at the end of the step (R5)
            if E[i] <= 0.0:
                dead[i] = True
        # remove the dead and compact
        m = 0
        for i in range(n):
            if dead[i]:
                occ[pos[i]] = -1
                deaths[t] += 1
                id_death[ident[i]] = t
                continue
            if m != i:
                pos[m] = pos[i]
                E[m] = E[i]
                typ[m] = typ[i]
                ident[m] = ident[i]
                occ[pos[m]] = m
            dead[m] = False
            m += 1
        n = m
        for i in range(n):
            counts[t, typ[i]] += 1
        tracked = False
        for i in range(n):
            if ident[i] < n0 or parent[ident[i]] < n0:
                tracked = True
                break
        if not tracked:
            return counts[:t + 1], id_births[:next_id], id_death[:next_id], parent[:next_id]
    return counts, id_births[:next_id], id_death[:next_id], parent[:next_id]


def params(setting, rates=RATES, **kw) -> Params:
    w, g, m, rand = setting
    return Params(w=w, g=g, metabolic=m, random_placement=rand, rate_restrained=rates[0], rate_unrestrained=rates[1],
                  **kw)


def name(setting) -> str:
    w, g, m, rand = setting
    return f"w{w}_g{g}_m{m:g}_{'rand' if rand else 'near'}"


def a_seed(setting, kind: int, b: int) -> int:
    """Stage A: kind 0 lifetime among restrainers, 1 among over-grazers, 2 maintenance common, 3 rare."""
    return 3_750_000_000 + 1_000_000 * ALL.index(tuple(setting)) + 200_000 * kind + 1_000 * b


def b_seed(cand: int, arm: int, b: int) -> int:
    return 3_900_000_000 + 20_000_000 * cand + 1_000_000 * arm + 1_000 * b


def track(prm: Params, state, typ, seed: int, horizon: int = L_HORIZON):
    L, hp, S, pos, E, _ = state
    rates = np.array([prm.rate_restrained, prm.rate_unrestrained])
    return _run_track(L, hp, S.copy(), pos.copy(), E.copy(), typ.copy(), prm.r, prm.K, rates, prm.metabolic,
                      prm.fertility, prm.birth_energy, prm.random_placement, horizon, seed)


def lifetime(prm: Params, resident: int, seed: int, n_trials: int) -> dict:
    """One burn-in and its switch trials, each against the same state and seed without the switch."""
    state = burn_in(prm, seed, resident, BURN)
    if state is None:
        return {"alive": False, "n": 0, "trials": []}
    L, _, _, pos, _, typ = state
    n0 = len(pos)
    patch = np.array([patch_of(int(c), L, prm.w, prm.g) for c in pos])
    out = []
    for k in range(n_trials):
        ts = seed + 1 + k
        j = int(np.random.default_rng(ts).integers(n0))
        typ2 = typ.copy()
        typ2[j] = 1 - typ2[j]
        mates = np.flatnonzero((patch == patch[j]) & (np.arange(n0) != j)) if patch[j] >= 0 else np.array([], int)
        rec = {"mates": int(len(mates))}
        for tag, ty in (("sw", typ2), ("cf", typ)):
            _, nb, death, parent = track(prm, state, ty, ts)
            kids = np.flatnonzero(parent == j)
            rec[f"{tag}_births"] = int(nb[j])
            bred = np.bincount(parent[(parent >= 0) & (nb > 0)], minlength=n0)  # offspring that gave birth
            rec[f"{tag}_breeders"] = int(bred[j])
            rec[f"{tag}_cens"] = bool(death[j] < 0)
            rec[f"{tag}_kids_cens"] = int((death[kids] < 0).sum())
            rec[f"{tag}_mates"] = float(nb[mates].mean()) if len(mates) else None
            rec[f"{tag}_mates_breeders"] = float(bred[mates].mean()) if len(mates) else None
            rec[f"{tag}_mates_cens"] = int((death[mates] < 0).sum())
        out.append(rec)
    return {"alive": True, "n": n0, "trials": out}


def boot(units: list[list[float]], alpha: float = 0.05) -> list[float] | None:
    """Mean over trials and a 1 - alpha interval resampling burn-ins."""
    us = [np.asarray(u, float) for u in units if len(u)]
    if len(us) < 2:
        return None
    sums, lens = np.array([u.sum() for u in us]), np.array([len(u) for u in us])
    idx = np.random.default_rng(0).integers(len(us), size=(N_BOOT, len(us)))
    b = sums[idx].sum(1) / lens[idx].sum(1)
    lo, hi = np.percentile(b, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return [float(sums.sum() / lens.sum()), float(lo), float(hi)]


def life_summary(rows: list[dict], alpha: float = 0.05) -> dict:
    live = [r for r in rows if r["alive"]]
    tr = [t for r in live for t in r["trials"]]
    nm = sum(t["mates"] for t in tr)

    def ci(f, need_mates=False):
        return boot([[f(t) for t in r["trials"] if t["mates"] or not need_mates] for r in live], alpha)

    return {
        "burnins": len(rows), "alive": len(live), "trials": len(tr), "trials_with_mates": sum(t["mates"] > 0 for t in tr),
        "N": float(np.mean([r["n"] for r in live])) if live else 0.0,
        "mates_mean": nm / len(tr) if tr else None,
        "self": ci(lambda t: t["sw_births"] - t["cf_births"]),
        "self_breeders": ci(lambda t: t["sw_breeders"] - t["cf_breeders"]),
        "relative_breeders": ci(lambda t: t["sw_breeders"] - t["sw_mates_breeders"], True),
        "harm_breeders": ci(lambda t: t["sw_mates_breeders"] - t["cf_mates_breeders"], True),
        "relative": ci(lambda t: t["sw_births"] - t["sw_mates"], True),
        "harm": ci(lambda t: t["sw_mates"] - t["cf_mates"], True),
        "cens": sum(t["sw_cens"] + t["cf_cens"] for t in tr),
        "mates_cens": sum(t["sw_mates_cens"] + t["cf_mates_cens"] for t in tr),
        "kids_cens": sum(t["sw_kids_cens"] + t["cf_kids_cens"] for t in tr),
    }


def above(ci) -> bool:
    return ci is not None and ci[1] > 0


def below(ci) -> bool:
    return ci is not None and ci[2] < 0


def is_dilemma(ld: dict, suffix: str = "") -> bool:
    """Among restrainers: over-grazing pays the switcher, puts it ahead of its patch-mates, and costs them."""
    return above(ld["self" + suffix]) and above(ld["relative" + suffix]) and below(ld["harm" + suffix])


def cens_ok(s: dict) -> bool:
    """Every focal forager and patch-mate was followed to its death."""
    return s["trials"] > 0 and s["cens"] == 0 and s["mates_cens"] == 0


def counts_against(rows: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    """As burnin_counts, but unresolved trials count as fixed: for the arm a claim says is lower."""
    live = [r for r in rows if r["burnin_alive"]]
    return (np.array([sum(t["outcome"] in ("fixed", "unresolved") for t in r["trials"]) for r in live], dtype=float),
            np.array([len(r["trials"]) for r in live], dtype=float))


# ---- stage A ----

def map_tasks() -> list[tuple]:
    t = [("life", s, res, b) for s in SETTINGS for res in (RESTRAINED, UNRESTRAINED) for b in range(A_BURNINS)]
    t += [("maint", s, st, b) for s in SETTINGS for st in STARTS for b in range(A_MAINT)]
    return t + [("maint", s, "common", b) for s in CONTROLS for b in range(A_MAINT)]


def _maint(prm: Params, seed: int, start: str) -> dict:
    r = simulate_step2(prm, seed, STARTS[start])
    r.pop("series")
    return r


def map_one(task) -> dict:
    kind, s, x, b = task
    if kind == "life":
        r = lifetime(params(s), x, a_seed(s, x, b), A_TRIALS)
    else:
        r = _maint(params(s, mu=MU, steps=M_STEPS), a_seed(s, 2 + list(STARTS).index(x), b), x)
    return {"kind": kind, "setting": list(s), "x": x, "b": b, "r": r}


def judge_map(results: list[dict]) -> dict:
    by: dict = {}
    for r in results:
        by.setdefault((r["kind"], tuple(r["setting"]), r["x"]), []).append((r["b"], r["r"]))
    by = {k: [r for _, r in sorted(v, key=lambda q: q[0])] for k, v in by.items()}
    table = {}
    for s in SETTINGS:
        ctrl = (CONTROL_W,) + s[1:]
        ld = life_summary(by[("life", s, RESTRAINED)])
        lr = life_summary(by[("life", s, UNRESTRAINED)])
        common, rare = by[("maint", s, "common")], by[("maint", s, "rare")]
        row = {"setting": list(s), "L_D": ld, "L_R": lr, "dilemma": is_dilemma(ld) and cens_ok(ld),
               "keeps_common": sum(map(keeps_down, common)), "keeps_rare": sum(map(keeps_down, rare)),
               "takeover_common": sum(map(takeover, common)), "extinct_common": sum(r["extinct"] for r in common),
               "d_long_common": float(np.nanmean([r["d_long"] for r in common]))
               if any(not r["extinct"] for r in common) else None,
               "control_takeover": sum(map(takeover, by[("maint", ctrl, "common")]))}
        row["candidate"] = bool(row["dilemma"] and ld["alive"] >= 18 and lr["alive"] >= 18
                                and row["keeps_common"] >= 8 and row["control_takeover"] >= 8)
        table[name(s)] = row
    cands = [v for v in table.values() if v["candidate"]]
    cands.sort(key=lambda v: (-v["keeps_common"], -v["L_D"]["self"][0], SETTINGS.index(tuple(v["setting"]))))
    return {"table": table, "n_dilemma": sum(v["dilemma"] for v in table.values()),
            "n_candidates": len(cands), "candidates": [v["setting"] for v in cands[:MAX_CANDIDATES]]}


# ---- stage B ----
# arm: (kind, resident, rates, control world?)
B_LIFE = {"L_D": (RESTRAINED, RATES, False), "L_N": (RESTRAINED, (0.5, 0.5), False),
          "L_R": (UNRESTRAINED, RATES, False)}
B_TRIAL = {"D_P": (RESTRAINED, RATES, False), "D_N": (RESTRAINED, (0.5, 0.5), False),
           "D_W": (RESTRAINED, RATES, True), "D_NW": (RESTRAINED, (0.5, 0.5), True),
           "R_P": (UNRESTRAINED, RATES, False), "R_N": (UNRESTRAINED, (0.99, 0.99), False)}
B_KEEP = {"M_common": ("common", False), "M_rare": ("rare", False), "M_W": ("common", True)}
B_ARMS = list(B_LIFE) + list(B_TRIAL) + list(B_KEEP)


def confirm_tasks(cands: list) -> list[tuple]:
    out = []
    for c, s in enumerate(cands):
        out += [(c, tuple(s), a, b) for a in B_LIFE for b in range(B_BURNINS)]
        out += [(c, tuple(s), a, b) for a in B_TRIAL for b in range(B_T_BURNINS)]
        out += [(c, tuple(s), a, b) for a in B_KEEP for b in range(B_MAINT)]
    return out


def confirm_one(task) -> dict:
    c, s, arm, b = task
    seed = b_seed(c, B_ARMS.index(arm), b)
    ctrl = (CONTROL_W,) + tuple(s[1:])
    if arm in B_LIFE:
        res, rates, _ = B_LIFE[arm]
        r = lifetime(params(s, rates), res, seed, B_TRIALS)
    elif arm in B_TRIAL:
        res, rates, wide = B_TRIAL[arm]
        prm = params(ctrl if wide else s, rates)
        state = burn_in(prm, seed, res, BURN)
        r = {"burnin_alive": state is not None, "trials": []}
        if state is not None:
            r["resident_n"] = int(len(state[3]))
            r["trials"] = [lineage_trial(prm, state, seed + 1 + k, B_T_HORIZON) for k in range(B_T_TRIALS)]
    else:
        start, wide = B_KEEP[arm]
        r = _maint(params(ctrl if wide else s, mu=MU, steps=M_STEPS), seed, start)
    return {"cand": c, "arm": arm, "b": b, "r": r}


def judge_confirm(cands: list, results: list[dict]) -> dict:
    """Per candidate; tests at 0.01 / k and intervals at 1 - 0.05 / k, k = number of candidates."""
    k = len(cands)
    out = {}
    for c, s in enumerate(cands):
        rows = {a: [r["r"] for r in sorted((r for r in results if r["cand"] == c and r["arm"] == a),
                                           key=lambda r: r["b"])] for a in B_ARMS}
        life = {a: life_summary(rows[a], 0.05 / k) for a in B_LIFE}
        tr = {a: trial_summary(rows[a]) for a in B_TRIAL}
        cnt = {a: burnin_counts(rows[a]) for a in B_TRIAL}
        cnt_hi = {a: counts_against(rows[a]) for a in B_TRIAL}

        def gt(a, b):
            return perm_greater(cnt[a], cnt_hi[b])  # unresolved trials count against the claim

        def v1(a):
            return tr[a]["burnins_alive"] >= 45 and tr[a]["unresolved"] <= 0.05 * tr[a]["trials"]

        def v2(a):
            n = tr[a]["resident_N"]
            return bool(n > 0 and 0.25 / n <= tr[a]["rho"] <= 4 / n)

        p = {"I2": gt("D_N", "D_P"), "C": gt("D_W", "D_NW"), "I1a": gt("R_P", "R_N"), "I1b": gt("R_P", "D_P")}
        bar = 0.01 / k
        ext = {a: sum(t["outcome"] == "extinct" for r in rows[a] for t in r["trials"]) for a in B_TRIAL}
        ext_ok = {a: ext[a] <= 0.05 * max(1, tr[a]["trials"]) for a in B_TRIAL}
        keep = {"M2": sum(map(keeps_down, rows["M_common"])), "M1": sum(map(keeps_down, rows["M_rare"])),
                "C": sum(map(takeover, rows["M_W"])), "W_extinct": sum(r["extinct"] for r in rows["M_W"])}
        ln = life["L_N"]["relative"]
        valid = {
            "V1": {a: bool(v1(a)) for a in B_TRIAL}, "V2": {a: v2(a) for a in ("D_N", "D_NW", "R_N")},
            "V3_control_extinct_le_5": keep["W_extinct"] <= 5,
            "V4_neutral_relative_spans_0": bool(ln is not None and ln[1] <= 0 <= ln[2]),
            "V5_life": {a: bool(life[a]["alive"] >= 30 and cens_ok(life[a])) for a in B_LIFE},
            "V6_extinct_trials_le_5pct": ext_ok,
            "V7_neutral_self_0": all(t["sw_births"] == t["cf_births"] for r in rows["L_N"] for t in r["trials"]),
        }
        C = p["C"] < bar and keep["C"] >= 15
        ok_c = v1("D_W") and v1("D_NW") and v2("D_NW") and ext_ok["D_W"] and ext_ok["D_NW"] \
            and valid["V3_control_extinct_le_5"]
        ok_life = valid["V4_neutral_relative_spans_0"] and valid["V7_neutral_self_0"] and valid["V5_life"]["L_N"] \
            and valid["V5_life"]["L_D"]
        ok2 = ok_c and v1("D_P") and v1("D_N") and v2("D_N") and ext_ok["D_P"] and ext_ok["D_N"]
        ok1 = ok_c and all(v1(a) and ext_ok[a] for a in ("R_P", "R_N", "D_P")) and v2("R_N")
        dil = is_dilemma(life["L_D"])
        rare_cost = below(life["L_R"]["self"])
        viable_u = life["L_R"]["alive"] >= 36
        l2 = p["I2"] < bar and keep["M2"] >= 15 and C
        inv_n = [1 / r["resident_n"] for r in rows["R_P"] if r["burnin_alive"]]
        inv_n = float(np.mean(inv_n)) if inv_n else float("inf")
        l1 = p["I1a"] < bar and bool(tr["R_P"]["rho"] > inv_n) and p["I1b"] < bar and keep["M1"] >= 15 and C
        out[name(tuple(s))] = {
            "setting": list(s), "bar": bar, "life": life, "trials": tr, "extinct_trials": ext, "p": p, "mean_1_over_N": inv_n, "keep": keep,
            "validity": valid, "dilemma": "INVALID" if not ok_life else ("YES" if dil else "NO"),
            "dilemma_also_in_breeding_offspring": bool(is_dilemma(life["L_D"], "_breeders")),
            "over_grazers_viable_alone": bool(viable_u),
            "level2": "INVALID" if not ok2 else ("MET" if l2 else "NOT MET"),
            "level1": "INVALID" if not ok1 else ("MET" if l1 else "NOT MET"),
            "rare_restrainer_pays_a_cost": bool(rare_cost),
            "level2_with_dilemma": bool(ok_life and ok2 and dil and viable_u and l2),
            "level1_with_dilemma": bool(ok_life and ok2 and ok1 and valid["V5_life"]["L_R"] and dil and viable_u and l2
                                        and rare_cost and l1),
        }
    return {"candidates": out, "level2_with_dilemma": any(v["level2_with_dilemma"] for v in out.values()),
            "level1_with_dilemma": any(v["level1_with_dilemma"] for v in out.values())}


def run_tasks(fn, tasks: list, out: Path, workers: int) -> list[dict]:
    """Run every task; a task error stops the batch; past KILL_HOURS the batch is stopped and not judged."""
    out.mkdir(parents=True, exist_ok=False)
    (out / "meta.json").write_text(json.dumps({"started": time.strftime("%Y-%m-%d %H:%M:%S"), "tasks": len(tasks),
                                               "workers": workers, "python": sys.version}, indent=1))
    todo = list(tasks)
    random.Random(4).shuffle(todo)
    t0, results = time.time(), []
    with Pool(workers) as pool, open(out / "results.jsonl", "w") as fh:
        it = pool.imap_unordered(fn, todo, chunksize=1)
        for i in range(1, len(todo) + 1):
            try:
                r = it.next(timeout=max(0.01, KILL_HOURS * 3600 - (time.time() - t0)))
            except PoolTimeout:
                pool.terminate()
                (out / "KILLED.txt").write_text(f"time budget of {KILL_HOURS} h reached at {i - 1} tasks\n")
                sys.exit(2)
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            results.append(r)
            if i % 100 == 0:
                print(f"{i}/{len(todo)} tasks, {(time.time() - t0) / 60:.1f} min", flush=True)
    return results


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["map", "confirm"])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--map", type=Path)
    ap.add_argument("--workers", type=int, default=30)
    a = ap.parse_args()
    if a.stage == "map":
        v = judge_map(run_tasks(map_one, map_tasks(), a.out, a.workers))
    else:
        cands = json.loads((a.map / "verdict.json").read_text())["candidates"]
        if not cands:
            print("no candidates: stage B is not run")
            return
        v = judge_confirm(cands, run_tasks(confirm_one, confirm_tasks(cands), a.out, a.workers))
    (a.out / "verdict.json").write_text(json.dumps(v, indent=1))
    print("done", a.stage, flush=True)


if __name__ == "__main__":
    main()
