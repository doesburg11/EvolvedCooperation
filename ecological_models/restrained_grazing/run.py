"""Run step 1 of PREREG.md (Pepper & Smuts 2000 replication) and write the registered verdict.

    python -m ecological_models.restrained_grazing.run step1 --out ecological_models/restrained_grazing/data/step1
    python -m ecological_models.restrained_grazing.run smoke
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import platform
import random
import sys
import time
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np  # noqa: E402

from ecological_models.restrained_grazing.model import (  # noqa: E402
    RESTRAINED,
    UNRESTRAINED,
    Params,
    burn_in,
    lineage_trial,
    simulate,
    simulate_step2,
)

WORKERS = 30
KILL_AFTER = 100
KILL_HOURS = 6.0

# Source tables (PREREG.md): rows w = 1..10, columns g = 1..10; 1 fixed, 0 lost, None both extinct.
_X = None
TABLE2 = [
    [0] + [_X] * 9,
    [0, 0, 0] + [_X] * 7,
    [0, 0, 1, 1, 1, 1, 1, 1, 1, 1],
    [0, 0, 0, 1, 1, 1, 1, 1, 1, 1],
    [0, 0, 0, 0, 0, 1, 1, 1, 1, 1],
    [0, 0, 0, 0, 0, 0, 0, 1, 1, 1],
] + [[0] * 10 for _ in range(4)]
TABLE3 = [row[:] for row in TABLE2]
TABLE3[4] = [0] * 9 + [1]  # w = 5: the 0.1 cell at g = 9 counts as lost
TABLE3[5] = [0] * 10
DIFF_CELLS = [(5, g) for g in (6, 7, 8, 9)] + [(6, g) for g in (8, 9, 10)]

ARMS = {"T2": 1, "T3": 2, "U_mixed": 3, "U_R": 4, "U_D": 5, "V2_R": 6, "V2_D": 7, "V3_R": 8, "V3_D": 9}


def cell_index(w: int, g: int) -> int:
    return (w - 1) * 10 + (g - 1)


def seed_of(arm: str, cell: int, s: int) -> int:
    return 100_000 * ARMS[arm] + 1_000 * cell + s


def tasks() -> list[tuple[str, int, int, int, Params]]:
    out = []
    for w in range(1, 11):
        for g in range(1, 11):
            base = Params(w=w, g=g)
            for s in range(10):
                out.append(("T2", w, g, s, base))
                out.append(("T3", w, g, s, replace(base, random_placement=True)))
            for s in range(5):
                for place, arm in ((False, "V2"), (True, "V3")):
                    out.append((f"{arm}_R", w, g, s, replace(base, random_placement=place, n_unrestrained=0,
                                                            n_restrained=40)))
                    out.append((f"{arm}_D", w, g, s, replace(base, random_placement=place, n_restrained=0,
                                                            n_unrestrained=40)))
    uni = Params(w=1, g=0)
    for s in range(20):
        out.append(("U_mixed", 1, 0, s, uni))
        out.append(("U_R", 1, 0, s, replace(uni, n_unrestrained=0, n_restrained=40)))
        out.append(("U_D", 1, 0, s, replace(uni, n_restrained=0, n_unrestrained=40)))
    return out


def _one(task):
    arm, w, g, s, prm = task
    ci = 0 if arm.startswith("U") else cell_index(w, g)
    t0 = time.time()
    res = simulate(prm, seed_of(arm, ci, s))
    res.update(arm=arm, w=w, g=g, seed=s, secs=time.time() - t0)
    return res


def seed_class(r: dict) -> str:
    """R8."""
    if r["extinct"]:
        return "extinct"
    if not r["R_alive_end"] and r["U_alive_end"]:
        return "low"
    f = r["final_freq"]
    if f >= 0.95:
        return "high"
    if f <= 0.05:
        return "low"
    return "intermediate"


def cell_class(classes: list[str]) -> str:
    """R9, over all seeds of the cell."""
    if classes.count("high") >= 6:
        return "fixed"
    if classes.count("low") >= 6:
        return "lost"
    if classes.count("extinct") >= 5:
        return "extinct"
    return "mixed"


def judge(results: list[dict]) -> dict:
    by = {}
    for r in results:
        by.setdefault((r["arm"], r["w"], r["g"]), []).append(r)
    cells = {}
    for arm in ("T2", "T3"):
        for w in range(1, 11):
            for g in range(1, 11):
                rs = by[(arm, w, g)]
                cl = [seed_class(r) for r in rs]
                cells[(arm, w, g)] = {
                    "class": cell_class(cl),
                    "high": cl.count("high"),
                    "low": cl.count("low"),
                    "extinct": cl.count("extinct"),
                    "true_fixation": sum(1 for r in rs if not r["extinct"] and not r["U_alive_end"]),
                    "median_freq": float(np.nanmedian([r["final_freq"] for r in rs])) if any(
                        not r["extinct"] for r in rs) else None,
                }

    def agree(arm, table, want):
        src = [(w, g) for w in range(1, 11) for g in range(1, 11) if table[w - 1][g - 1] == want]
        cls = "fixed" if want == 1 else "lost"
        return sum(cells[(arm, w, g)]["class"] == cls for w, g in src), len(src)

    u = [seed_class(r) for r in by[("U_mixed", 1, 0)]]
    non_ext = [c for c in u if c != "extinct"]
    c1_low = u.count("low")
    c1 = (len(non_ext) > 0 and c1_low >= 0.9 * len(non_ext) and c1_low >= 15)
    ur = by[("U_R", 1, 0)]
    ud = by[("U_D", 1, 0)]
    c2_n = sum(not r["extinct"] for r in ur)
    c3 = agree("T2", TABLE2, 1)
    c4 = agree("T2", TABLE2, 0)
    c5 = agree("T3", TABLE3, 1)
    c6 = agree("T3", TABLE3, 0)
    hi2 = sum(cells[("T2", w, g)]["high"] for w, g in DIFF_CELLS)
    hi3 = sum(cells[("T3", w, g)]["high"] for w, g in DIFF_CELLS)
    crit = {
        "C1": {"met": bool(c1), "low": c1_low, "non_extinct": len(non_ext), "classes": u},
        "C2": {"met": c2_n >= 18, "pure_R_survived": c2_n, "of": len(ur)},
        "C3": {"met": c3[0] >= 16, "fixed": c3[0], "of": c3[1]},
        "C4": {"met": c4[0] >= 49, "lost": c4[0], "of": c4[1]},
        "C5": {"met": c5[0] >= 11, "fixed": c5[0], "of": c5[1]},
        "C6": {"met": c6[0] >= 55, "lost": c6[0], "of": c6[1]},
        "C7": {"met": hi3 < hi2, "high_T2": hi2, "high_T3": hi3},
    }
    verdict = "REPLICATED" if all(c["met"] for c in crit.values()) else "NOT REPLICATED"

    # reported, not judged
    viab = {}
    for w in range(1, 11):
        for g in range(1, 11):
            for v in ("V2", "V3"):
                viab[f"{v}_w{w}_g{g}"] = {
                    "R_survived": sum(not r["extinct"] for r in by[(f"{v}_R", w, g)]),
                    "D_survived": sum(not r["extinct"] for r in by[(f"{v}_D", w, g)]),
                }
    flags = []
    for arm, v in (("T2", "V2"), ("T3", "V3")):
        for w in range(1, 11):
            for g in range(1, 11):
                if cells[(arm, w, g)]["class"] == "fixed" and viab[f"{v}_w{w}_g{g}"]["D_survived"] <= 2:
                    flags.append(f"{arm} w{w} g{g}: pure-D extinction >= 3/5")
    ext_agree = {arm: sum((table[w - 1][g - 1] is None) == (cells[(arm, w, g)]["class"] == "extinct")
                          for w in range(1, 11) for g in range(1, 11))
                 for arm, table in (("T2", TABLE2), ("T3", TABLE3))}
    secs = {}
    for r in results:
        if "secs" in r:
            secs.setdefault(r["arm"], []).append(r["secs"])
    reported = {
        "runtime_per_arm_s": {k: {"mean": float(np.mean(v)), "total": float(np.sum(v))} for k, v in secs.items()},
        "fixed_cells": {arm: sum(c["class"] == "fixed" for k, c in cells.items() if k[0] == arm) for arm in ("T2", "T3")},
        "extinct_cell_agreement_of_100": ext_agree,
        "uniform_pure_D_survived": sum(not r["extinct"] for r in ud),
        "pure_D_flags": flags,
        "viability": viab,
    }
    return {"verdict": verdict, "criteria": crit, "reported": reported,
            "cells": {f"{a}_w{w}_g{g}": c for (a, w, g), c in cells.items()}}


def table_text(cells: dict, arm: str, key: str) -> str:
    lines = [f"{arm} {key}: rows w=1..10, cols g=1..10"]
    for w in range(1, 11):
        row = []
        for g in range(1, 11):
            c = cells[f"{arm}_w{w}_g{g}"]
            v = c[key]
            row.append({"fixed": "1", "lost": "0", "extinct": "*", "mixed": "m"}[v] if key == "class" else str(v))
        lines.append(f"w{w:<2} " + " ".join(f"{x:>2}" for x in row))
    return "\n".join(lines)


def run_all(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=False)
    todo = tasks()
    random.Random(12345).shuffle(todo)
    meta = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "n_tasks": len(todo), "python": sys.version,
            "platform": platform.platform(), "workers": WORKERS}
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    results = []
    t0 = time.time()
    with Pool(WORKERS) as pool, open(out / "partial.jsonl", "w") as fh:
        for i, r in enumerate(pool.imap_unordered(_one, todo, chunksize=1), 1):
            series = r.pop("series")
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            r["series"] = series
            results.append(r)
            if i == KILL_AFTER:
                proj = (time.time() - t0) / i * len(todo) / 3600
                print(f"{i} runs, projected {proj:.2f} h", flush=True)
                if proj > KILL_HOURS:
                    pool.terminate()
                    (out / "KILLED.txt").write_text(f"projected {proj:.2f} h > {KILL_HOURS} h\n")
                    sys.exit(2)
            if i % 500 == 0:
                print(f"{i}/{len(todo)} runs, {(time.time() - t0) / 60:.1f} min", flush=True)
    keys = ["arm", "w", "g", "seed", "L", "plants", "extinct", "final_freq", "nR_end", "nU_end", "R_alive_end",
            "U_alive_end", "mean_pop_window", "births", "deaths", "secs"]
    results.sort(key=lambda r: (r["arm"], r["w"], r["g"], r["seed"]))
    with open(out / "runs.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(results)
    keep = [r for r in results if r["arm"] in ("T2", "T3", "U_mixed")]
    np.savez_compressed(out / "series.npz",
                        **{f"{r['arm']}_w{r['w']}_g{r['g']}_s{r['seed']}": r["series"].astype(np.uint16) for r in keep})
    v = judge(results)
    v["minutes"] = (time.time() - t0) / 60
    (out / "verdict.json").write_text(json.dumps(v, indent=1))
    txt = "\n\n".join([table_text(v["cells"], a, k) for a in ("T2", "T3") for k in ("class", "high")])
    (out / "tables.txt").write_text(txt + "\n")
    (out / "partial.jsonl").unlink()
    print(json.dumps({"verdict": v["verdict"], "criteria": {k: {kk: vv for kk, vv in c.items() if kk != "classes"}
                                                            for k, c in v["criteria"].items()}}, indent=1))
    print(txt)


# ---------------------------------------------------------------------------------------------
# Step 2 (PREREG_STEP2.md)

S2_STEPS = 100_000
S2_MU = 0.01
S2_SEEDS = 20
BURNIN_STEPS = 20_000
N_BURNIN = 40
N_TRIALS = 50
HORIZON = 200_000
STARTS = {"common": (36, 4), "rare": (4, 36)}
PRIMARY = (4, 5)
WIDE = (8, 5)
DESCRIPTIVE_CELLS = [(3, 3), (3, 4), (4, 4)]

# trial arms: (world cell, resident type, rates (R, U), random placement)
TRIAL_ARMS = {}
for _pl, _rand in (("near", False), ("rand", True)):
    TRIAL_ARMS[f"D_P_{_pl}"] = (PRIMARY, RESTRAINED, (0.5, 0.99), _rand)
    TRIAL_ARMS[f"D_N_{_pl}"] = (PRIMARY, RESTRAINED, (0.5, 0.5), _rand)
    TRIAL_ARMS[f"D_W_{_pl}"] = (WIDE, RESTRAINED, (0.5, 0.99), _rand)
    TRIAL_ARMS[f"D_NW_{_pl}"] = (WIDE, RESTRAINED, (0.5, 0.5), _rand)
    TRIAL_ARMS[f"R_P_{_pl}"] = (PRIMARY, UNRESTRAINED, (0.5, 0.99), _rand)
    TRIAL_ARMS[f"R_N_{_pl}"] = (PRIMARY, UNRESTRAINED, (0.99, 0.99), _rand)
TRIAL_INDEX = {k: i + 1 for i, k in enumerate(TRIAL_ARMS)}

# maintenance arms: (cell, rates (R, U), random placement, mu); registered first, descriptive after
MAINT_ARMS = {
    "M_P_near": (PRIMARY, (0.5, 0.99), False, S2_MU),
    "M_P_rand": (PRIMARY, (0.5, 0.99), True, S2_MU),
    "M_W_near": (WIDE, (0.5, 0.99), False, S2_MU),
    "M_W_rand": (WIDE, (0.5, 0.99), True, S2_MU),
    "M_N_near": (PRIMARY, (0.5, 0.5), False, S2_MU),
    "M_N_rand": (PRIMARY, (0.5, 0.5), True, S2_MU),
    "M_U": ((1, 0), (0.5, 0.99), False, S2_MU),
    "M_P_near_mu05": (PRIMARY, (0.5, 0.99), False, 0.05),
    "M_P_rand_mu05": (PRIMARY, (0.5, 0.99), True, 0.05),
}
for _w, _g in DESCRIPTIVE_CELLS:
    MAINT_ARMS[f"M_P_near_w{_w}g{_g}"] = ((_w, _g), (0.5, 0.99), False, S2_MU)
    MAINT_ARMS[f"M_P_rand_w{_w}g{_g}"] = ((_w, _g), (0.5, 0.99), True, S2_MU)
MAINT_INDEX = {k: i + 1 for i, k in enumerate(MAINT_ARMS)}


def trial_params(arm: str) -> Params:
    (w, g), _, (rr, ru), rand = TRIAL_ARMS[arm]
    return Params(w=w, g=g, rate_restrained=rr, rate_unrestrained=ru, random_placement=rand)


def maint_params(arm: str) -> Params:
    (w, g), (rr, ru), rand, mu = MAINT_ARMS[arm]
    return Params(w=w, g=g, rate_restrained=rr, rate_unrestrained=ru, random_placement=rand, mu=mu, steps=S2_STEPS)


def burnin_seed(arm: str, b: int) -> int:
    return 10_000_000 * TRIAL_INDEX[arm] + 1_000 * b


def maint_seed(arm: str, start: str, s: int) -> int:
    return 500_000_000 + 1_000_000 * MAINT_INDEX[arm] + 1_000 * list(STARTS).index(start) + s


def s2_tasks() -> list[tuple]:
    out = [("trial", arm, b) for arm in TRIAL_ARMS for b in range(N_BURNIN)]
    out += [("maint", arm, start, s) for arm in MAINT_ARMS for start in STARTS for s in range(S2_SEEDS)]
    return out


def _one2(task):
    t0 = time.time()
    if task[0] == "trial":
        _, arm, b = task
        prm = trial_params(arm)
        bs = burnin_seed(arm, b)
        state = burn_in(prm, bs, TRIAL_ARMS[arm][1], BURNIN_STEPS)
        if state is None:
            return {"kind": "trial", "arm": arm, "burnin": b, "burnin_alive": False, "trials": [],
                    "secs": time.time() - t0}
        trials = [lineage_trial(prm, state, bs + 1 + k, HORIZON) for k in range(N_TRIALS)]
        return {"kind": "trial", "arm": arm, "burnin": b, "burnin_alive": True, "resident_n": int(len(state[3])),
                "trials": trials, "secs": time.time() - t0}
    _, arm, start, s = task
    r = simulate_step2(maint_params(arm), maint_seed(arm, start, s), STARTS[start])
    r.update(kind="maint", arm=arm, start=start, seed=s, secs=time.time() - t0)
    return r


def keeps_down(r: dict) -> bool:
    """Part B: alive, long-run mean population >= 40, last-step population >= 20, D share <= 0.25 in both windows."""
    if r["extinct"]:
        return False
    return (r["pop_long"] >= 40 and r["R_end"] + r["U_end"] >= 20 and r["d_long"] <= 0.25 and r["d_end"] <= 0.25)


def takeover(r: dict) -> bool:
    return (not r["extinct"]) and r["d_long"] >= 0.75 and r["d_end"] >= 0.75


def burnin_counts(rows: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    """Per surviving burn-in: fixed trials and trials."""
    alive = [r for r in rows if r["burnin_alive"]]
    fixed = np.array([sum(t["outcome"] == "fixed" for t in r["trials"]) for r in alive], dtype=float)
    n = np.array([len(r["trials"]) for r in alive], dtype=float)
    return fixed, n


def perm_greater(a: tuple[np.ndarray, np.ndarray], b: tuple[np.ndarray, np.ndarray], n_perm: int = 10_000) -> float:
    """One-sided permutation p for pooled rho_a > rho_b, permuting burn-ins (the unit) between the two arms."""
    fa, na = a
    fb, nb = b
    if na.sum() == 0 or nb.sum() == 0:
        return float("nan")
    obs = fa.sum() / na.sum() - fb.sum() / nb.sum()
    f = np.concatenate([fa, fb])
    n = np.concatenate([na, nb])
    k = len(fa)
    rng = np.random.default_rng(0)
    hits = 0
    for _ in range(n_perm):
        idx = rng.permutation(len(f))
        ia, ib = idx[:k], idx[k:]
        d = f[ia].sum() / n[ia].sum() - f[ib].sum() / n[ib].sum()
        hits += d >= obs - 1e-12
    return (hits + 1) / (n_perm + 1)


def trial_summary(rows: list[dict]) -> dict:
    alive = [r for r in rows if r["burnin_alive"]]
    trials = [t for r in alive for t in r["trials"]]
    oc = {k: sum(t["outcome"] == k for t in trials) for k in ("fixed", "lost", "unresolved", "extinct")}
    n = len(trials)
    res_n = float(np.mean([r["resident_n"] for r in alive])) if alive else float("nan")
    lost_t = [t["steps"] for t in trials if t["outcome"] == "lost"]
    fix_t = [t["steps"] for t in trials if t["outcome"] == "fixed"]
    return {"burnins_alive": len(alive), "trials": n, **oc, "rho": oc["fixed"] / n if n else float("nan"),
            "resident_N": res_n, "reached_half": sum(t["reached_half"] for t in trials),
            "mean_steps_to_loss": float(np.mean(lost_t)) if lost_t else None,
            "mean_steps_to_fix": float(np.mean(fix_t)) if fix_t else None}


def judge2(results: list[dict]) -> dict:
    tr = {arm: trial_summary([r for r in results if r["kind"] == "trial" and r["arm"] == arm]) for arm in TRIAL_ARMS}
    mt = {}
    for r in results:
        if r["kind"] == "maint":
            mt.setdefault((r["arm"], r["start"]), []).append(r)

    def v1(arm):
        t = tr[arm]
        return t["burnins_alive"] >= 30 and t["trials"] > 0 and t["unresolved"] <= 0.05 * t["trials"]

    def v2(arm):
        t = tr[arm]
        n = t["resident_N"]
        return bool(n > 0 and 0.25 / n <= t["rho"] <= 4 / n)

    cnt = {arm: burnin_counts([r for r in results if r["kind"] == "trial" and r["arm"] == arm]) for arm in TRIAL_ARMS}

    def p_greater(a, b):
        return perm_greater(cnt[a], cnt[b])

    w_ext = {pl: sum(r["extinct"] for r in mt[(f"M_W_{pl}", "common")]) for pl in ("near", "rand")}
    verdicts = {}
    for pl in ("near", "rand"):
        DP, DN, DW, DNW, RP, RN = (f"D_P_{pl}", f"D_N_{pl}", f"D_W_{pl}", f"D_NW_{pl}", f"R_P_{pl}", f"R_N_{pl}")
        p_I2 = p_greater(DN, DP)
        p_CW = p_greater(DW, DNW)
        p_I1a = p_greater(RP, RN)
        p_I1b = p_greater(RP, DP)
        m2 = sum(keeps_down(r) for r in mt[(f"M_P_{pl}", "common")])
        cw = sum(takeover(r) for r in mt[(f"M_W_{pl}", "common")])
        m1 = sum(keeps_down(r) for r in mt[(f"M_P_{pl}", "rare")])
        above_1n = bool(tr[RP]["resident_N"] > 0 and tr[RP]["rho"] > 1 / tr[RP]["resident_N"])
        C = p_CW < 0.01 and cw >= 15
        valid2 = all(v1(a) for a in (DP, DN, DW, DNW)) and v2(DN) and v2(DNW) and w_ext[pl] <= 5
        valid1 = all(v1(a) for a in (RP, RN, DP, DW, DNW)) and v2(RN) and v2(DNW) and w_ext[pl] <= 5
        l2 = p_I2 < 0.01 and m2 >= 15 and C
        l1 = p_I1a < 0.01 and above_1n and p_I1b < 0.01 and m1 >= 15 and C
        verdicts[pl] = {
            "level2": "INVALID" if not valid2 else ("MET" if l2 else "NOT MET"),
            "level1": "INVALID" if not valid1 else ("MET" if l1 else "NOT MET"),
            "I2_p": p_I2, "M2_keeps_down": m2, "C_p": p_CW, "C_takeover": cw,
            "I1a_p": p_I1a, "I1a_above_1_over_N": above_1n, "I1b_p": p_I1b, "M1_keeps_down_rare": m1,
            "rho": {a: tr[a]["rho"] for a in (DP, DN, DW, DNW, RP, RN)},
        }
    validity = {"V1": {a: v1(a) for a in TRIAL_ARMS}, "V2": {a: v2(a) for a in TRIAL_ARMS if "_N" in a},
                "V3_W_extinct_common": w_ext}
    maint = {}
    for (arm, start), rs in sorted(mt.items()):
        live = [r for r in rs if not r["extinct"]]
        maint[f"{arm}_{start}"] = {
            "keeps_down": sum(keeps_down(r) for r in rs), "takeover": sum(takeover(r) for r in rs),
            "extinct": len(rs) - len(live),
            "d_long_mean": float(np.mean([r["d_long"] for r in live])) if live else None,
            "d_end_mean": float(np.mean([r["d_end"] for r in live])) if live else None,
            "pop_long_mean": float(np.mean([r["pop_long"] for r in live])) if live else None,
            "births_per_step": float(np.mean([r["births_per_step"] for r in rs])),
        }
    return {"verdicts": verdicts, "validity": validity, "trials": tr, "maintenance": maint}


def run_step2(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=False)
    todo = s2_tasks()
    random.Random(2).shuffle(todo)
    (out / "meta.json").write_text(json.dumps({"started": time.strftime("%Y-%m-%d %H:%M:%S"), "n_tasks": len(todo),
                                               "python": sys.version, "workers": WORKERS}, indent=1))
    results = []
    t0 = time.time()
    with Pool(WORKERS) as pool, open(out / "partial.jsonl", "w") as fh:
        for i, r in enumerate(pool.imap_unordered(_one2, todo, chunksize=1), 1):
            series = r.pop("series", None)
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            if series is not None:
                r["series"] = series
            results.append(r)
            if i == 100:
                proj = (time.time() - t0) / i * len(todo) / 3600
                print(f"100 tasks, projected {proj:.2f} h", flush=True)
                if proj > 4.0:
                    pool.terminate()
                    (out / "KILLED.txt").write_text(f"projected {proj:.2f} h > 4 h\n")
                    sys.exit(2)
            if i % 200 == 0:
                print(f"{i}/{len(todo)} tasks, {(time.time() - t0) / 60:.1f} min", flush=True)
    m = sorted([r for r in results if r["kind"] == "maint"], key=lambda r: (r["arm"], r["start"], r["seed"]))
    keys = ["arm", "start", "seed", "extinct", "d_long", "d_end", "pop_long", "births_per_step", "R_end", "U_end",
            "secs"]
    with open(out / "maintenance_runs.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(m)
    np.savez_compressed(out / "maintenance_series.npz",
                        **{f"{r['arm']}_{r['start']}_s{r['seed']}": r["series"].astype(np.uint16) for r in m})
    with open(out / "trials.csv", "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["arm", "burnin", "burnin_alive", "resident_n", "trial", "outcome", "steps", "reached_half"])
        for r in sorted([r for r in results if r["kind"] == "trial"], key=lambda r: (r["arm"], r["burnin"])):
            if not r["burnin_alive"]:
                wr.writerow([r["arm"], r["burnin"], False, 0, "", "", "", ""])
            for k, t in enumerate(r["trials"]):
                wr.writerow([r["arm"], r["burnin"], True, r["resident_n"], k, t["outcome"], t["steps"],
                             t["reached_half"]])
    v = judge2(results)
    v["minutes"] = (time.time() - t0) / 60
    (out / "verdict.json").write_text(json.dumps(v, indent=1))
    (out / "partial.jsonl").unlink()
    print(json.dumps({"verdicts": v["verdicts"], "validity": v["validity"]}, indent=1))
    for k, d in v["trials"].items():
        print(k, d)
    for k, d in v["maintenance"].items():
        print(k, d)



def smoke() -> None:
    prm = Params(w=4, g=5)
    t0 = time.time()
    simulate(replace(prm, steps=10), 0)  # compile
    t1 = time.time()
    simulate(prm, 1)
    print(f"compile {t1 - t0:.1f} s, one run (w=4, g=5, 10,000 steps) {time.time() - t1:.2f} s")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["step1", "step2", "smoke"])
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.stage == "smoke":
        smoke()
    elif a.stage == "step2":
        run_step2(a.out)
    else:
        run_all(a.out)


if __name__ == "__main__":
    main()
